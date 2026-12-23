# BLOODTIDE

**An alien ocean where nothing is filmed, drawn or stored — 3,000 organisms follow one 7×7 table of attractions, and a single Blood program computes every frame and every sample of the soundtrack.**

🌐 **Watch online:** https://decrux9812.github.io/bloodtide/ · live toy: https://decrux9812.github.io/bloodtide/live.html

▶ **Film:** `out/bloodtide.mp4` — 32.0 s · 1080×1920 (9:16) · 30 fps · H.264 + AAC 48 kHz stereo · −13.3 LUFS
▶ **Live toy:** `live/index.html` — one self-contained file (131 KB): the same world compiled to a **30,433-byte WebAssembly binary**, running at ~60 fps in the browser. No WebGL, no GPU, no JavaScript physics.

![poster](out/poster.jpg)

---

## The idea

Take *particle life* — the 2023 emergent-alive toy where a handful of particle species attract and repel each other through a small asymmetric matrix. No neural network, no sprites, no animation. Just a force table.

Give it 7 species, a toroidal 9:16 ocean, 1,400–3,000 particles, and let the whole thing run inside **Blood** (0.0.19, pre-alpha). Different random 7×7 genomes reliably produce completely different "worlds": flowers that open, cells that divide, spirals that wind, feathers, nests, rings. Each genome is auditioned (see `tools/sheet.py`), then filmed.

### What is in the box

| Path | What |
|---|---|
| `main.blood` | **Everything**: particle-life physics (torus + cell-list neighbour search), HDR splat renderer + tonemapper, 7-scene film driver, and a sample-by-sample score synth (1,249 lines, std only, zero dependencies) |
| `live/main.blood` + `live/tide.wasm` | The same sim + renderer rebuilt as a 30 kB WebAssembly module (277 lines) |
| `live/index.html` | Single-file live page: wasm + fonts inlined, genome matrix, pointer feeding, shockwaves, presets |
| `out/bloodtide.mp4` | The film |
| `out/poster.jpg` | Hero frame (t = 22.3 s) |
| `out/score.wav` | Soundtrack rendered by `./tide audio` (0.7 s for 32 s of audio) |
| `ref/wrapcell.mjs`, `ref/wrapcell.blood`, `ref/wrapcell.gate.json` | One helper ported from JS with the **blood-anything** skill and gate-verified (216/216) |
| `.agents/skills/blood-anything/` | The porting skill, installed in the project |

---

## The physics (`main.blood`)

```
each particle i:  dx = x[j] - x[i] (torus-wrapped),  q = r / rMax
force(q, a) = q/beta - 1                              if q < beta   (hard core, repels everyone)
            = a * (1 - |2q - 1 - beta| / (1 - beta))  if q < 1      (a = genome[species_i][species_j])
            = 0                                        otherwise
v_i = v_i * friction + rMax * F * dt        friction = 0.5^(dt / 45 ms)
x_i += v_i * dt
```

- 9:16 torus `0.5625 × 1.0`, `rMax = 0.085`, `beta = 0.3`, `dt = 0.02`, two sub-steps per film frame.
- Neighbour search: cell list (`floor(x/rMax)`, 3×3 cells), cell coordinates wrapped by `wrapcell` — the function ported and verified with blood-anything.
- Pointer interaction in the live build: attraction within 26 % of the world, shockwave impulse on click.

## The renderer

No GPU, no image library — a plain CPU frame loop in Blood:

1. **HDR trail buffer** — three `Vec<u32>` channels, decayed `v = v·250 >> 8` each frame. Moving particles leave comets; settled ones glow.
2. **Splat** — each particle adds a σ = 1.9 px gaussian kernel (256-entry LUT) in its species colour: crimson, vermilion, amber, magenta, violet, cyan, pearl, acid.
3. **Tonemap** — `255·(1 − e^(−v/3200))` per channel (64 k LUT), warmth lifting in the blacks, lens vignette.
4. Compose pass (Python) adds hard cuts on the beat, drop flashes, grain, and Anton/OpenMono typography at 1080×1920.

## The film — 32 s, 120 BPM, 16 bars

| Time | Bars | World & camera | Caption | Sound |
|---|---|---|---|---|
| 0–4 s | 0–1 | seed 97 · 800 particles · slow drift, glow igniting | **BLOODTIDE** / *an alien ocean, computed in blood* | heartbeat, pad, 8 sparse bells |
| 4–8 s | 2–3 | seed 12 · 1,400 · z 1.78→1.52 | *1,400 organisms. 7 species.* / *one 7×7 table tells each what to feel.* | kick (4-on-floor), acid bass, offbeat hats |
| 8–12 s | 4–5 | seed 103 · 1,400 · z 2.15→1.70 | *Nobody drew this.* / *the flowers, the spirals, the cells. they emerge.* | + clap, 16th hats, arp |
| 12–16 s | 6–7 | seed 75 · 1,500 · z 1.58→1.92 | *Tweak the table,* / *and a different universe appears.* | + lead (Bb → C), hats open |
| 16–20 s | 8–9 | seed 27 · 1,500 · z 2.35→1.32 | *Every frame is computed live* / *from one page of physics.* | snare roll, riser, filter opening |
| 20–28 s | 10–13 | **seed 72 · 3,000 particles** · z 2.85→0.97 + shockwave on 20.0 s & 24.0 s, kick-pulse zoom | **THIS IS NOT FOOTAGE.** / *3,000 organisms / 7 species / 0 frames stored* → **ONE BLOOD FILE.** / *simulated and rendered by Blood / blood-lang.org* | **drop**: impact, full groove, Dm–Bb–F–C hook, open hats |
| 28–32 s | 14–15 | same world pulling back, fade to black | end card: **BLOODTIDE** · blood-lang.org · github.com/DECRUXX9812/bloodtide | final impact, pad tail, heartbeat returns |

Every cut lands on a bar. The genome auditions (seeds 1–128, 8 frames each) and contact sheets are reproducible via `./tide aud …` and `tools/sheet.py`.

## The score

Synthesized from nothing inside `main.blood` — no samples, no libraries: sine-sweep kick with noise click, resonant-SVF acid bass, tri/square arp with ping-pong delay (0.375 s), SVF acid lead, 8-saw detuned pad with chord table, HP-differentiated hats, 3-burst clap, 16th→32nd snare roll, sweeping-noise + tone riser, sub impacts, a lub-dub heartbeat, and a D-minor bell sequence. Master `tanh` soft-clip, 48 kHz stereo 16-bit WAV.

```
./tide audio out/score.wav          # 0.7 s
```

## The live WebAssembly toy

```
bloodw build live --target wasm32-unknown-unknown --emit cdylib -o live/tide.wasm    # 30,433 bytes
python3 tools/build_live.py        # inlines wasm + fonts -> live/index.html
```

JavaScript does three things: it allocates buffers (`blood_alloc`), calls `bt_step(...)` once per animation frame, and blits `bt_frame(...)`'s RGBA buffer with `putImageData`. All forces, the cell list, the gaussian splats, decay and tonemap run in Blood compiled to wasm32.

- 450×800 px internal, 1,400 organisms, 7 species, measured **8.4 ms/frame** in Node 24 on this machine (step + full software render + resolve).
- Controls: move pointer = feed (attract), click = shockwave, Shift+hold = repel, Space = pause, R = new universe; presets: Carnival #72, Spiral #103, Bloom #27, Garden #12.
- The 7×7 **genome matrix** is rendered live beside the dish (red = attracts, cyan = repels).

## blood-anything port

The torus cell-wrap helper (`wrapcell(c, m)`) was ported from the JS reference with Vincent Koc's **blood-anything** skill (0.1.2):

```
blood-anything bridge ref/wrapcell.mjs wrapcell .ports/wrapcell --types 'i64,i64->i64' --cases ref/wrapcell.cases.json --int-range -1 32
blood-anything record .ports/wrapcell
blood-anything gate   .ports/wrapcell --seed 42 --count 100 --json
```

`PASS` — **216/216** calls matched: 16 recorded + 100 fresh + 100 nearby random inputs over the whole pinned domain [−1, 32]² (1,156 pairs); Blood 0.0.19, seed 42. Receipt in `ref/wrapcell.gate.json`.

## Rebuild everything

Requires Blood 0.0.19 + Clang 21 (`~/bin/bloodw` on this machine) and ffmpeg + Python 3 with Pillow/NumPy for the compose pass.

```sh
export PATH="$HOME/.local/bin:$PATH"
bloodw build --release -o tide

./tide audio out/score.wav
for s in 0 1 2 3 4 5 6; do ./tide film $s out/scenes/s$s.rgb 540 960 & done; wait   # ~20 s total

# compose 1080x1920 frames (cuts, flash, grain, type) and encode
for i in 0 1 2 3; do python3 tools/compose.py part $((i*240)) 240 out/parts/p$i.rgb & done; wait
cat out/parts/p0.rgb out/parts/p1.rgb out/parts/p2.rgb out/parts/p3.rgb > out/final.rgb
ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i out/final.rgb -i out/score.wav \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 256k -shortest out/bloodtide.mp4
```

Re-render a single scene preview without the video pipeline:

```sh
./tide film 5 out/scenes/s5.rgb 540 960 && python3 tools/compose.py preview 668
```

## Honest notes

- Blood 0.0.19 is pre-alpha. The film frames are computed by `main.blood`; typography, cuts, flashes and grain are a Python compose pass over those Blood-rendered frames (`tools/compose.py`), and ffmpeg does the H.264 encode — same split as previous Blood films.
- The live page's pointer feeding / shockwave impulse is written in JS on the shared velocity buffers (it's a force the visitor adds); the physics, rendering and tonemapping per frame are all Blood wasm.
- The genome is 7×7 random values per world; seeds were chosen by eye from auditions (no cherry-picking of the caption claims: particle counts and frame size are exact).
- `blood-anything` covers deterministic scalar functions; `wrapcell` is a real one from the kernel, the float force law and renderer were ported by hand.

*Built 2026-12-23. One Blood file for the film, one for the browser. blood-lang.org*
