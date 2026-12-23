#!/usr/bin/env python3
"""Build the single-file BLOODTIDE live page: live/index.html (wasm + fonts inlined)."""
import base64, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = os.path.join(ROOT, "live")

wasm_b64 = base64.b64encode(open(os.path.join(LIVE, "tide.wasm"), "rb").read()).decode()
anton_b64 = base64.b64encode(open(os.path.join(ROOT, "fonts", "anton.ttf"), "rb").read()).decode()
mono_b64 = base64.b64encode(open(os.path.join(ROOT, "fonts", "openmono-cond-500.ttf"), "rb").read()).decode()

HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BLOODTIDE — live alien ocean in WebAssembly</title>
<style>
@font-face{font-family:'Anton';src:url(data:font/ttf;base64,__ANTON__) format('truetype');font-display:swap}
@font-face{font-family:'OpenMono';src:url(data:font/ttf;base64,__MONO__) format('truetype');font-display:swap}
:root{--ink:#ffeee9;--dim:#b78d8d;--red:#ff2a3d;--cyan:#66d8ff;}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#050203;color:var(--ink);font-family:'OpenMono',ui-monospace,'SFMono-Regular',Menlo,monospace;overflow:hidden}
body{background:radial-gradient(120% 90% at 22% 45%, #1c0407 0%, #0a0204 46%, #040102 100%)}
.stage{display:flex;height:100vh;width:100vw}
.left{flex:1;display:flex;align-items:center;justify-content:center;min-width:0;padding:14px}
.dish{position:relative;height:min(94vh, 52vw);aspect-ratio:9/16;border-radius:14px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,80,90,.16), 0 30px 90px rgba(0,0,0,.7), 0 0 90px rgba(255,34,56,.10)}
.dish canvas{width:100%;height:100%;display:block;background:#000;cursor:crosshair;touch-action:none}
.vig{position:absolute;inset:0;pointer-events:none;border-radius:14px;box-shadow:inset 0 0 150px 34px rgba(0,0,0,.9), inset 0 0 34px 6px rgba(0,0,0,.65)}
.corner{position:absolute;left:14px;top:12px;font-size:11px;letter-spacing:.22em;color:rgba(255,220,215,.72);pointer-events:none;text-shadow:0 1px 8px #000}
.corner b{color:var(--red);font-weight:700}
.right{width:440px;flex:0 0 440px;padding:40px 44px 26px 26px;display:flex;flex-direction:column;gap:15px;min-height:0}
.kicker{font-size:12px;letter-spacing:.34em;color:var(--red);text-transform:uppercase}
.kicker span{color:var(--dim)}
h1{font-family:'Anton',Impact,'Arial Black',sans-serif;font-weight:400;font-size:clamp(48px,5.6vw,86px);line-height:.92;letter-spacing:.035em;margin:0;color:#fff3ee;text-shadow:0 0 34px rgba(255,34,56,.55), 0 0 2px rgba(255,120,120,.6)}
.tag{font-size:15px;line-height:1.55;color:#e7c7c3;margin:0}
.tag b{color:#fff;font-weight:400;border-bottom:1px solid rgba(255,42,61,.55)}
.keys{display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--dim);letter-spacing:.06em}
.keys div{display:flex;gap:10px;align-items:baseline}
.keys em{font-style:normal;color:var(--ink);min-width:112px;letter-spacing:.14em}
.genome{margin-top:2px}
.ghead{display:flex;justify-content:space-between;align-items:baseline;font-size:11px;letter-spacing:.22em;color:var(--dim);margin-bottom:7px}
.ghead b{color:var(--ink);font-weight:400}
.grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;width:210px}
.cell{aspect-ratio:1;border-radius:3px;background:#2a0b10;transition:background .35s ease}
.legend{font-size:11px;color:var(--dim);margin-top:7px;letter-spacing:.06em}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;vertical-align:-1px;margin:0 4px 0 0}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:2px}
button{font:inherit;font-size:12px;letter-spacing:.14em;color:var(--ink);background:rgba(255,60,74,.08);border:1px solid rgba(255,80,90,.36);padding:9px 13px;border-radius:8px;cursor:pointer;transition:all .15s ease;text-transform:uppercase}
button:hover{background:rgba(255,60,74,.22);border-color:rgba(255,110,120,.8)}
button.primary{background:linear-gradient(180deg,#ff3548,#c4122a);border-color:#ff6a76;color:#fff;font-weight:700;box-shadow:0 6px 24px rgba(255,34,56,.35)}
button.primary:hover{filter:brightness(1.12)}
.foot{margin-top:auto;font-size:11px;line-height:1.7;color:#8f6a6c;letter-spacing:.05em}
.foot b{color:#d9b3b1;font-weight:400}
@media (max-width:880px){
  html,body{overflow:auto}
  .stage{flex-direction:column;height:auto;min-height:100vh;align-items:center}
  .left{padding:10px 10px 0;width:100%}
  .dish{height:min(62vh, 94vw*16/9);max-width:94vw}
  .right{width:100%;flex:none;padding:18px 22px 26px;max-width:560px}
  .foot{margin-top:6px}
  h1{font-size:56px}
}
</style>
</head>
<body>
<div class="stage">
  <div class="left">
    <div class="dish">
      <canvas id="cv" width="450" height="800"></canvas>
      <div class="corner"><b>●</b> LIVE &nbsp; <span id="hud">warming up…</span></div>
      <div class="vig"></div>
    </div>
  </div>
  <div class="right">
    <div class="kicker">WebAssembly <span>/</span> compiled from Blood <span>/</span> live</div>
    <h1>BLOOD<br>TIDE</h1>
    <p class="tag">An alien ocean. <b>1,400 organisms</b>, 7 species, one <b>7×7 table</b> of attractions — and nobody tells them what to become. Every force, every pixel, every frame is computed live by a 30 kB WebAssembly binary compiled from <b>one Blood file</b>.</p>
    <div class="keys">
      <div><em>MOVE POINTER</em> feed them — they gather</div>
      <div><em>CLICK</em> shockwave</div>
      <div><em>SHIFT + HOLD</em> push them away</div>
      <div><em>SPACE / R</em> pause / new universe</div>
    </div>
    <div class="genome">
      <div class="ghead"><span>GENOME <b id="gseed"></b></span><span id="gspecies">7 × 7</span></div>
      <div class="grid" id="grid"></div>
      <div class="legend"><i style="background:#ff3048"></i>attracts &nbsp; <i style="background:#4fc4ff"></i>repels</div>
    </div>
    <div class="btns">
      <button class="primary" id="bnew">NEW UNIVERSE (R)</button>
      <button id="bpause">PAUSE</button>
      <button data-seed="72">CARNIVAL</button>
      <button data-seed="103">SPIRAL</button>
      <button data-seed="27">BLOOM</button>
      <button data-seed="12">GARDEN</button>
    </div>
    <div class="foot">
      <b>BLOODTIDE live</b> · 450×800 × 60 fps software renderer · no WebGL, no GPU, no JavaScript physics · <b>blood-lang.org</b> · <b>github.com/DECRUXX9812/bloodtide</b>
    </div>
  </div>
</div>
<script>
const WASM_B64 = "__WASM__";
const W=450, H=800, N=1400, S=7, RMAX=0.085, DT=0.02, EXP=3200, GLOW=0.82, DECAY=250;
const FR = Math.pow(0.5, DT/0.045);
const WX = 0.5625, WY = 1.0;
(async () => {
  const bin = Uint8Array.from(atob(WASM_B64), c => c.charCodeAt(0));
  const { instance } = await WebAssembly.instantiate(bin, {});
  const e = instance.exports;
  e.__wasm_call_ctors();
  const mem = () => e.memory.buffer;
  const alloc = (bytes, align=16) => { const p = e.blood_alloc(bytes, align) >>> 0; if (!p) throw new Error('wasm alloc failed'); return p; };
  const pPx=alloc(8*N), pPy=alloc(8*N), pVx=alloc(8*N), pVy=alloc(8*N), pFx=alloc(8*N), pFy=alloc(8*N);
  const pSp=alloc(4*N), pHead=alloc(4*512), pNxt=alloc(4*N), pG=alloc(8*S*S);
  const pKern=alloc(4*256), pTm=alloc(1*65536), pCr=alloc(4*W*H), pCg=alloc(4*W*H), pCb=alloc(4*W*H), pFb=alloc(4*W*H);
  e.bt_prepare(pKern,256, pTm,65536, EXP);
  // views (allocations are done; memory will not grow again)
  const px=new Float64Array(mem(),pPx,N), py=new Float64Array(mem(),pPy,N);
  const vx=new Float64Array(mem(),pVx,N), vy=new Float64Array(mem(),pVy,N);
  const gg=new Float64Array(mem(),pG,S*S);
  const fbBytes=new Uint8ClampedArray(mem(),pFb,W*H*4);
  const img=new ImageData(fbBytes, W, H);
  const cv=document.getElementById('cv'); const ctx=cv.getContext('2d');
  const hud=document.getElementById('hud'), grid=document.getElementById('grid'), gseedEl=document.getElementById('gseed');
  const cells=[];
  for(let i=0;i<S*S;i++){ const d=document.createElement('div'); d.className='cell'; grid.appendChild(d); cells.push(d); }
  function drawGenome(){ for(let i=0;i<S*S;i++){ const v=gg[i]; const a=0.14+0.86*Math.min(1,Math.abs(v)); cells[i].style.background = v>=0 ? `rgba(255,${48+Math.round(20*(1-a))},${64},${a})` : `rgba(79,196,255,${a})`; } }
  let seed=72, paused=false;
  // warm the soup so the page opens on living structure, then clear the trails
  function prewarm(){
    for(let k=0;k<170;k++) e.bt_step(pPx,N,pPy,N,pVx,N,pVy,N,pSp,N,pFx,N,pFy,N,pHead,512,pNxt,N,pG,S*S,N,S,RMAX,DT,FR, 0,0, 0);
    const cr=new Uint32Array(mem(),pCr,W*H), cg=new Uint32Array(mem(),pCg,W*H), cb=new Uint32Array(mem(),pCb,W*H);
    cr.fill(0); cg.fill(0); cb.fill(0);
  }
  function newSoup(sd){
    seed=sd>>>0;
    e.bt_genome(pG,S*S,S,seed);
    e.bt_init(pPx,N,pPy,N,pVx,N,pVy,N,pSp,N,N,S,seed);
    prewarm();
    drawGenome(); gseedEl.textContent='#'+String(seed).padStart(4,'0');
    hud.textContent = N + ' organisms \u00b7 seed #' + seed;
  }
  newSoup(seed);
  // pointer
  let mx=0, my=0, hover=false, down=false, shift=false, mforce=0;
  const dish=cv;
  function pos(ev){ const r=cv.getBoundingClientRect(); const fx=(ev.clientX-r.left)/r.width, fy=(ev.clientY-r.top)/r.height; mx=Math.min(1,Math.max(0,fx))*WX; my=Math.min(1,Math.max(0,fy))*WY; }
  cv.addEventListener('pointermove', ev=>{ pos(ev); hover=true; });
  cv.addEventListener('pointerleave', ()=>{ hover=false; down=false; });
  cv.addEventListener('pointerdown', ev=>{ pos(ev); hover=true; down=true; cv.setPointerCapture(ev.pointerId); shock(mx,my,0.22,0.30); });
  cv.addEventListener('pointerup', ev=>{ down=false; });
  cv.addEventListener('pointercancel', ()=>{ down=false; });
  function shock(sx,sy,strength,radius){
    const hwx=WX/2, hwy=WY/2, r2=radius*radius;
    for(let i=0;i<N;i++){
      let dx=px[i]-sx; if(dx>hwx)dx-=WX; else if(dx<-hwx)dx+=WX;
      let dy=py[i]-sy; if(dy>hwy)dy-=WY; else if(dy<-hwy)dy+=WY;
      const d2=dx*dx+dy*dy;
      if(d2>1e-9 && d2<r2){ const d=Math.sqrt(d2); const imp=strength*(1-d/radius); vx[i]+=dx/d*imp; vy[i]+=dy/d*imp; }
    }
  }
  window.addEventListener('keydown', ev=>{
    if(ev.key===' ') { paused=!paused; ev.preventDefault(); updatePause(); }
    else if(ev.key==='r'||ev.key==='R'){ newSoup((Math.random()*99999|0)+1); }
    else if(ev.key==='Shift'){ shift=true; }
  });
  window.addEventListener('keyup', ev=>{ if(ev.key==='Shift'){ shift=false; } });
  const bpause=document.getElementById('bpause');
  function updatePause(){ bpause.textContent = paused ? 'RESUME' : 'PAUSE'; }
  bpause.onclick=()=>{ paused=!paused; updatePause(); };
  document.getElementById('bnew').onclick=()=>{ newSoup((Math.random()*99999|0)+1); };
  document.querySelectorAll('button[data-seed]').forEach(b=>{ b.onclick=()=>{ newSoup(parseInt(b.dataset.seed,10)); }; });
  let last=performance.now(), acc=0, frames=0, fps=60, fcount=0;
  function tick(now){
    requestAnimationFrame(tick);
    const dtms=now-last; last=now; acc+=dtms; frames++;
    if(acc>500){ fps=Math.round(1000*frames/acc); acc=0; frames=0; }
    if(!paused){
      if(hover){ mforce = shift ? -1.6 : (down ? 2.4 : 1.0); } else { mforce = 0.0; }
      e.bt_step(pPx,N,pPy,N,pVx,N,pVy,N,pSp,N,pFx,N,pFy,N,pHead,512,pNxt,N,pG,S*S,N,S,RMAX,DT,FR, mx,my, mforce);
    }
    e.bt_frame(pFb,W*H*4,pCr,W*H,pCg,W*H,pCb,W*H,pKern,256,pTm,65536,pPx,N,pPy,N,pSp,N,N,W,H, WX*0.5, WY*0.5, 1.0, GLOW, DECAY);
    ctx.putImageData(img,0,0);
    fcount++;
    if(fcount%15===0) hud.textContent = N + ' organisms \u00b7 seed #' + seed + ' \u00b7 ' + fps + ' fps' + (paused?' \u00b7 paused':'');
  }
  requestAnimationFrame(tick);
  window.BT = { newSoup, shock, get fps(){return fps;}, set fps(v){fps=v;} };
})().catch(err => { document.getElementById('hud').textContent = 'error: '+err.message; console.error(err); });
</script>
</body>
</html>
'''

out = HTML.replace("__WASM__", wasm_b64).replace("__ANTON__", anton_b64).replace("__MONO__", mono_b64)
path = os.path.join(LIVE, "index.html")
open(path, "w").write(out)
print("wrote", path, f"{len(out)/1024:.1f} KB")
