import {AbsoluteFill} from "remotion";
import {whipInOut} from "../../engine/primitives/curves";
import type {ReactNode} from "react";

export const cuts=["shutters","slide","zoom","flip","spin","glitch","iris"] as const;
export type Cut=typeof cuts[number];
const ease=(n:number)=>whipInOut(Math.max(0,Math.min(1,n)));

export function CutLayer({kind,f,ink,first,children}:{kind:Cut;f:number;first:boolean;ink:string;children:ReactNode}){
  const exit=ease((f-98)/22);
  const enter=first?0:1-ease(f/22);
  const progress=exit+enter;
  const signed=exit-enter;
  const moves:Record<Cut,string>={
    shutters:"none",
    slide:`translate3d(${-1080*signed}px,0,0)`,
    zoom:`scale(${1+1.2*progress})`,
    flip:`perspective(1800px) rotateY(${signed*90}deg)`,
    spin:`rotate(${signed*85}deg) scale(${1+progress})`,
    glitch:`translate3d(${progress*95*Math.sin(f*43)}px,0,0)`,
    iris:"none"
  };
  if(!cuts.includes(kind)) throw Error("Unknown transition");
  return <AbsoluteFill style={{background:"#161528",overflow:"hidden"}}>
    <AbsoluteFill style={{transform:moves[kind],opacity:kind==="zoom"||kind==="spin"?1-progress:1}}>{children}</AbsoluteFill>
    {kind==="shutters"&&Array.from({length:7},(_,i)=><div key={i} style={{position:"absolute",top:i*276,width:1080,height:278,background:ink,
      transform:`translate3d(${1080*(1-2*ease((f-99-i)/14))}px,0,0)`}}/>)}
    {kind==="iris"&&<div style={{position:"absolute",left:-660,top:-240,width:2400,height:2400,borderRadius:"50%",
      background:"#161528",transform:`scale(${progress})`}}/>}
    {kind==="glitch"&&Array.from({length:8},(_,i)=><div key={i} style={{position:"absolute",top:210*i+60,width:1080,height:38,
      background:i%2?"#f387c6":"#51ffda",opacity:progress*.65,transform:`translate3d(${720*Math.sin(i*9+f)}px,0,0)`}}/>)}
  </AbsoluteFill>;
}
