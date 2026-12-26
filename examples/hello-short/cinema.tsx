import "@fontsource/barlow-condensed/latin-800.css";
import {AbsoluteFill,Composition,OffthreadVideo,registerRoot,staticFile,useCurrentFrame} from "remotion";
import {CameraNullRig} from "../../engine/primitives/CameraNullRig";
import {studioSnap,whipInOut} from "../../engine/primitives/curves";

const mint="#63ffcb",cream="#fff4dd",navy="#101633",blue="#2448d8",red="#ee5036",gold="#ffcf76";
const {sin,cos}=Math;
const list=(n:number)=>Array.from({length:n},(_,i)=>i);
const unit=(n:number)=>Math.max(0,Math.min(1,n));
const rise=(n:number)=>studioSnap(unit(n));
const at=(x:number,y:number,z=0)=>`translate3d(${x}px,${y}px,${z}px)`;
const stops=[0,108,282,456,602];
const labels=["ONE CUT","01 / SIGNAL","02 / ATLAS","03 / TYPE","YOUR PICK"];
type Copy={hook:string;cta:string;foreground:string};
function Signal({f}:{f:number}){
 const u=whipInOut(unit(f/152));
 return <CameraNullRig rotateX={13+6*sin(f/43)} rotateY={-20+34*u} perspective={1850} z={-155+110*u}>
 <div style={{position:"absolute",top:540,left:-90,width:1260,height:780,border:"3px solid #82ecff77",borderRadius:42,background:"linear-gradient(145deg,#324352,#081522)",boxShadow:"0 45px 100px #020810",transformStyle:"preserve-3d"}}>
 {list(31).map(i=><div key={i} style={{position:"absolute",left:22+i*40,top:25,height:i%5?18:40,width:3,background:cream}}/>)}
 {[mint,"#8dc1ff"].map((c,row)=><div key={row} style={{position:"absolute",left:26,top:95+row*142,width:1200,height:122,display:"flex",gap:12}}>
 {list(4).map(i=><div key={i} style={{flex:1+i%2,borderRadius:14,border:"2px solid "+c,background:c+"26",display:"grid",placeItems:"center",color:c,fontSize:46,transform:at(0,55*(1-rise((f-i*6-row*3)/25)))}}>{["IN","MOVE","SYNC","OUT"][(i+row)%4]}</div>)}</div>)}
 <svg width="1200" height="190" style={{position:"absolute",left:24,top:380}}>
 <path d="M0 146 C280 146 200 26 400 26 S590 144 780 144 S970 30 1200 30" stroke={mint} strokeWidth="8" fill="none"/>
 {[[400,26],[780,144]].map(([x,y])=><circle key={x} cx={x} cy={y} r={15+4*sin(f/9)} fill={cream}/>)}</svg>
 {list(116).map(i=><div key={i} style={{position:"absolute",top:601,left:45+i*10,width:6,height:114,background:i/116<u?mint:"#81a4ca",transform:`scaleY(${.1+.85*Math.abs(sin(i*.5)*cos(i*.13))})`}}/>)}
 <div style={{position:"absolute",width:10,height:880,top:-50,background:cream,boxShadow:"0 0 30px "+mint,transform:at(42+1160*u,0,45)}}><div style={{background:mint,width:54,height:54,transform:"translateX(-22px) rotate(45deg)"}}/></div>
 </div></CameraNullRig>
}
function Atlas({f}:{f:number}){
 const p=whipInOut(unit((f-10)/125));
 const x=194+650*p,y=1250-1010*p+300*p*p;
 return <CameraNullRig rotateZ={-5+6*p} rotateX={13-8*p} scale={1.02+.06*sin(f/45)}>
 <svg width="1080" height="1920">
 {list(32).map(i=><path key={i} d={`M-80 ${490+i*29} Q220 ${800+i*26} 490 ${550+i*32} T1170 ${530+i*29}`} fill="none" stroke="#b7dfc5" opacity=".17" strokeWidth="2"/>)}
 <path d="M194 1250 L844 540" stroke={cream} strokeWidth="3" strokeDasharray="8 14" opacity=".55"/>
 <path d="M194 1250 Q519 745 844 540" fill="none" stroke={gold} strokeWidth="9" strokeDasharray="21 14" opacity=".45"/>
 <path d={`M194 1250 Q${194+325*p} ${1250-505*p} ${x} ${y}`} fill="none" stroke={gold} strokeWidth="9"/>
 <circle cx={x} cy={y} r="45" fill={gold} opacity=".23"/><circle cx={x} cy={y} r="19" fill={cream}/>
 {[[194,1250],[844,540]].map(([a,b],i)=><g key={i}><circle cx={a} cy={b} r={29+6*sin(f/10)} fill="none" stroke={gold} strokeWidth="4"/><text x={a} y={b+(i?-60:100)} fill={cream} fontSize="68" textAnchor="middle">{i?"DELHI":"JAIPUR"}</text></g>)}
 </svg></CameraNullRig>
}
function TypeWorld({f}:{f:number}){
 return <CameraNullRig rotateY={12*sin(f/36)} rotateX={8*cos(f/27)} perspective={1800}>
 {list(13).map(i=><div key={i} style={{position:"absolute",width:590,height:590,left:245,top:640,border:"35px solid "+(i%3?blue:red),borderRadius:i%3?"18px":"50%",transform:at(110*sin(f/42+i*.3),145*cos(i*.42+f/31),-510+i*38)+` rotate(${i*8+48*sin(f/59)}deg)`}}/>)}
 {list(7).map(i=><div key={i} style={{position:"absolute",left:480,top:900,width:116,height:116,borderRadius:"50%",background:"radial-gradient(circle at 32% 23%,#ffcf98,#ed492c 46%,#7d211b)",transform:at(378*cos(i*.9+f/62),480*sin(i*.9+f/62),40+60*sin(i))}}/>)}
 <div style={{position:"absolute",top:798,width:"100%",fontSize:276,color:cream,textShadow:"9px 12px "+navy+",18px 24px "+navy,transform:at(0,0,105)+` scale(${.4+.6*rise(f/32)})`}}>MOVE</div>
 </CameraNullRig>
}
function Cinema({hook,cta,foreground}:Copy){
 const frame=useCurrentFrame(),s=stops.filter(v=>frame>=v).length-1,f=frame-stops[s],a=frame/36;
 const color=s===3?navy:cream;
 return <AbsoluteFill style={{background:["#061a21","#07131e","#173a36",cream,navy][s],fontFamily:"Barlow Condensed",fontWeight:800,color,textAlign:"center",overflow:"hidden"}}>
 <AbsoluteFill style={{backgroundImage:"linear-gradient(#86bcd215 2px,transparent 2px),linear-gradient(90deg,#86bcd215 2px,transparent 2px)",backgroundSize:"90px 90px",transform:`scale(1.18) translateY(${32*sin(a)}px)`}}/>
 {s===1?<Signal f={f}/>:s===2?<Atlas f={f}/>:s===3?<TypeWorld f={f}/>:<>
 <div style={{position:"absolute",top:405,width:"100%",fontSize:Math.min(290,1560/(s?cta:hook).length),lineHeight:1,transform:`scale(${1.22-.22*rise(f/21)+.02*sin(a)})`}}>{s?cta:hook}</div>
 <div style={{position:"absolute",top:728,width:"100%",color:mint,fontSize:212,transform:at(0,60*(1-rise(f/24))+10*cos(a))}}>{s?"1 / 2 / 3":"3 STYLES"}</div>
 {s===0&&foreground&&<OffthreadVideo muted src={staticFile(foreground)} style={{position:"absolute",width:1080,height:1920,objectFit:"cover"}}/>}
 {list(100).map(i=><div key={i} style={{position:"absolute",left:534,top:1260,width:12,height:12,borderRadius:8,background:i%4?mint:cream,transform:at((240+162*cos(i*.12+a))*sin(i*.19+a),144*cos(i*.38+a)+46*sin(a+i*.3))}}/>)}
 </>}
 <div style={{position:"absolute",top:125,width:"100%",fontSize:48,letterSpacing:7}}>NJ STUDIO / {labels[s]}</div>
 {s>0&&s<4&&<div style={{position:"absolute",top:212,width:"100%",fontSize:136,transform:at(0,30*(1-rise(f/18)))}}>{["","CUT ON SOUND","TRACE A ROUTE","BEND TYPE"][s]}</div>}
 <div style={{position:"absolute",top:1570,width:"100%",fontSize:59,letterSpacing:2,transform:at(0,7*sin(a))}}>{["WATCH THE SWITCH","PLAYHEAD / 60 FPS","SCHEMATIC ROUTE","DEPTH / PARALLAX","SIGNAL  /  ATLAS  /  TYPE"][s]}</div>
 {stops.slice(1).map((cut,i)=>Math.abs(frame-cut)<13&&<AbsoluteFill key={cut} style={{background:"linear-gradient(110deg,"+[mint,gold,red,blue][i]+",#182241)",transform:at(1390*(1-2*whipInOut(unit((frame-cut+12)/24))),0)+" skewX(-8deg)"}}/>)}
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="Cinema" component={Cinema} width={1080} height={1920} fps={60} durationInFrames={720} defaultProps={{hook:"ONE CUT",cta:"PICK ONE",foreground:""}}/>);
