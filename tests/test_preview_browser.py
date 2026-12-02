"""Check the public Unity animation shortcuts with real pointer input and PNG downloads.

Run with Python Playwright, Chromium, and Pillow installed. An optional URL
selects a deployed player. By default the test serves game/ on loopback.
"""
import argparse
import io
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

GAME = Path(__file__).resolve().parents[1] / 'game'


def exercise(browser, url, options, touch):
    page = browser.new_page(**options)
    try:
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(url)
        canvas = page.locator('#unity-canvas')
        canvas.wait_for(state='visible', timeout=90000)
        rect = canvas.bounding_box()

        def click(x, y):
            point = (rect['x'] + x * rect['width'] / 960, rect['y'] + y * rect['height'] / 600)
            if touch:
                page.touchscreen.tap(*point)
            else:
                page.mouse.click(*point)
            page.wait_for_timeout(300)

        def export(animation=False):
            with page.expect_download(timeout=10000) as event:
                click(240, 518 if animation else 475)
            download = event.value
            assert download.suggested_filename == ('SpriteSheet-Animation.png' if animation else 'SpriteSheet.png')
            with Image.open(download.path()) as image:
                return image.convert('RGBA')

        def preview_frames():
            # Use the entire movement area so edge poses are visible.
            area = dict(x=rect['x'] + rect['width'] * 0.14, y=rect['y'] + rect['height'] * 0.08,
                        width=rect['width'] * 0.22, height=rect['height'] * 0.46)
            images = set()
            for _ in range(14):
                images.add(page.screenshot(clip=area))
                page.wait_for_timeout(55)
            return images

        idle_png = export()
        assert idle_png.size == (320, 320)
        if not touch:
            # Export still has Unity focus. Navigate to Randomize and back.
            page.keyboard.press('ArrowUp')
            page.keyboard.press('ArrowDown')
            with page.expect_download(timeout=10000) as event:
                page.keyboard.press('Enter')
            assert event.value.suggested_filename == 'SpriteSheet.png'
        atlas = export(True)
        assert atlas.size == (576, 928)
        assert atlas.getchannel('A').getextrema() == (0, 255)
        assert all(atlas.crop((0, y, 576, y + 64)).getbbox() for y in (160, 608, 736, 864))
        idle = preview_frames()
        assert len(idle) >= 2, 'Idle should animate before user input'
        buttons = page.get_by_role('group', name='Animation shortcuts').get_by_role('button')
        assert buttons.count() == 20
        if touch:
            assert all(button.bounding_box()['height'] >= 44 for button in buttons.all())
        click(240, 275)  # Give the preview keyboard focus.
        if touch:
            target = page.get_by_role('button', name='Move Right [Right]', exact=True)
            box = target.bounding_box()
            point = {'x': box['x'] + box['width']/2, 'y': box['y'] + box['height']/2}
            session = page.context.new_cdp_session(page)
            session.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [point]})
        else:
            page.keyboard.down('ArrowRight')
        walk = preview_frames()
        if touch:
            session.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else:
            page.keyboard.up('ArrowRight')
        def skin_center(frame):
            image = Image.open(io.BytesIO(frame)).convert('RGB')
            xs = [x for y in range(image.height) for x in range(image.width)
                  if image.getpixel((x, y)) == (246, 202, 159)]
            assert xs, 'Human must remain visible in the preview'
            return (min(xs) + max(xs)) / 2

        center = min(map(skin_center, idle))
        assert max(map(skin_center, walk)) > center + rect['width'] * 0.045
        assert export().tobytes() == idle_png.tobytes()
        assert export(True).tobytes() == atlas.tobytes()
        click(240, 431)  # Randomize
        assert export().tobytes() != idle_png.tobytes()
        assert export(True).tobytes() != atlas.tobytes()
        click(240, 388)  # Reset
        assert export().tobytes() == idle_png.tobytes()
        assert export(True).tobytes() == atlas.tobytes()
        assert abs(min(map(skin_center, preview_frames())) - center) <= 1
        for y in (76, 187, 113):  # Body, Eyes, Head
            click(373, y)
        assert export().getchannel('A').getextrema() == (0, 0)
        assert export(True).getchannel('A').getextrema() == (0, 0)
        click(240, 388)
        assert export().tobytes() == idle_png.tobytes()
        click(570, 410)  # Firearm dropdown
        click(550, 330)  # Bolt in the original Unity menu
        armed = export(True)
        assert armed.crop((0, 0, 32, 32)).getbbox(), 'preserve the auxiliary firearm tile'
        assert armed.crop((0, 160, 256, 224)).tobytes() != atlas.crop((0, 160, 256, 224)).tobytes()
        for row in ((0, 608, 256, 672), (0, 736, 128, 800)):
            assert armed.crop(row).tobytes() == atlas.crop(row).tobytes()
        assert export(True).tobytes() == armed.tobytes()
        click(714, 419)  # Cyan Firearm swatch
        cyan_bolt = export(True)
        assert cyan_bolt.getpixel((163, 583)) == (255, 255, 255, 255), 'Slash 3 arc'
        assert cyan_bolt.getpixel((163, 594)) == (0, 205, 249, 255), 'Bolt highlight'
        assert not errors, errors
        print('PASS', 'touch' if touch else 'mouse', 'animation, controls and PNG downloads', flush=True)
    finally:
        page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--chromium', help='Path to a system Chromium executable')
    args = parser.parse_args()
    server = None
    if not args.url:
        handler = partial(SimpleHTTPRequestHandler, directory=GAME)
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        Thread(target=server.serve_forever, daemon=True).start()
    url = args.url or f'http://127.0.0.1:{server.server_port}/'
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=args.chromium,
                                         args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            exercise(browser, url, {'viewport': {'width': 1100, 'height': 720}}, False)
            phone = dict(pw.devices['Pixel 7'], viewport={'width': 412, 'height': 840}, device_scale_factor=1)
            exercise(browser, url, phone, True)
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
