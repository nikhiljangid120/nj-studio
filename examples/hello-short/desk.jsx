import {createRoot} from "react-dom/client";
import {useRef,useState,useEffect} from "react";
import {Player} from "@remotion/player";
import {Reel,defaults,themes,length} from "./Reel";
import {cuts} from "./CutLayer";
import "./desk.css";

const initial={transition:"shutters",shots:defaults};
const pad=n=>String(n).padStart(2,"0");
const valid=(s)=>Number.isInteger(s.index)&&themes[s.index]&&typeof s.title==="string"&&
  (s.index===5?/^[0-9]{1,3}$/.test(s.title):s.title.trim()&&s.title.length<=16)&&
  typeof s.caption==="string"&&s.caption.trim()&&s.caption.length<=32&&typeof s.ramp==="boolean";
function Desk(){
 const player=useRef(null),file=useRef(null);
 const [project,set]=useState(initial),[frame,time]=useState(48),[error,warn]=useState("");
 const {shots,transition}=project,i=Math.floor(frame/length),shot=shots[i];
 const seek=n=>{player.current.pause();player.current.seekTo(n);time(n)};
 useEffect(()=>{
  const p=player.current, sync=e=>time(e.detail.frame);
  p.addEventListener("frameupdate",sync);
  return ()=>p.removeEventListener("frameupdate",sync);
 },[]);
 function update(data){
   player.current.pause();
   set({...project,shots:shots.map((s,j)=>j===i?{...s,...data}:s)});
 }
 function shift(d){
  const next=shots.slice();
  [next[i],next[i+d]]=[next[i+d],next[i]];
  set({...project,shots:next});seek((i+d)*length+48);
 }
 async function load(e){
  const f=e.target.files[0]; if(!f)return;
  e.target.value="";
  try{
   const data=JSON.parse(await f.text());
   if(!cuts.includes(data.transition)||!Array.isArray(data.shots)||data.shots.length!==6||!data.shots.every(valid))throw Error();
   set({transition:data.transition,shots:data.shots});seek(48);warn("");
  }catch{warn("Choose a valid six-shot NJ Studio JSON file.")}
 }
 const ready=shots.every(valid);
 const preview=ready?project:{transition,shots:shots.map(s=>valid(s)?s:defaults[s.index])};
 return <>
 <header><strong><em>NJ</em> STUDIO</strong><span>Cut desk</span>
 <button onClick={()=>file.current.click()}>Open project</button>
 <input hidden type="file" accept=".json" ref={file} onChange={load}/>
 {ready?<a download="cut.json" href={"data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(project,null,2))}>Save JSON ↓</a>:<small>Finish text first</small>}</header>
 <main>
 <aside><small>SEQUENCE &nbsp; / &nbsp; 06</small>
 {shots.map(({index,title},j)=><button key={j} className={j===i?"active":""} onClick={()=>seek(j*length+48)}>
 <b style={{background:themes[index][3],color:themes[index][4]}}>{pad(j+1)}</b>
 <span>{themes[index][0]}<sub>{title}</sub></span><small>{pad(j*2)}s</small></button>)}
 </aside>
 <section><Player ref={player} component={Reel} inputProps={preview} compositionWidth={1080} compositionHeight={1920}
 fps={60} durationInFrames={720} initialFrame={48} loop controls style={{height:"100%",aspectRatio:"9 / 16"}}/></section>
 <article><small>INSPECTOR &nbsp; / &nbsp; {pad(i+1)}</small><h2>{themes[shot.index][0]}</h2>
 <label>{shot.index===5?"Count":"Headline"}<input value={shot.title} maxLength={shot.index===5?3:16} onChange={e=>update({title:shot.index===5?e.target.value.replace(/\D/g,""):e.target.value})}/></label>
 <label>Caption<input value={shot.caption} maxLength={32} onChange={e=>update({caption:e.target.value})}/></label>
 <label>Transition across reel<select value={transition} onChange={e=>set({...project,transition:e.target.value})}>{cuts.map(c=><option key={c}>{c}</option>)}</select></label>
 <label><input type="checkbox" checked={shot.ramp} onChange={e=>update({ramp:e.target.checked})}/> Speed ramp</label>
 <button disabled={!i} onClick={()=>shift(-1)}>← Earlier</button> <button disabled={i===5} onClick={()=>shift(1)}>Later →</button>
 <p>{error||(!ready?"Fill all titles and captions to save.":"1080 × 1920   /   60 fps   /   Silent")}</p>
 </article></main>
 <footer><small>PLAYHEAD &nbsp; {pad(Math.floor(frame/60))}s {pad(frame%60)}f &nbsp; / &nbsp; 12s</small>
 <input type="range" aria-label="Playhead" min="0" max="719" value={frame} onChange={e=>seek(+e.target.value)}/>
 <nav>{shots.map((s,j)=><button key={j} style={{borderColor:themes[s.index][4]}} onClick={()=>seek(j*length+48)}>{themes[s.index][0]}{s.ramp?" ↗":""}</button>)}</nav></footer>
 </>
}
createRoot(document.getElementById("root")).render(<Desk/>);
