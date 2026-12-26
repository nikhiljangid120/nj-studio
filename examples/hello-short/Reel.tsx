import {CutLayer, type Cut} from "./CutLayer";
import "@fontsource/barlow-condensed/latin-800.css";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {CameraNullRig} from "../../engine/primitives/CameraNullRig";
import {studioSnap, whipInOut} from "../../engine/primitives/curves";

export const themes = [
  ["Launch","NOVA","PRODUCT DESIGN","#191334","#bca6ff","#fff7ee"],
  ["Agency","FORM","ART DIRECTION","#ff582e","#15151c","#15151c"],
  ["Route","DELHI","JAIPUR / DELHI","#082f32","#baff76","#fffbe8"],
  ["Facts","60 FPS","FRAMES IN ONE SECOND","#fff4dc","#1e42da","#121630"],
  ["Portfolio","DESIGN","SELECTED WORK","#241826","#ffacd3","#fff5de"],
  ["Recap","100","FOLLOWERS  /  THANK YOU","#2125a2","#ffda48","#fffced"]
] as const;
const each=(n:number)=>Array.from({length:n},(_,i)=>i);
const {sin,cos,PI}=Math;
export const clamp=(t:number)=>Math.max(0,Math.min(t,1));
const pop=(t:number)=>studioSnap(clamp(t));
export const move=(x:number,y:number,z=0)=>`translate3d(${x}px,${y}px,${z}px)`;
export const length=120;
export type Props={title:string; caption:string};

export function Scene({index,f,title,caption}:Props & {index:number;f:number}){
  const [id,,,bg,accent,ink]=themes[index];
  const t=f/length, a=2*PI*t, p=pop(f/36);
  if(index===5 && !/^\d{1,3}$/.test(title)) throw Error("Recap expects one to three digits");
  const text=title.toUpperCase();
  const scramble=Array.from(text,(c,i)=>f>5+i*3?c:String.fromCharCode(65+(f*7+i*11)%26)).join("");
  const count=Math.round(60*whipInOut(clamp(f/72)));
  return <AbsoluteFill style={{background:bg,color:ink,fontFamily:"Barlow Condensed",fontWeight:800,overflow:"hidden"}}>
    <CameraNullRig rotateY={7*sin(a)} rotateX={5*cos(a)} z={-130*(1-p)+22*sin(a)} perspective={1600}>
      <div style={{position:"absolute",left:540,top:935,transformStyle:"preserve-3d"}}>
        {id==="Launch"&&each(22).map(i=><div key={i} style={{position:"absolute",left:-266,top:-266,width:490,height:490,
          borderRadius:122,border:"21px solid "+(i%5?accent:ink),
          transform:move(0,0,(i-11)*21)+` rotateY(${33*sin(a)+18}deg) rotateZ(${i*(3+5*p)+45*cos(a)}deg) scale(${.5+i*.021})`}}/>)}
        {id==="Agency"&&each(16).map(i=><div key={i} style={{position:"absolute",left:-76,top:-390,width:152,height:780,
          borderRadius:90,background:i%2?ink:"#fff4d8",transform:`rotate(${i*11.25+90*whipInOut(t)}deg) scaleY(${.74+.25*sin(a+i*.65)})`}}/>)}
        {id==="Route"&&<>
          <div style={{position:"absolute",left:-420,top:-420,width:840,height:840,borderRadius:"50%",border:"3px solid "+accent,overflow:"hidden",
            transform:`scale(${.75+.25*p+.03*sin(a)}) rotate(-14deg)`}}>
            {each(13).map(i=><div key={i} style={{position:"absolute",inset:"0 "+(i*31)+"px",border:"2px solid #397270",borderRadius:"50%",transform:`rotate(${i%2?90:0}deg)`}}/>)}
          </div>
          {each(29).map(i=>{
            const u=i/28,r=i%28===0?27:7;
            return <div key={i} style={{position:"absolute",left:-r,top:-r,width:2*r,height:2*r,background:accent,borderRadius:"50%",
              transform:move(-280+560*u,205-360*u-210*sin(PI*u))+` scale(${pop((f-i*2)/13)})`}}/>
          })}
          {["JAI","DEL"].map((city,i)=><div key={city} style={{position:"absolute",left:i?218:-338,top:i?-130:235,fontSize:60,background:bg,padding:"0 18px"}}>{city}</div>)}
        </>}
        {id==="Facts"&&each(60).map(i=><div key={i} style={{position:"absolute",left:-34,top:-34,width:68,height:68,
          borderRadius:i<count?34:9,background:i<count?accent:"#d9ccb4",
          transform:move((i%10-4.5)*88,(Math.floor(i/10)-2.5)*95+10*sin(a+i*.52))}}/>)}
        {id==="Portfolio"&&each(5).map(i=><div key={i} style={{position:"absolute",left:-220,top:-314,width:440,height:628,
          borderRadius:36,background:[accent,"#ff6b42","#e7ff74","#a590ff",ink][i],color:bg,overflow:"hidden",
          transform:move((i-2)*104*p,Math.abs(i-2)*52+26*sin(a+i),i*12)+` rotate(${(i-2)*11*p+6*sin(a+i)}deg)`}}>
          <div style={{fontSize:50,padding:32}}>NJ / 0{i+1}</div>
          {each(10).map(j=><div key={j} style={{position:"absolute",border:"14px solid "+bg,width:430,height:430,borderRadius:"50%",left:-110+j*29,top:160+20*cos(a+j*.4)}}/>)}
        </div>)}
        {id==="Recap"&&<>
          {each(72).map(i=>{
            const u=(t+i%7/7)%1,b=i*2.4,r=160+350*pop(u);
            return <div key={i} style={{position:"absolute",width:15,height:46,background:i%2?accent:ink,
              transform:move(r*cos(b),r*sin(b))+` rotate(${i+u*420}deg) scale(${sin(PI*u)})`}}/>
          })}
          <div style={{position:"absolute",left:-440,top:-285,width:880,textAlign:"center",fontSize:435,color:accent,
            transform:`scale(${.8+.2*p+.035*sin(a)})`}}>{Math.round(Number(title)*clamp(pop(f/50)))}</div>
        </>}
      </div>
    </CameraNullRig>
    <AbsoluteFill style={{alignItems:"center",pointerEvents:"none"}}>
      <div style={{position:"absolute",top:130,width:880,display:"flex",justifyContent:"space-between",fontSize:48,letterSpacing:5}}>
        <span>NJ / STUDIO</span><span>0{index+1} / {id.toUpperCase()}</span>
      </div>
      <div style={{position:"absolute",top:230,fontSize:Math.min(224,1080/text.length),transform:move(0,44*(1-p)+9*sin(a))}}>
        {index===5?"WE HIT":index===0?scramble:text}
      </div>
      <div style={{position:"absolute",top:1490,fontSize:Math.min(82,1220/caption.length),letterSpacing:1,transform:move(10*cos(a),0)}}>{caption}</div>
      <div style={{position:"absolute",top:1660,width:870,height:14,background:accent,transformOrigin:"left",transform:`scaleX(${.12+.88*whipInOut(t)})`}}/>
    </AbsoluteFill>
  </AbsoluteFill>;
}

export const defaults=themes.map(([,title,caption],index)=>({index,title:String(title),caption:String(caption),ramp:false}));
export type Project={transition:Cut; shots?:typeof defaults};
export function Reel({transition,shots=defaults}:Project){
  const frame=useCurrentFrame(),slot=Math.floor(frame/length),f=frame%length;
  const {index,title,caption,ramp}=shots[slot];
  // Positive speed throughout. Keep both shot boundaries fixed.
  const u=f/(length-1);
  const clock=ramp?Math.round((u+.72*Math.sin(2*PI*u)/(2*PI))*(length-1)*100)/100:f;
  return <CutLayer kind={transition} first={slot===0} f={f} ink={themes[index][5]}>
    <Scene index={index} f={clock} title={title} caption={caption}/>
  </CutLayer>;
}
