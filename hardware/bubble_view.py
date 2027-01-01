"""Create a local comparison from matching raw, replay and recomp title runs."""

import argparse
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "runtime/hardware"


def load(folder, native=False):
    if folder.parent.resolve() != root.resolve():
        raise ValueError("Select a run directly in runtime/hardware")
    data = []
    if native:
        with (folder / "samples.csv").open() as f:
            for row in csv.DictReader(f):
                data.append(
                    [
                        float(row["elapsed"]),
                        row["shot"],
                        int(row["status"]),
                        float(row["scale"]),
                    ]
                )
    else:
        with (folder / "frames.csv").open() as f:
            rows = list(csv.DictReader(f))
        start = next(float(r["time"]) for r in rows if r["buttons"] == "32")
        data = [
            [
                round(float(r["time"]) - start, 3),
                r["frame"],
                int(r["status"]),
                float(r["scale"]),
            ]
            for r in rows
            if (folder / (r["frame"] + ".png")).exists()
        ]
    if not data or not all((folder / (r[1] + ".png")).exists() for r in data):
        raise ValueError(f"Incomplete run {folder}")
    return {"dir": folder.name, "frames": data}


page = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>VRU • Bubble timing</title>
<style>
*{box-sizing:border-box}body{background:#10181c;color:#ebf4f5;font:16px/1.5 system-ui;margin:auto;padding:4vw;max-width:1510px}
h1{font-size:clamp(1.6rem,3vw,3rem);line-height:1.15;margin:12px 0}p{color:#b5c6ca;margin:12px 0 22px;max-width:84ch}
header,nav,footer{display:flex;gap:.6em;align-items:center;flex-wrap:wrap}header,output{color:#ffdf77;font:bold 15px monospace;letter-spacing:.04em}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:1em}
article{border:1px solid #33464a;border-radius:14px;overflow:hidden;background:#192529}h2{font-size:1.08rem;margin:.8rem 1rem}
img{display:block;width:100%;aspect-ratio:4/3;background:black}small{display:block;color:#b2c8cf;padding:0 1rem 1rem}
b{display:block;font:15px monospace;margin:1rem;color:#8be5d1}button{font:inherit;color:inherit;background:#223337;padding:7px 14px;border-radius:10px;border:1px solid #415056;cursor:pointer}
button:hover,button:first-child{background:#ffdf77;color:#102024}input{flex:1;min-width:9rem;accent-color:#ffdc62}
nav{margin:1.4rem 0 .8rem}output{min-width:10rem}footer{font-size:14px}a{color:#9fe7d8}hr{border:0;border-top:1px solid #33464a;margin:2em 0}
</style>
<header>NPGE &nbsp; / &nbsp; ENGLISH VRU &nbsp; / &nbsp; TITLE SCREEN</header>
<h1>When does the bubble leave?</h1>
<p>One “Pikachu” recording with a 200 ms pause. Z stays down for 3.7 seconds. Watch the lower right corner as the first bubble travels across the screen.</p>
<main>
<article><h2>Physical VRU</h2><img alt="Physical VRU through the Raphnet adapter"><b></b><small>US ROM in Mupen64Plus, with the original microphone inside the right ear cup.</small></article>
<article><h2>Mupen64Plus replay</h2><img alt="Mupen emulated VRU"><b></b><small>Same ROM. The input plug-in supplies recorded BUSY intervals and result fields to the core.</small></article>
<article><h2>Recomp · Zipformer</h2><img alt="Recompiled game with Zipformer"><b></b><small>Same source stimulus resampled to 16 kHz for the virtual mic. No room noise or speaker losses.</small></article>
</main>
<nav><button id=play>Play</button><input aria-label="Seconds after Z press" type=range min=0 max=5.4 step=.01 value=2 id=time><output></output></nav>
<footer><button data-t=".25">Waiting</button><button data-t=".94">Pause in speech</button><button data-t="1.65">Growing</button><button data-t="2">First send</button><button data-t="2.65">Listening again</button><button data-t="3.92">Z released</button><button data-t="4.35">Second send</button></footer>
<hr><h2 style="margin-left:0">Reading these frames</h2>
<p>At about 1.83 s the physical device returned a match. The game sent the bubble, then listened again. A second sound triggered BUSY without a second playback. Z went up during that interval and the game waited for a result. Its source is unknown.</p>
<p>Scale is the stored size during BUSY, sampled separately from the displayed frame. The drawing routine adds wobble. Travel uses a separate animation. Times align to the controller press, with roughly 33 ms between emulator images and 96 ms between recomp captures. A brief result state can fall between images.</p>
<footer id=links></footer>
<script>
const runs=DATA,bar=document.querySelector('input'),btn=document.querySelector('#play'),info=document.querySelector('output');
let timer;
function draw(t){
 bar.value=t;info.textContent=t.toFixed(2)+' s  ·  Z '+(t<3.7?'down':'up');
 document.querySelectorAll('article').forEach((a,i)=>{
 const run=runs[i],r=run.frames.reduce((best,v)=>Math.abs(v[0]-t)<Math.abs(best[0]-t)?v:best);
 const src=run.dir+'/'+r[1]+'.png',img=a.querySelector('img');
 if(img.getAttribute('src')!==src)img.src=src;
 a.querySelector('b').textContent= r[0].toFixed(2)+' s   '+({0:'Idle',1:'Listening',3:'Cancel',5:'Busy  ·  scale '+r[3].toFixed(3),7:'Result'}[r[2]]||'');
 });}
function stop(){clearInterval(timer);timer=null;btn.textContent='Play'}
btn.onclick=()=>{if(timer)return stop();let t=Number(bar.value);if(t>=5.39||t===2)t=0;btn.textContent='Pause';timer=setInterval(()=>{t+=.03;draw(Math.min(t,5.4));if(t>=5.4)stop()},30)};
bar.oninput=()=>{stop();draw(+bar.value)};
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{stop();draw(+b.dataset.t)});
runs.forEach((r,i)=>{let a=document.createElement('a');a.href=r.dir+'/'+(i===2?'samples.csv':'frames.csv');a.textContent=['Hardware CSV','Replay CSV','Recomp CSV'][i];document.querySelector('#links').append(a)});
draw(2);
</script></html>"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("core", type=Path)
    parser.add_argument("native", type=Path)
    args = parser.parse_args()
    runs = [load(args.raw), load(args.core), load(args.native, True)]
    (root / "bubble.html").write_text(
        page.replace("DATA", json.dumps(runs).replace("<", r"\u003c")), encoding="utf8"
    )
