/* Keep Unity's animated sprite draws together and capture the first idle tile for PNG export. */
(() => {
  'use strict';

  const width = 576, height = 928, tile = 64, idleY = 64;
  const contexts = new WeakMap(), frames = new WeakMap(), spritePrograms = new WeakMap();
  let activeTexture = null;
  let heightOffset = () => 0;
  const drawWaiters = [];

  // Resolving during a Unity draw resumes startup after its render callback returns.
  function nextPlayerDraw() {
    return new Promise(resolve => drawWaiters.push(resolve));
  }

  function state(gl) {
    if (!contexts.has(gl)) {
      contexts.set(gl, { unit: 0, bound: new Map(), sprite: false, screen: true, viewport: null });
      if (gl.canvas.id === 'unity-canvas') {
        gl.canvas.addEventListener('webglcontextrestored', () => {
          contexts.delete(gl);
          activeTexture = null;
        }, { capture: true, once: true });
      }
    }
    return contexts.get(gl);
  }

  function isSpriteProgram(gl, program) {
    if (!program) return false;
    if (!spritePrograms.has(program)) {
      const names = new Set();
      const count = Math.min(96, gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS) || 0);
      for (let i = 0; i < count; ++i) names.add(gl.getActiveUniform(program, i)?.name);
      spritePrograms.set(program, names.has('_Flip') && names.has('_RendererColor') && !names.has('_ClipRect'));
    }
    return spritePrograms.get(program);
  }

  function recordUpload(gl, args, subImage) {
    const s = state(gl), texture = s.bound.get(s.unit);
    if (!texture || args[0] !== gl.TEXTURE_2D || args[1] !== 0) return;
    const w = args[subImage ? 4 : 3], h = args[subImage ? 5 : 4];
    const source = args[8], offset = args[9] ?? 0;
    if (w !== width || h !== height || (subImage && (args[2] !== 0 || args[3] !== 0)) ||
        args[6] !== gl.RGBA || args[7] !== gl.UNSIGNED_BYTE ||
        !ArrayBuffer.isView(source) || source.BYTES_PER_ELEMENT !== 1 ||
        !Number.isInteger(offset) || offset < 0 || offset + width * height * 4 > source.byteLength) {
      frames.delete(texture);
      return;
    }
    const input = new Uint8Array(source.buffer, source.byteOffset + offset, width * height * 4);
    const frame = new Uint8ClampedArray(tile * tile * 4);
    let left = tile, top = tile, right = 0, bottom = 0;
    for (let y = 0; y < tile; ++y) {
      const start = (height - 1 - idleY - y) * width * 4;
      const row = input.subarray(start, start + tile * 4);
      frame.set(row, y * tile * 4);
      for (let x = 0; x < tile; ++x) {
        if (!row[x * 4 + 3]) continue;
        left = Math.min(left, x);
        top = Math.min(top, y);
        right = Math.max(right, x + 1);
        bottom = y + 1;
      }
    }
    const bounds = right ? { left, top, right, bottom } : null;
    frames.set(texture, { frame, bounds });
  }

  const gl = window.WebGL2RenderingContext?.prototype;
  if (gl) {
    const {viewport, scissor, enable, disable} = gl;

    function observe(name, update) {
      const original = gl[name];
      if (!original) return;
      gl[name] = function (...args) {
        const result = original.apply(this, args);
        update(this, args);
        return result;
      };
    }
    observe('enable', (ctx, [cap]) => { if (cap === ctx.SCISSOR_TEST) state(ctx).clipping = true; });
    observe('disable', (ctx, [cap]) => { if (cap === ctx.SCISSOR_TEST) state(ctx).clipping = false; });
    observe('scissor', (ctx, rect) => { state(ctx).clip = rect; });
    observe('viewport', (ctx, rect) => { state(ctx).viewport = rect; });
    observe('activeTexture', (ctx, [unit]) => { state(ctx).unit = unit - ctx.TEXTURE0; });
    observe('bindTexture', (ctx, [target, texture]) => {
      if (target === ctx.TEXTURE_2D) state(ctx).bound.set(state(ctx).unit, texture);
    });
    observe('deleteTexture', (_ctx, [texture]) => { frames.delete(texture); });
    observe('bindFramebuffer', (ctx, [target, framebuffer]) => {
      if (target === ctx.FRAMEBUFFER || target === ctx.DRAW_FRAMEBUFFER) state(ctx).screen = !framebuffer;
    });
    observe('useProgram', (ctx, [program]) => {
      const s = state(ctx);
      s.sprite = isSpriteProgram(ctx, program);
    });
    observe('texImage2D', (ctx, args) => recordUpload(ctx, args, false));
    observe('texSubImage2D', (ctx, args) => recordUpload(ctx, args, true));

    for (const name of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) {
      const draw = gl[name];
      if (!draw) continue;
      gl[name] = function (...args) {
        const s = state(this);
        if (s.sprite && s.screen && this.canvas.id === 'unity-canvas') {
          const texture = s.bound.get(0);
          if (frames.has(texture)) {
            activeTexture = texture;
            if (drawWaiters.length && !document.hidden) {
              for (const resolve of drawWaiters.splice(0)) resolve();
            }
          }
          // Unity's orthographic camera shows 160 artwork pixels vertically.
          // Resize all scene sprite passes about the standing Human's feet.
          // UI and offscreen draws keep their original viewport.
          const rect = s.viewport;
          if (rect && rect[2] > 0 && rect[3] > 0 && activeTexture) {
            const [x, y, w, h] = rect;
            const scale = 16 / 15;
            const dw = Math.round(w * scale), dh = Math.round(h * scale);
            const anchorX = w / 2 - h * 0.4;
            viewport.call(this, x + Math.round(anchorX * (1 - dw / w)),
              y + Math.round(h / 2 * (1 - dh / h) - h / 600 + heightOffset() * dh / h), dw, dh);
            // Clip oversized equipment to the preview panel. Preserve any
            // narrower Unity clip and restore the exact GL state for UI draws.
            const previous = s.clip || [0, 0, this.drawingBufferWidth, this.drawingBufferHeight];
            let left = Math.round(x + anchorX - h * 100 / 600);
            let right = Math.round(x + anchorX + h * 100 / 600);
            let bottom = Math.round(y + h * 234 / 600), top = Math.round(y + h * 550 / 600);
            if (s.clipping) {
              left = Math.max(left, previous[0]);
              right = Math.min(right, previous[0] + previous[2]);
              bottom = Math.max(bottom, previous[1]);
              top = Math.min(top, previous[1] + previous[3]);
            }
            scissor.call(this, left, bottom, Math.max(0, right - left), Math.max(0, top - bottom));
            if (!s.clipping) enable.call(this, this.SCISSOR_TEST);
            try { return draw.apply(this, args); }
            finally {
              if (!s.clipping) disable.call(this, this.SCISSOR_TEST);
              scissor.call(this, ...previous);
              viewport.call(this, x, y, w, h);
            }
          }
        }
        return draw.apply(this, args);
      };
    }
  }

  window.MUTTSSpriteAtlas = { nextPlayerDraw, trackHeight: callback => { heightOffset = callback; }, idle: () => frames.get(activeTexture), idleFrame: () => frames.get(activeTexture)?.frame };
})();
