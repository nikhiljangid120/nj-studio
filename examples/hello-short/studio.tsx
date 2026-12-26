import {AbsoluteFill, Composition, OffthreadVideo, registerRoot, staticFile, useCurrentFrame} from "remotion";
import {Reel,Scene,themes,length,move,clamp,type Props,defaults} from "./Reel";
import type {Cut} from "./CutLayer";
import {whipInOut} from "../../engine/primitives/curves";
const {sin,cos,PI}=Math;
function Presenter({file,title,caption,centers=[]}:Props & {file:string;centers?:number[]}){
  const f=useCurrentFrame(),a=f*PI/120;
  const k=Math.floor(f/12), blend=whipInOut((f%12)/12);
  const current=centers[Math.min(k,centers.length-1)]??50;
  const x=current+((centers[k+1]??current)-current)*blend;
  const tracked=centers.length>0;
  return <AbsoluteFill style={{background:"#10192d",color:"#fff9de",fontFamily:"Barlow Condensed",fontWeight:800,overflow:"hidden"}}>
    <div style={{textAlign:"center",fontSize:160,transform:move(0,55+10*sin(a))}}>{title}</div>
    <div style={{position:"absolute",inset:tracked?"275px 144px 237px":"315px 60px 400px",overflow:"hidden",borderRadius:56}}>
      {file?<OffthreadVideo src={staticFile(file)} style={{width:"100%",height:"100%",objectFit:"cover",objectPosition:tracked?`${x}% 75%`:"center",transformOrigin:tracked?`${x}% 85%`:"center",transform:`scale(${1.09+.035*sin(a)})`}}/>:
        <AbsoluteFill style={{background:"#2c435c",justifyContent:"center",alignItems:"center",fontSize:72,transform:`scale(${.94+.03*cos(a)})`}}>YOUR CLIP</AbsoluteFill>}
    </div>
    <div style={{position:"absolute",bottom:tracked?100:220,width:"100%",textAlign:"center",color:"#ceff75",fontSize:80,transform:move(0,12*sin(a))}}>{caption}</div>
  </AbsoluteFill>;
}
const base={width:1080,height:1920,fps:60};
registerRoot(()=> <>
  <Composition id="Showreel" component={Reel} defaultProps={{transition:"shutters" as Cut,shots:defaults}} {...base} durationInFrames={720}/>
  {themes.map(([id,title,caption],index)=><Composition key={id} id={id} {...base} durationInFrames={length}
    component={(props:Props)=><Scene {...props} index={index} f={useCurrentFrame()}/>} defaultProps={{title,caption}}/>)}
  <Composition id="Presenter" component={Presenter} {...base} durationInFrames={600} defaultProps={{file:"",centers:[] as number[],title:"INSIDE NJ",caption:"HOW IT WORKS"}}/>
</>);
