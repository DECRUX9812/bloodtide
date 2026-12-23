import fs from 'fs';
const wasm = await WebAssembly.compile(fs.readFileSync('tide.wasm'));
const inst = await WebAssembly.instantiate(wasm, {});
const e = inst.exports;
e.__wasm_call_ctors();
const buf = () => e.memory.buffer;
function alloc(bytes, align=16){ const p = e.blood_alloc(bytes, align) >>> 0; if(!p) throw new Error('alloc'); return p; }
const W=450,H=800,N=1600,S=7,RMAX=0.085,DT=0.02,FR=Math.pow(0.5, DT/0.045), EXP=3200;
const px=alloc(8*N), py=alloc(8*N), vx=alloc(8*N), vy=alloc(8*N), fx=alloc(8*N), fy=alloc(8*N);
const sp=alloc(4*N), head=alloc(4*512), nxt=alloc(4*N), g=alloc(8*S*S);
const kern=alloc(4*256), tm=alloc(1*65536), cr=alloc(4*W*H), cg=alloc(4*W*H), cb=alloc(4*W*H), fb=alloc(4*W*H);
console.log('mem', buf().byteLength, 'exports', Object.keys(e).join(','));
e.bt_genome(g, S*S, S, 72);
e.bt_init(px,N, py,N, vx,N, vy,N, sp,N, N, S, 72);
e.bt_prepare(kern,256, tm,65536, EXP);
const vxarr = () => new Float64Array(buf(), px, N);
let t0=performance.now();
const FRAMES=120;
for(let f=0;f<FRAMES;f++){
  e.bt_step(px,N, py,N, vx,N, vy,N, sp,N, fx,N, fy,N, head,512, nxt,N, g,S*S, N, S, RMAX, DT, FR, 0.28, 0.5, f<60?1.5:0.0);
  e.bt_frame(fb,W*H*4, cr,W*H, cg,W*H, cb,W*H, kern,256, tm,65536, px,N, py,N, sp,N, N, W, H, 0.28125, 0.5, 1.0, 0.85, 248);
}
const dt=performance.now()-t0;
console.log('ms/frame', (dt/FRAMES).toFixed(2));
// dump last frame as PNG via raw ppm
const fbArr = new Uint8Array(buf(), fb, W*H*4);
let out = Buffer.alloc(W*H*3); for(let i=0;i<W*H;i++){ out[i*3]=fbArr[i*4]; out[i*3+1]=fbArr[i*4+1]; out[i*3+2]=fbArr[i*4+2]; }
fs.writeFileSync('test_frame.rgb', out);
// velocity stats
const va = new Float64Array(buf(), vx, N); let s=0; for(let i=0;i<N;i++) s+=Math.abs(va[i]); console.log('mean |vx|', (s/N).toFixed(4));
