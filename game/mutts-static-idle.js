/* Export Unity's combined first-idle sprite at 20× nearest-neighbor scale
 * through the existing Unity Save button labeled "Export".
 */
(()=>{'use strict';
const CELL=64,SCALE=20;
let busy=false;
/* Extract the smallest alpha-visible bounding rectangle, centered in a
 * square whose side length is max(width,height). Only the shorter dimension
 * receives transparent pixels (if any), with any odd extra on right/bottom.
 * This includes all equipped items, capes, tails, and weapon muzzle pixels.
 * No fixed outside margin is added. Empty images retain a 64x64 square. */
function cropIdle(frame,bounds){
 if(!frame||frame.length!==CELL*CELL*4)throw Error('Expected a 64×64 RGBA idle frame');
 if(!bounds)return {pixels:new Uint8ClampedArray(frame),width:CELL,height:CELL};
 const {left:x0,top:y0,right:x1,bottom:y1}=bounds;
 const w=x1-x0,h=y1-y0,side=Math.max(w,h);
 const left=Math.floor((side-w)/2),top=Math.floor((side-h)/2);
 const pixels=new Uint8ClampedArray(side*side*4);
 for(let y=0;y<h;y++){
  const from=((y+y0)*CELL+x0)*4,to=((y+top)*side+left)*4;
  pixels.set(frame.subarray(from,from+w*4),to);
 }
 return {pixels,width:side,height:side};
}
function imageURL(){
 const idle=window.MUTTSSpriteAtlas.idle();
 if(!idle)throw Error('Idle sprite not available. Choose a character or change an item first.');
 // Browser PNG encoder, but the UI control is an actual Unity Button.
 const cropped=cropIdle(idle.frame,idle.bounds);
 const src=document.createElement('canvas');src.width=cropped.width;src.height=cropped.height;
 const s=src.getContext('2d',{alpha:true});if(!s)throw Error('2D image canvas unavailable');
 s.putImageData(new ImageData(cropped.pixels,cropped.width,cropped.height),0,0);
 const output=document.createElement('canvas');output.width=cropped.width*SCALE;output.height=cropped.height*SCALE;
 const ctx=output.getContext('2d',{alpha:true});if(!ctx)throw Error('PNG output canvas unavailable');
 ctx.imageSmoothingEnabled=false;
 ctx.clearRect(0,0,output.width,output.height);
 ctx.drawImage(src,0,0,output.width,output.height);
 return output.toDataURL('image/png');
}
const originalAnchorClick=HTMLAnchorElement.prototype.click;
let internalDownload=false;
HTMLAnchorElement.prototype.click=function(...args){
 const name=String(this.download||this.getAttribute('download')||'');
 // Limit the compatibility interceptor to known native export basenames.
 // Custom download names pass through unchanged.
 if(!internalDownload&&/^(?:PixelHero-Idle-20x|SpriteSheet)\.png$/i.test(name)){ 
  try{
   const url=imageURL();
   this.href=url;this.download=(name==='PixelHero-Idle-20x.png'?'SpriteSheet.png':name);
  }catch(e){console.warn('Native export conversion failed; preserving original save:',e);}
 }
 return originalAnchorClick.apply(this,args);
};
function exportIdle(){
 if(busy)return false;busy=true;
 try{
  const data=imageURL();const a=document.createElement('a');
  a.href=data;a.download='SpriteSheet.png';
  internalDownload=true;
  try{document.body.appendChild(a);originalAnchorClick.call(a);a.remove();}
  finally{internalDownload=false;}
  return true;
 }catch(e){console.error('Unity native Export button:',e);
  if(typeof window.alert==='function')window.alert('Export failed: '+e.message);
  return false;
 }finally{busy=false;}
}
// Keep straight-alpha RGBA bytes, including partially transparent edge colors.
// A 2D canvas can round those colors when it premultiplies the pixels.
async function atlasPNG(module, builder) {
 const a = module.asm, width = 576, height = 928;
 const stride = width * 4, rows = new Uint8Array((stride + 1) * height);
 const buffer = module._malloc(stride * height);
 if (!buffer) throw Error('Could not allocate animation sheet memory.');
 try {
  a.mutts_capture_rgba.value = buffer;
  a.mutts_build_outfit(builder, 1, 0);
  if (a.mutts_capture_rgba.value) throw Error('Unity did not produce a complete animation sheet.');
  const pixels = module.HEAPU8;
  for (let y = 0; y < height; ++y) {
   const offset = buffer + (height - 1 - y) * stride;
   rows.set(pixels.subarray(offset, offset + stride), y * (stride + 1) + 1);
  }
 } finally {
  a.mutts_capture_rgba.value = 0;
  module._free(buffer);
  // Restore the detached firearm before Unity draws again, even on failure.
  a.mutts_build_outfit(builder, 0, 0);
 }
 const compressed = new Blob([rows]).stream().pipeThrough(new CompressionStream('deflate'));
 const data = new Uint8Array(await new Response(compressed).arrayBuffer());
 function chunk(type, payload) {
  const result = new Uint8Array(12 + payload.length);
  const view = new DataView(result.buffer);
  view.setUint32(0, payload.length);
  result.set(new TextEncoder().encode(type), 4);
  result.set(payload, 8);
  let crc = 0xffffffff;
  for (const byte of result.subarray(4, result.length - 4)) {
   crc ^= byte;
   for (let bit = 0; bit < 8; bit++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0);
  }
  view.setUint32(result.length - 4, ~crc);
  return result;
 }
 const header = new Uint8Array(13);
 const size = new DataView(header.buffer);
 size.setUint32(0, width); size.setUint32(4, height);
 header.set([8, 6], 8); // 8-bit RGBA
 return new Blob([Uint8Array.of(137,80,78,71,13,10,26,10), chunk('IHDR',header),
  chunk('IDAT',data), chunk('IEND',new Uint8Array())], {type:'image/png'});
}
async function exportAnimation(module, builder) {
 if (busy) return;
 busy = true;
 try {
  const url = URL.createObjectURL(await atlasPNG(module, builder));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'SpriteSheet-Animation.png';
  try { document.body.appendChild(link); originalAnchorClick.call(link); }
  finally { link.remove(); setTimeout(() => URL.revokeObjectURL(url), 60000); }
 } catch (error) {
  console.error('Unity animation export failed:', error);
  window.alert('Animation export failed: ' + error.message);
 } finally { busy = false; }
}
window.MUTTSExport={download:exportIdle, animation:exportAnimation};
// Keep browser traversal and editor focus independent of the preview controller.
const captured = new Set();
window.addEventListener('keydown', ev => {
 const active = document.activeElement;
 if (ev.key === 'Tab') { ev.stopImmediatePropagation(); return; }
 if (active?.id !== 'unity-canvas' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
 const source = ev.code || ev.key;
 if ((ev.repeat && captured.has(source)) || (!ev.repeat && window.MUTTSRandomize?.submit(ev.key, true, source))) {
  captured.add(source);
  ev.preventDefault();
  ev.stopImmediatePropagation();
 }
}, true);
window.addEventListener('keyup', ev => {
 const source = ev.code || ev.key;
 if (!captured.delete(source)) return;
 window.MUTTSRandomize?.submit(ev.key, false, source);
 ev.preventDefault();
 ev.stopImmediatePropagation();
}, true);
window.addEventListener('blur', () => captured.clear());
})();
