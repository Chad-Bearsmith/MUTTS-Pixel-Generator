'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const game = path.join(__dirname, '../game');
const source = name => fs.readFileSync(path.join(game, name), 'utf8');

async function testStartup(index, build, userAgent = '') {
    const inline = index.match(/<script>([\s\S]*?)<\/script>/)[1];
    const canvas = {style: {visibility: 'hidden'}};
    const loadingBar = {style: {}};
    const warning = {style: {}, children: [], appendChild(child) { this.children.push(child); }};
    const loader = {};
    const elements = {
        '#preview-shortcuts': {hidden: true}, '#unity-container': {}, '#unity-canvas': canvas, '#unity-loading-bar': loadingBar,
        '#unity-progress-bar-full': {style: {}}, '#unity-warning': warning,
    };
    let redraw;
    const module = {asm: {phm_hand_scratch: {value: 0}}, _malloc: () => 1, HEAPU8: {fill() {}}};
    let finish, connected = false;
    const ready = new Promise(resolve => { finish = resolve; });
    vm.runInNewContext(inline, {
        document: {
            querySelector: selector => elements[selector],
            createElement: tag => tag === 'script' ? loader : {},
            body: {appendChild: script => assert.equal(script, loader)},
        },
        navigator: {userAgent},
        createUnityInstance: async () => ({Module: module}),
        window: {
            MUTTSRandomize: {build, connect() { connected = true; return ready; }},
            MUTTSSpriteAtlas: {nextPlayerDraw: () => new Promise(resolve => { redraw = resolve; })},
        },
    });
    assert.match(index, /<canvas [^>]*style="visibility: hidden"/);
    assert.equal(loadingBar.style.display, 'block');
    loader.onload();
    const settle = () => new Promise(resolve => setImmediate(resolve));
    await settle();
    assert.equal(canvas.style.visibility, 'hidden');
    if (build !== 136) {
        assert.equal(connected, false);
        assert.equal(loadingBar.style.display, 'none');
        assert.match(warning.children[0].textContent, /Refresh the page/);
        return;
    }
    assert.equal(connected, true);
    assert.equal(loadingBar.style.display, 'block');
    assert.equal(redraw, undefined);
    finish();
    await settle();
    assert.equal(canvas.style.visibility, 'hidden');
    assert.equal(warning.children.length, 0);
    redraw();
    await settle();
    assert.equal(canvas.style.visibility, 'visible');
    assert.equal(loadingBar.style.display, 'none');
}

async function main() {
    const index = source('index.html');
    const scripts = [...index.matchAll(/<script src="([^"]+)"><\/script>/g)].map(match => match[1]);
    const release = '?build=136';
    assert.deepEqual(scripts, ['offline-ui.js', 'mutts-static-idle.js', 'mutts-sprite-atlas.js', 'mutts-randomize.js'].map(name => name + release));
    assert(index.includes('<title>MUTTS Pixel Generator [v.136]</title>'));
    for (const asset of ['WebGL.loader.js', 'WebGL.framework.js', 'WebGL.wasm', 'WebGL-v136.data']) assert(index.includes('/' + asset + release));
    await testStartup(index, 135);
    await testStartup(index, 136);
    await testStartup(index, 136, 'Android');
    assert(!index.includes('<button'));
    assert.deepEqual([...index.matchAll(/<canvas id="([^"]+)"/g)].map(match => match[1]), ['unity-canvas']);
    assert(index.includes("form-action 'none'"));
    assert(index.includes("connect-src 'self'"));
    assert(index.includes('name="referrer" content="no-referrer"'));
    assert(!/https?:\/\/|phm-diag/.test(index));
    const native = new WebAssembly.Module(fs.readFileSync(path.join(game, 'Build/WebGL.wasm')));
    assert.deepEqual(WebAssembly.Module.exports(native).filter(e => e.name.startsWith('phm_')), [
        { name: 'phm_hand_scratch', kind: 'global' },
    ]);
    assert.deepEqual(WebAssembly.Module.exports(native).filter(e => e.name.startsWith('mutts_export_')), [
        { name: 'mutts_export_button', kind: 'global' },
        { name: 'mutts_export_pending', kind: 'global' },
    ]);

    const listeners = new Map(), windowEvents = new Map(), downloads = [], requests = [];
    const context2D = { clearRect() {}, putImageData() {}, drawImage() {} };
    class WebGL {
        constructor(id = 'unity-canvas') {
            this.canvas = { id, addEventListener: (name, listener) => { this.onRestored = listener; } };
            this.SCISSOR_TEST = 3089;
            this.TEXTURE0 = 33984;
            this.TEXTURE_2D = 3553;
            this.FRAMEBUFFER = 36160;
            this.DRAW_FRAMEBUFFER = 36009;
            this.RGBA = 6408;
            this.UNSIGNED_BYTE = 5121;
            this.LINK_STATUS = 35714;
            this.TRIANGLE_STRIP = 5;
            this.drawingBufferWidth = 960;
            this.drawingBufferHeight = 600;
            this.draws = 0;
            this.viewportsAtDraw = [];
        }
        activeTexture() {}
        bindTexture() {}
        bindFramebuffer() {}
        useProgram(program) { this.currentProgram = program; }
        getProgramParameter(program) { return program.uniforms.length; }
        getActiveUniform(program, index) { return { name: program.uniforms[index] }; }
        enable(cap) { if (cap === this.SCISSOR_TEST) this.clipping = true; }
        disable(cap) { if (cap === this.SCISSOR_TEST) this.clipping = false; }
        scissor(...rect) { this.clip = rect; }
        viewport(...rect) { this.rect = rect; }
        texImage2D(...args) { this.lastUpload = args; return 'uploaded'; }
        texSubImage2D(...args) { this.lastUpload = args; return 'uploaded'; }
        drawArrays() {
            this.draws++;
            this.clipAtDraw = this.clipping ? this.clip : null;
            this.viewportsAtDraw.push(this.rect);
            if (this.failDraw) throw Error('draw failed');
        }
    }
    class XHR {
        constructor() { this.withCredentials = false; }
        open(method, url) { requests.push({ method, url }); }
        send() {}
    }
    class Anchor {
        click() { downloads.push({ name: this.download, url: this.href }); }
        getAttribute(name) { return this[name]; }
        hasAttribute(name) { return name in this; }
        remove() {}
    }
    class MockImageData {}
    const navigator = { sendBeacon() { throw new Error('Unexpected native beacon'); } };
    const location = { href: 'https://example.test/MUTTS-Pixel-Generator/' };
    const document = {
        body: {appendChild(anchor) { assert(anchor instanceof Anchor); }},
        addEventListener(name, listener) { listeners.set(name, listener); },
        createElement(tag) {
            if (tag === 'a') return new Anchor();
            return { getContext: () => context2D, toDataURL: () => 'data:image/png;base64,dGVzdA==' };
        },
    };
    const window = {
        navigator, location, WebGL2RenderingContext: WebGL, XMLHttpRequest: XHR,
        addEventListener(name, listener) { windowEvents.set(name, listener); },
        fetch: async (url, options) => {
            requests.push({ method: options.method, url });
            assert.equal(options.credentials, 'omit');
            assert.equal(options.redirect, 'error');
            assert.equal(options.referrerPolicy, 'no-referrer');
            assert.equal(options.headers, undefined);
        },
    };
    const sandbox = vm.createContext({
        window, document, navigator, URL, Request, HTMLAnchorElement: Anchor,
        ImageData: MockImageData,
    });
    for (const name of scripts) {
        document.currentScript = { src: new URL(name, location.href).href };
        vm.runInContext(source(name.split('?')[0]), sandbox, { filename: name });
    }
    assert.equal(window.MUTTSRandomize.build, 136);
    let tabHandled = false;
    windowEvents.get('keydown')({ key: 'Tab', stopImmediatePropagation() { tabHandled = true; } });
    assert(tabHandled, 'Unity cannot capture browser Tab navigation');

    await window.fetch('Build/WebGL-v136.data' + release, { headers: { 'X-Test': 'private' } });
    const xhr = new XHR();
    xhr.open('HEAD', 'Build/WebGL.wasm' + release);
    xhr.withCredentials = true;
    xhr.send();
    assert.equal(xhr.withCredentials, false);
    for (const target of ['https://other.test/', 'Build/WebGL-v136.data?token=example', 'Build/WebGL-v136.data?build=135', 'Build/WebGL.data' + release, 'Build/WebGL-v136.data', './index.html']) {
        await assert.rejects(window.fetch(target));
        assert.throws(() => xhr.open('GET', target));
    }
    await assert.rejects(window.fetch('Build/WebGL-v136.data' + release, { method: 'POST', body: 'test' }));
    assert.throws(() => xhr.send('test'));
    assert.throws(() => xhr.setRequestHeader('X-Test', 'private'));
    assert.equal(window.open('https://other.test/'), null);
    assert.equal(navigator.sendBeacon('https://other.test/', 'test'), false);
    assert.deepEqual(requests, [
        { method: 'GET', url: location.href + 'Build/WebGL-v136.data' + release },
        { method: 'HEAD', url: location.href + 'Build/WebGL.wasm' + release },
    ]);
    let blocked = false;
    const external = Object.assign(new Anchor(), { href: 'https://other.test/' });
    listeners.get('click')({
        target: { closest: () => external },
        preventDefault() { blocked = true; },
        stopImmediatePropagation() {},
    });
    assert(blocked, 'external anchor click');

    let playerDrawn = false;
    window.MUTTSSpriteAtlas.nextPlayerDraw().then(() => { playerDrawn = true; });
    const gl = new WebGL();
    const originalViewport = [0, 0, 960, 600];
    gl.viewport(...originalViewport);
    const sprite = { uniforms: ['_Flip', '_RendererColor'] };
    const atlas = {};
    const raw = new Uint8Array(576 * 928 * 4);
    const offset = ((927 - 64 - 19) * 576 + 27) * 4;
    raw.set([37, 91, 205, 255], offset);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, atlas);
    gl.useProgram(sprite);
    gl.drawArrays();
    assert.equal(gl.draws, 1, 'native startup draw without a captured atlas');
    assert.equal(gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 576, 928, 0, gl.RGBA, gl.UNSIGNED_BYTE, raw), 'uploaded');
    assert.equal(gl.lastUpload[8], raw);
    gl.bindFramebuffer(gl.FRAMEBUFFER, {});
    gl.drawArrays();
    await Promise.resolve();
    assert.equal(playerDrawn, false, 'atlas uploads and offscreen renders cannot reveal the editor');
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    document.hidden = true;
    gl.drawArrays();
    await Promise.resolve();
    assert.equal(playerDrawn, false, 'a background player draw cannot reveal the editor');
    document.hidden = false;
    gl.drawArrays();
    await Promise.resolve();
    assert.equal(playerDrawn, true);
    const previewViewport = [-16, -21, 1024, 640];
    assert.deepEqual(gl.viewportsAtDraw, [originalViewport, originalViewport, previewViewport, previewViewport]);
    assert.deepEqual(gl.rect, originalViewport);
    gl.bindTexture(gl.TEXTURE_2D, {});
    gl.drawArrays();
    assert.deepEqual(gl.viewportsAtDraw.at(-1), previewViewport, 'separate firearm uses the same preview transform');
    assert.deepEqual(gl.clipAtDraw, [140, 234, 200, 316], 'gear stays inside the preview');
    assert.equal(gl.clipping, false);
    gl.scissor(160, 250, 600, 80);
    gl.enable(gl.SCISSOR_TEST);
    gl.drawArrays();
    assert.deepEqual(gl.clipAtDraw, [160, 250, 180, 80]);
    assert.deepEqual(gl.clip, [160, 250, 600, 80], 'Unity clip restored for its next draw');
    assert.equal(gl.clipping, true);
    gl.disable(gl.SCISSOR_TEST);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, {});
    gl.drawArrays();
    assert.deepEqual(gl.viewportsAtDraw.at(-1), originalViewport, 'offscreen draws retain the native transform');
    gl.bindFramebuffer(gl.FRAMEBUFFER, undefined);
    gl.drawArrays();
    assert.deepEqual(gl.viewportsAtDraw.at(-1), previewViewport);
    gl.useProgram({ uniforms: ['_Flip', '_RendererColor', '_ClipRect'] });
    gl.drawArrays();
    assert.deepEqual(gl.viewportsAtDraw.at(-1), originalViewport, 'Unity controls keep their viewport');
    const other = new WebGL('other-canvas');
    other.viewport(...originalViewport);
    other.useProgram(sprite);
    other.drawArrays();
    assert.deepEqual(other.viewportsAtDraw, [originalViewport]);
    const spriteIndex = (19 * 64 + 27) * 4;
    assert.deepEqual(Array.from(window.MUTTSSpriteAtlas.idleFrame().slice(spriteIndex, spriteIndex + 4)), [37, 91, 205, 255]);
    gl.bindTexture(gl.TEXTURE_2D, atlas);
    raw.set([50, 60, 70, 255], offset);
    raw.set([88, 99, 110, 255], ((927 - 64 - 23) * 576 + 30) * 4);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 576, 928, gl.RGBA, gl.UNSIGNED_BYTE, raw);
    assert.equal(gl.lastUpload[8], raw);
    gl.viewport(0, 0, 720, 600);
    gl.useProgram(sprite);
    gl.drawArrays();
    assert.deepEqual(gl.viewportsAtDraw.at(-1), [-8, -21, 768, 640]);
    assert.deepEqual(gl.rect, [0, 0, 720, 600]);
    assert.deepEqual(Array.from(window.MUTTSSpriteAtlas.idleFrame().slice(spriteIndex, spriteIndex + 4)), [50, 60, 70, 255]);

    gl.failDraw = true;
    assert.throws(() => gl.drawArrays(), /draw failed/);
    assert.deepEqual(gl.rect, [0, 0, 720, 600]);
    gl.failDraw = false;

    assert.equal(window.MUTTSExport.download(), true);
    assert.deepEqual(downloads, [{ name: 'SpriteSheet.png', url: 'data:image/png;base64,dGVzdA==' }]);
    Object.assign(new Anchor(), { download: 'SpriteSheet.png', href: 'blob:unity-export' }).click();
    assert.deepEqual(downloads.at(-1), { name: 'SpriteSheet.png', url: 'data:image/png;base64,dGVzdA==' });
    Object.assign(new Anchor(), { download: 'MySprite.png', href: 'blob:custom-export' }).click();
    assert.deepEqual(downloads.at(-1), { name: 'MySprite.png', url: 'blob:custom-export' });
    gl.onRestored();
    assert.equal(window.MUTTSSpriteAtlas.idleFrame(), undefined, 'context restoration invalidates the old atlas');
    console.log('PASS player browser mock, native exports, local-only asset reads, in-canvas preview, and PNG handling');
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
