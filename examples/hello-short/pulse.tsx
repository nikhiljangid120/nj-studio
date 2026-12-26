import "@fontsource/barlow-condensed/latin-800.css";
import {AbsoluteFill,Composition,registerRoot,useCurrentFrame} from "remotion";
import {studioSnap,whipInOut} from "../../engine/primitives/curves";

const clamp=(x:number)=>Math.max(0,Math.min(1,x));
const lime="#d7ff4e", ink="#101112", white="#f5f4ed";
const beats=[0,79,158,238,344,424];
const titles=["ONE DIAL.","TURN IT.","GO LOUD.","TAP ONCE.","SILENCE.","PULSE"];
const knobs=[-110,-45,112,112,112,-30];
const metal="conic-gradient(from 20deg,#888,#f7f6ef,#999da1,#dadbd7,#ffffff,#707477,#f2f4f0,#888)";
const round={position:"absolute",inset:0,borderRadius:"50%"} as const;
function Pulse(){
 const f=useCurrentFrame(), s=beats.filter(b=>b<=f).length-1,t=f-beats[s];
 const snap=studioSnap(clamp(t/36)), drift=Math.sin(f/44);
 const angle=knobs[Math.max(0,s-1)]+(knobs[s]-knobs[Math.max(0,s-1)])*whipInOut(clamp(t/30));
 const mute=f>=258&&f<424;
 const light=s===1||s===3, accent=s===2?ink:lime;
 const zoom=[1,1.55,1.05,1.24,.82,.94][s]+.034*drift+.23*(1-snap);
 const press=Math.exp(-(((f-258)/5)**2));
 return <AbsoluteFill style={{background:s===2?lime:light?white:"radial-gradient(ellipse at 50% 55%,#38393b,#0b0c0e 76%)",
 color:light||s===2?ink:white,fontFamily:"Barlow Condensed",fontWeight:800,textAlign:"center",overflow:"hidden"}}>
 <div style={{position:"absolute",top:100,left:80,right:80,display:"flex",justifyContent:"space-between",fontSize:38,letterSpacing:6}}>
 <span>PULSE / 01</span><span>AUDIO CONTROL</span></div>
 <div style={{position:"absolute",top:195,width:"100%",fontSize:s===5?305:222,letterSpacing:-5,lineHeight:1,
 transform:`translate3d(0,${(1-snap)*75+drift*7}px,0)`}}>{titles[s]}</div>
 <div style={{position:"absolute",top:640,left:195,width:690,height:690,perspective:1800}}>
 <AbsoluteFill style={{transformStyle:"preserve-3d",transform:`translate3d(${s===1?-165:0}px,${drift*17}px,0) scale(${zoom}) rotateX(${[38,49,9,42,25,32][s]+6*drift}deg) rotateZ(${-14+12*Math.sin(f/67)+24*(1-snap)}deg)`}}>
 {Array.from({length:7},(_,i)=><AbsoluteFill key={i} style={{borderRadius:145,background:i===6?"linear-gradient(135deg,#fff,#b4b6b5 57%,#e4e5e0)":i===1?ink:"linear-gradient(90deg,#656868,#ccc,#565659)",
 transform:`translateZ(${i*8-48}px)`,boxShadow:i===0?"0 64px 76px #0008":"inset 0 0 0 2px #ffffff39"}}/>)}
 <div style={{...round,inset:54,background:ink,transform:"translateZ(2px)",boxShadow:"0 2px 4px #fff,inset 0 8px 18px #000"}}>
 {Array.from({length:51},(_,i)=>{const a=-125+i*5;return <div key={i} style={{position:"absolute",left:288,top:278,width:6,height:i%5?15:27,borderRadius:4,
 background:mute?"#595a5a":a<=angle?lime:"#696a6d",transform:`rotate(${a}deg) translateY(-261px)`}}/>})}
 <div style={{position:"absolute",bottom:8,width:"100%",fontSize:32,letterSpacing:4,color:mute?"#ff7954":lime}}>{mute?"MUTE":"VOL"}</div>
 </div>
 {Array.from({length:9},(_,i)=><div key={i} style={{...round,inset:126,background:i===8?metal:"linear-gradient(90deg,#555,#fff,#838588,#444)",
 transform:`translateZ(${10+i*9-22*press}px) rotate(${i===8?angle:0}deg)`,boxShadow:i===0?"0 28px 36px #000":"inset 0 0 0 2px #0002"}}>
 {i===8&&<><div style={{...round,inset:11,background:"repeating-radial-gradient(#ffffff19 0 1px,#0001 2px 3px)"}}/><div style={{position:"absolute",top:12,left:213,width:12,height:68,borderRadius:6,background:ink}}/></>}
 </div>)}
 </AbsoluteFill></div>
 <div style={{position:"absolute",top:1500,width:"100%",display:"flex",gap:9,height:95,alignItems:"center",justifyContent:"center"}}>
 {Array.from({length:47},(_,i)=><div key={i} style={{background:light?ink:accent,width:8,height:88,borderRadius:5,transform:`scaleY(${mute?.06:.16+.82*Math.abs(Math.sin(i*.32+f*.11)*Math.cos(i*.15-f*.07))})`}}/>)}
 </div>
 <div style={{position:"absolute",top:1640,width:"100%",fontSize:58,letterSpacing:4}}>{["DESKTOP AUDIO","FINE CONTROL","VOLUME UP","PUSH TO MUTE","AUDIO OFF","EXPLORE NJ STUDIO"][s]}</div>
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="Pulse" component={Pulse} width={1080} height={1920} fps={60} durationInFrames={528}/>);
