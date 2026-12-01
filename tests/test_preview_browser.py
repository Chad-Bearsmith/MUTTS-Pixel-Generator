"""Check the public Unity animation menu with real pointer input and PNG downloads.

Run with Python Playwright, Chromium, and Pillow installed. An optional URL
selects a deployed player. By default the test serves game/ on loopback.
"""
import argparse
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

        def export():
            with page.expect_download(timeout=10000) as event:
                click(240, 518)
            download = event.value
            assert download.suggested_filename == 'SpriteSheet.png'
            with Image.open(download.path()) as image:
                return image.convert('RGBA')

        def preview_frames():
            # Read only the preview from the rendered page, excluding the menu and buttons.
            area = dict(x=rect['x'] + rect['width'] * 0.20, y=rect['y'] + rect['height'] * 0.38,
                        width=rect['width'] * 0.10, height=rect['height'] * 0.13)
            images = set()
            for _ in range(14):
                images.add(page.screenshot(clip=area))
                page.wait_for_timeout(55)
            return images

        idle_png = export()
        assert idle_png.size == (320, 320)
        idle = preview_frames()
        assert len(idle) >= 2, 'Idle should animate before user input'
        click(300, 125)  # Open Unity Dropdown
        click(220, 213)  # Walk
        walk = preview_frames()
        assert len(walk) >= 2 and walk.difference(idle), 'Walk should display distinct poses'
        assert export().tobytes() == idle_png.tobytes()
        click(240, 475)  # Randomize
        assert export().tobytes() != idle_png.tobytes()
        click(240, 431)  # Reset
        assert export().tobytes() == idle_png.tobytes()
        assert preview_frames() <= idle, 'Reset must return the preview to Idle'
        for y in (76, 187, 113):  # Body, Eyes, Head
            click(373, y)
        assert export().getchannel('A').getextrema() == (0, 0)
        click(240, 431)
        assert export().tobytes() == idle_png.tobytes()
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
