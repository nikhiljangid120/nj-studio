import "@fontsource/barlow-condensed/latin-800.css";
import {AbsoluteFill,Composition,Img,registerRoot,useCurrentFrame} from "remotion";
import {studioSnap,whipInOut} from "../../engine/primitives/curves";
import home from "../flyeng/screens/home.webp";
import code from "../flyeng/screens/code.webp";
import learn from "../flyeng/screens/learn.webp";
import catalog from "../flyeng/screens/catalog.webp";
import lab from "../flyeng/screens/visual.webp";
import tools from "../flyeng/screens/tools.webp";
const unit=(x:number)=>Math.min(1,Math.max(0,x));
const snap=(x:number)=>studioSnap(unit(x)),ease=(x:number)=>whipInOut(unit(x));
const {sin,cos}=Math;
const cyan="#44deff",lime="#b6fc37",amber="#ffb960";
const move=(x:number,y:number,z=0)=>`translate3d(${x}px,${y}px,${z}px)`;
const cuts=[0,51,105,211,264,344,424,478,583,636];
function fragment(src:string,x:number,y:number,w:number,h:number,width:number,top:number,transform:string,edge=false){
 const k=width/w;
 return <div style={{position:"absolute",left:540-width/2,top,width,height:h*k,overflow:"hidden",borderRadius:edge?42:0,
 transform,boxShadow:edge?"0 0 0 3px #ffffff35,0 20px 70px #000a":"none"}}>
 <Img src={src} style={{position:"absolute",width:480*k,left:-x*k,top:-y*k}}/></div>
}
function pointer(x:number,y:number,t:number){
 const p=ease((t+25)/25);
 return <div style={{position:"absolute",left:x,top:y,opacity:snap((t+25)/8),transform:move(480*(1-p),420*(1-p))}}>
 <div style={{position:"absolute",width:200,height:200,left:-100,top:-100,borderRadius:120,border:"7px solid white",opacity:t<0?0:1-unit(t/17),transform:`scale(${snap(t/17)})`}}/>
 <svg width="109" height="134" viewBox="0 0 90 110" style={{transformOrigin:"0 0",transform:`scale(${1-.28*Math.exp(-t*t/16)})`}}><path d="M6 7L77 62L44 66L26 98Z" fill="white" stroke="#080b11" strokeWidth="5" strokeLinejoin="round"/></svg></div>
}
function Flyeng(){
 const f=useCurrentFrame(),s=cuts.filter(c=>c<=f).length-1,t=f-cuts[s],a=f/36;
 const accent=[cyan,cyan,cyan,lime,lime,lime,amber,amber,cyan,cyan][s];
 const flash=1-ease(t/10);
 const zoom=1+.09*sin(a);
 const heading=(label:string,top:number,size:number,color="white")=><div style={{position:"absolute",width:"100%",top,fontSize:size,lineHeight:.94,letterSpacing:-3,color,transform:move(0,34*(1-snap(t/18))+7*sin(a))}}>{label}</div>;
 const bars=[5,2,8,1,12,4,10,11,7,3,9,6];
 const ordered=bars.slice();
 for(let i=0;i<Math.min(12,Math.floor(t/6));i++){
  const j=ordered.indexOf(i+1);[ordered[i],ordered[j]]=[ordered[j],ordered[i]];
 }
 return <AbsoluteFill style={{background:"#030508",color:"white",fontFamily:"Barlow Condensed",fontWeight:800,textAlign:"center",overflow:"hidden",perspective:1650}}>
 <AbsoluteFill style={{background:`radial-gradient(ellipse at 50% 55%,${accent}42,transparent 63%)`,transform:`scale(${zoom})`}}/>
 {Array.from({length:32},(_,i)=><div key={i} style={{position:"absolute",top:960,left:540,width:3,height:95+90*cos(i),background:accent,opacity:.08+.17*flash,transform:`rotate(${i*11.25}deg) translateY(${-760+120*sin(i+a)+290*flash}px)`}}/>)}
 {s===0&&<>
 {heading("BUILD",424,320)}
 <div style={{position:"absolute",top:724,width:1080,fontSize:300,color:cyan,lineHeight:1,transform:`scale(${1.45-.45*snap(t/20)}) rotate(${-4+3*sin(a)}deg)`}}>SKILLS</div>
 {bars.map((v,i)=><div key={i} style={{position:"absolute",left:140+68*i,top:1150,width:46,height:210,background:cyan,transformOrigin:"bottom",transform:`scaleY(${.15+.82*Math.abs(sin(v+t/9))})`}}/>)}</>}
 {s===1&&<>{fragment(home,132,79,216,112,1040,490,`scale(${1.6-.67*snap(t/28)})`)}
 {fragment(home,171,237,62,31,478,1150,`scale(${zoom})`,true)}{pointer(607,1260,t-27)}</>}
 {s===2&&<>{heading("PICK A TRACK",230,139,cyan)}
 {[0,1,2].map(i=><div key={i}>{fragment(learn,35+i*140,35,130,94,635,470+i*320,
 move((i-1)*105+1150*(1-snap((t-8*i)/35)),12*sin(i+a),i*30)+` rotateY(${-12+8*sin(a)}deg) rotateZ(${-8+i*6}deg)`,true)}</div>)}
 {pointer(679,1320,t-79)}</>}
 {s===3&&<>{fragment(catalog,174,186,132,96,860,641,`rotateY(${25*(1-snap(t/25))-7}deg) scale(${.65+.35*snap(t/24)+.4*ease((t-32)/21)})`,true)}{pointer(335,1165,t-27)}</>}
 {s===4&&<>{fragment(code,114,72,252,103,992,360,`scale(${1.3-.3*snap(t/26)})`)}
 {fragment(code,69,186,202,108,917,912,`rotateX(10deg) rotateY(${9*sin(a)}deg) translateY(${700*(1-snap(t/29))}px)`,true)}
 {pointer(480,698,t-54)}</>}
 {s===5&&<>{heading("RUN IT",282,212,lime)}
 <div style={{position:"absolute",top:668,left:84,width:912,padding:"92px 60px",textAlign:"left",fontSize:67,lineHeight:1.55,background:"#08100c",border:"2px solid #92fa5766",borderRadius:46,transform:`rotateY(${10*cos(a)}deg) scale(${zoom})`}}>
 <span style={{color:lime}}>&gt; </span>{"sorted([5, 2, 8, 1])".slice(0,Math.floor(t*.72))}<br/>
 <div style={{opacity:snap((t-27)/8),color:lime,fontSize:110}}>[1, 2, 5, 8]</div></div>
 {pointer(615,970,t-54)}</>}
 {s===6&&<>{fragment(lab,29,123,164,133,896,537,`scale(${1.45-.45*snap(t/22)}) rotateZ(${4*sin(a)}deg)`,true)}{pointer(344,1170,t-27)}</>}
 {s===7&&<>{heading("SEE IT SORT",330,163,amber)}
 {bars.map((v,i)=>{
 const step=Math.min(12,Math.floor(t/6)),next=ordered.slice();
 if(step<12){const j=next.indexOf(step+1);[next[step],next[j]]=[next[j],next[step]]}
 const x=ordered.indexOf(v),y=next.indexOf(v);
 return <div key={i} style={{position:"absolute",left:94,bottom:530,width:58,height:v*59,background:v<=step?cyan:amber,borderRadius:12,transformOrigin:"bottom",transform:move(76*(x+(y-x)*ease(t%6/6)),0)+` scaleY(${snap(t/14)+.024*sin(a+i)})`}}/>})}
 <div style={{position:"absolute",top:1432,left:78,width:924,height:5,background:cyan,transformOrigin:"left",transform:`scaleX(${ease(t/86)})`}}/></>}
 {s===8&&<>{fragment(tools,106,53,268,80,990,338,`scale(${zoom})`)}
 {[0,1,2].map(i=><div key={i}>{fragment(catalog,34+140*i,83,131,96,610,720+115*i,move((i-1)*178,790*(1-snap((t-5*i)/23)),i*38)+` rotate(${(i-1)*14+3*sin(a)}deg)`,true)}</div>)}</>}
 {s===9&&<>{fragment(home,74,7,61,18,866,650,`scale(${.69+.31*snap(t/24)+.022*sin(a)})`)}
 <div style={{position:"absolute",top:1050,left:117,width:846,padding:33,borderRadius:120,fontSize:64,background:cyan,color:"#030508",transform:move(0,165*(1-snap((t-5)/26))+8*sin(a))}}>flyeng-career.vercel.app</div>
 {pointer(805,1128,t-55)}</>}
 {s>0&&<AbsoluteFill style={{background:accent,opacity:.19*flash}}/>}
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="Flyeng" component={Flyeng} width={1080} height={1920} fps={60} durationInFrames={720}/>);
