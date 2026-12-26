"""Alloy. Procedural studio lighting and an articulated trefoil, rendered offline."""
import sys

import subprocess
import numpy as np
import moderngl as gl

VERT = """
#version 330
in vec2 uv;
uniform float t,zoom,split,roll;
out vec3 n,p;
out float u;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 axis(float a){
 float r=1.02+.43*cos(3.*a);
 return vec3(r*sin(2.*a), r*cos(2.*a), .58*sin(3.*a));
}
void main(){
 float a=uv.x;
 u=a;
 vec3 tangent=normalize(axis(a+.001)-axis(a-.001));
 vec3 b=normalize(cross(tangent,vec3(0,0,1)));
 vec3 c=cross(b,tangent);
 float phi=uv.y;
 float twist=3.*a+t*.78539816; vec3 old=b;b=b*cos(twist)+c*sin(twist);c=c*cos(twist)-old*sin(twist);
 float r=.30+.038*cos(3.*a-2.35619449*t);
 n=normalize(b*cos(phi)/1.48+c*sin(phi)/.48);
 p=axis(a)+r*(1.48*b*cos(phi)+.48*c*sin(phi));
 float pulse=sin(4.*a+t*3.);
 p+=split*(.42*cos(a*12.+t)*b+.48*pulse*c);
 float x=.38*sin(t*1.57079633)+.24;
 float y=.72*sin(t*.78539816);
 p.yz=rot(x)*p.yz;n.yz=rot(x)*n.yz;
 p.xz=rot(y)*p.xz;n.xz=rot(y)*n.xz;
 p.xy=rot(roll)*p.xy;n.xy=rot(roll)*n.xy;
 gl_Position=vec4(p.xy*vec2(1.,.5625)*zoom,-p.z,5.-p.z);
}
"""
FRAG = """
#version 330
in vec3 n,p;
in float u;
out vec4 color;
uniform float t,heat;
float band(float x,float w){return exp(-x*x/(w*w));}
void main(){
 vec3 N=normalize(n),V=normalize(vec3(0,0,5)-p);
 vec3 R=reflect(-V,N);
 float rim=pow(1.-abs(dot(V,N)),3.);
 float h=R.y+.24*R.x+.26*sin(t*1.57079633);
 vec3 ice=vec3(.26,.54,1.);
 vec3 fire=vec3(1.,.27,.055);
 vec3 key=mix(ice,fire,heat);
 vec3 fill=mix(vec3(.92,.79,.69),vec3(1.,.8,.54),heat);
 vec3 l=vec3(.002,.004,.011)+key*.07*band(h-.2,.45);
 l+=fill*(1.6*band(h-.46,.14)+2.2*band(h-.26,.022));
 l+=key*(2.2*band(h+.67,.18)+3.*band(R.x+.69,.046));
 l+=vec3(2.6)*band(R.x-.75,.018)*smoothstep(-.5,.5,R.z);
 l+=rim*(.12+key*.95);
 float q=fract(54.*u/6.2831853-t*.625);
 float w=max(fwidth(u)*8.59,.001);
 float groove=smoothstep(.0,.095+w,q)*smoothstep(.0,.07+w,1.-q);
 float seam=band(q-.13,.023+w*.25);
 float arc=pow(max(0.,cos(3.*u-t*2.35619449)),48.);
 l*=mix(.18+.82*groove, .92,smoothstep(.12,.48,w));
 l+=seam*(.15+arc*3.)*key;
 l+=arc*fire*1.8*(1.-groove);
 l*=.32+.68*smoothstep(-.7,.4,p.z);
 l=l/(1.+l);
 color=vec4(pow(l,vec3(.49)),1);
}
"""
BG = """
#version 330
out vec4 color;
uniform float t,heat;
uniform vec2 size;
void main(){
 vec2 z=(gl_FragCoord.xy-size*.5)/size.x;
 vec3 tint=mix(vec3(.13,.25,.49),vec3(.62,.16,.035),heat);
 float light=exp(-5.*dot(z-vec2(.26*sin(t*.78539816),.18),z-vec2(.26*sin(t*.78539816),.18)));
 color=vec4(vec3(.016,.019,.036)+tint*light*.83,1.);
}
"""
def ease(v):
    v=max(0,min(1,v))
    return v*v*(3-2*v)

def film(width, height):
    ctx=gl.create_standalone_context(require=330)
    target=ctx.simple_framebuffer((width,height),components=3)
    target.use()
    prog=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    back=ctx.program(vertex_shader="""#version 330
    void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}""",fragment_shader=BG)
    bg=ctx.vertex_array(back,[])
    back["size"].value=(width,height)
    m,k=768,80
    uv=np.stack(np.meshgrid(np.linspace(0,2*np.pi,m+1),np.linspace(0,2*np.pi,k+1),indexing="ij"),axis=-1)
    idx=np.arange((m+1)*(k+1)).reshape(m+1,k+1)[:-1,:-1].reshape(-1,1)
    mesh=ctx.vertex_array(prog,[(ctx.buffer(uv.astype("f4").tobytes()),"2f","uv")],
                          ctx.buffer((idx+[0,1,k+1,1,k+2,k+1]).astype("i4").tobytes()))
    def frame(i):
        i %= 480
        t=i/60
        zoom=5.1-3.05*ease((i-16)/94)+.09*np.sin(t*2)
        if 166<=i<281:
            zoom=3.4+1.05*ease((i-166)/115)
        elif i>=281:
            zoom=1.72+.32*ease((i-281)/100)+3.06*ease((i-409)/71)
        heat=ease((i-141)/31)*(1-ease((i-310)/66))
        for shader in [prog,back]:
            shader["t"].value=t
            shader["heat"].value=heat
        prog["zoom"].value=zoom
        prog["split"].value=.44*ease((i-183)/80)*(1-ease((i-290)/77))
        prog["roll"].value=((6.2831853-2.45)/8)*t+.85*ease((i-139)/51)+1.6*ease((i-254)/68)
        target.clear()
        ctx.disable(gl.DEPTH_TEST)
        bg.render(vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        mesh.render()
        return target.read(components=3,alignment=1)
    return frame

if __name__=="__main__":
    if sys.argv[1]=="preview":
        from PIL import Image
        draw=film(216,384)
        sheet=Image.new("RGB",(1296,384))
        for j,i in enumerate([0,62,114,211,321,405]):
            sheet.paste(Image.frombytes("RGB",(216,384),draw(i)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(216*j,0))
        sheet.save(sys.argv[2])
    else:
        draw=film(1080,1920)
        with subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","60","-i","-","-vf","vflip,scale=out_color_matrix=bt709,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","veryfast","-crf","15",sys.argv[1]],stdin=subprocess.PIPE) as proc:
            for i in range(480):
                proc.stdin.write(draw(i))
        sys.exit(proc.returncode)
