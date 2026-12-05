// Column-major matrices for the original dependency-free WebGL renderer.
export const add=(a,b)=>a.map((x,i)=>x+b[i]);
export const sub=(a,b)=>a.map((x,i)=>x-b[i]);
export const mul=(a,s)=>a.map(x=>x*s);
export const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
export const length=a=>Math.hypot(...a);
export const unit=a=>mul(a,1/(length(a)||1));
export const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
export const lerp=(a,b,t)=>a+(b-a)*t;
export function multiply(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;}
export function perspective(fov,aspect,near=.1,far=2500){const f=1/Math.tan(fov/2);return new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+near)/(near-far),-1,0,0,2*far*near/(near-far),0]);}
export function lookAt(eye,target){const z=unit(sub(eye,target)),x=unit(cross([0,1,0],z)),y=cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1]);}
export function transform(p=[0,0,0],s=[1,1,1],yaw=0,pitch=0,roll=0){
 const c=Math.cos(yaw),n=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch),r=Math.cos(roll),q=Math.sin(roll);
 const Y=new Float32Array([c,0,-n,0,0,1,0,0,n,0,c,0,0,0,0,1]);
 const X=new Float32Array([1,0,0,0,0,a,b,0,0,-b,a,0,0,0,0,1]);
 const Z=new Float32Array([r,q,0,0,-q,r,0,0,0,0,1,0,0,0,0,1]);
 const o=multiply(multiply(Y,X),Z);for(let k=0;k<3;k++)for(let j=0;j<3;j++)o[k*4+j]*=s[k];o[12]=p[0];o[13]=p[1];o[14]=p[2];return o;
}
export function project(p,m,w,h){const v=[...p,1],q=[0,0,0,0];for(let r=0;r<4;r++)for(let k=0;k<4;k++)q[r]+=m[k*4+r]*v[k];return{x:(q[0]/q[3]+1)*w/2,y:(1-q[1]/q[3])*h/2,visible:q[3]>0&&Math.abs(q[0]/q[3])<1.1&&Math.abs(q[1]/q[3])<1.1};}
export function random(seed=71){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
