import {add,sub,mul,unit,multiply,perspective,lookAt,transform,project,random} from './math.js';

// Separate materials keep planet sampling and atmosphere math out of ship/rock fragments.
// Illumination is interpolated from smooth vertex normals; planet terrain is baked once at boot.
const VS=`precision highp float;
attribute vec3 aPosition,aNormal,aColor; attribute float aEmission;
uniform mat4 uModel,uVP;uniform mat3 uNormal;uniform float uMode;
varying vec3 vNormal,vPosition,vLocal,vColor,vLight;varying float vEmission;
void main(){vec4 p=uModel*vec4(aPosition,1.);vPosition=p.xyz;vLocal=aPosition;
 vNormal=normalize(uNormal*aNormal);vColor=aColor;vEmission=aEmission;
 float diffuse=max(0.,dot(vNormal,normalize(vec3(-.65,.55,.65))));float fill=max(0.,dot(vNormal,normalize(vec3(.7,.1,-.6))));
 vLight=vec3(.065,.09,.15)+diffuse*vec3(.94,1.08,1.28)+fill*vec3(.035,.07,.11);
 gl_Position=uVP*p;gl_PointSize=1.2+aEmission*2.3;}`;
const FS={
 solid:`precision highp float;uniform vec3 uTint;varying vec3 vColor,vLight;varying float vEmission;
 void main(){vec3 c=vColor*uTint*(vLight+vEmission*1.5);gl_FragColor=vec4(c/(c+vec3(.5))*1.4,1.);}`,
 metal:`precision highp float;uniform vec3 uTint,uEye;varying vec3 vColor,vLight,vNormal,vPosition;varying float vEmission;
 void main(){vec3 N=normalize(vNormal),V=normalize(uEye-vPosition),L=normalize(vec3(-.65,.55,.65));float spec=pow(max(0.,dot(N,normalize(L+V))),44.);float rim=pow(1.-max(0.,dot(N,V)),4.);vec3 c=vColor*uTint*(vLight+vEmission*1.5)+spec*vec3(.48,.62,.8)+rim*vec3(.015,.045,.075);gl_FragColor=vec4(c/(c+vec3(.5))*1.4,1.);}`,
 planet:`precision highp float;uniform sampler2D uPlanetTex;varying vec3 vColor,vLight;
 void main(){vec4 t=texture2D(uPlanetTex,vColor.xy);vec3 c=t.rgb*(vLight+t.a*.9);gl_FragColor=vec4(c/(c+vec3(.5))*1.4,1.);}`,
 atmosphere:`precision highp float;uniform vec3 uEye,uTint;varying vec3 vPosition,vNormal;
 void main(){float r=1.-max(0.,dot(normalize(vNormal),normalize(uEye-vPosition)));r=r*r*r;gl_FragColor=vec4(uTint*r*.65,r*.4);}`,
 stars:`precision highp float;varying vec3 vColor;varying float vEmission;
 void main(){vec2 p=gl_PointCoord-.5;if(dot(p,p)>.25)discard;gl_FragColor=vec4(vColor*(.65+vEmission),1.);}`
};

export class Renderer{
 constructor(canvas){
  this.canvas=canvas;this.gl=canvas.getContext('webgl',{alpha:true,antialias:false,preserveDrawingBuffer:false,powerPreference:'high-performance'});
  if(!this.gl)throw new Error('A WebGL graphics context is required for the flight deck.');
  const g=this.gl,shader=(type,src)=>{const s=g.createShader(type);g.shaderSource(s,src);g.compileShader(s);if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(s));return s;};
  this.programs={};for(const [name,fs]of Object.entries(FS)){
   const program=g.createProgram();g.attachShader(program,shader(g.VERTEX_SHADER,VS));g.attachShader(program,shader(g.FRAGMENT_SHADER,fs));
   ['Position','Normal','Color','Emission'].forEach((a,i)=>g.bindAttribLocation(program,i,'a'+a));
   g.linkProgram(program);if(!g.getProgramParameter(program,g.LINK_STATUS))throw new Error(g.getProgramInfoLog(program));
   const uniform={};for(const n of ['Model','VP','Normal','Eye','Tint'])uniform[n]=g.getUniformLocation(program,'u'+n);
   this.programs[name]={program,uniform};
  }
  const debug=g.getExtension('WEBGL_debug_renderer_info');this.software=debug&&/SwiftShader|llvmpipe|software/i.test(g.getParameter(debug.UNMASKED_RENDERER_WEBGL));
  this.meshes={};this.rigs={};this.sphere=this.buffer(sphere(24,16));this.planet=this.buffer(sphere(64,40,false,true));this.rock=this.buffer(sphere(24,16,true));this.rockFar=this.buffer(sphere(16,10,true));this.torus=this.buffer(torus());this.cube=this.buffer(box());
  this.planetTextures=[0,1,2].map(k=>this.planetTexture(k));
  this.gold=this.buffer(torus(64,8,.045,[.63,.36,.10]));this.cyan=this.buffer(torus(64,8,.018,[.04,.65,.8],.7));
  const rng=random(34544190),stars=[];for(let i=0;i<1700;i++){const p=unit([rng()-.5,rng()-.5,rng()-.5]);stars.push(...mul(p,850+rng()*350),0,1,0,.55+rng()*.4,.70+rng()*.25,.90,rng()*.8);}this.stars=this.buffer(new Float32Array(stars));
  this.asteroids=[];for(let i=0;i<45;i++){const p=[(rng()-.5)*190,(rng()-.5)*65,-15-rng()*195];if(Math.abs(p[0])<20&&p[2]>-65)p[0]+=(p[0]<0?-1:1)*24;this.asteroids.push({p,s:1+rng()*4,a:rng()*6});}
  this.vp=transform();this.eye=[0,0,0];this.scale=this.software?.70:Math.min(devicePixelRatio,1.5);this.frameCount=0;this.frameTime=0;
  // Static orbital architecture and debris are transformed once, not submitted object by object.
  this.stationMeshes=[0,1,2].map(k=>this.bake(()=>this.station(k,0)));
  this.rockMesh=this.bake(()=>{for(const a of this.asteroids)this.draw(a.p[2]<-75?this.rockFar:this.rock,transform(a.p,[a.s,a.s*.8,a.s*1.1],a.a,a.a*.3),3,[.28,.24,.19]);});
 }
 buffer(data){
  const g=this.gl,b=g.createBuffer(),extension=g.getExtension('OES_element_index_uint');
  if(!extension){g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,data,g.STATIC_DRAW);return{buffer:b,count:data.length/10,data};}
  const lookup=new Map(),vertices=[],indices=[];
  for(let i=0;i<data.length;i+=10){const key=Array.from(data.subarray(i,i+10)).join(',' );let at=lookup.get(key);if(at===undefined){at=vertices.length/10;lookup.set(key,at);for(let j=0;j<10;j++)vertices.push(data[i+j]);}indices.push(at);}
  g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array(vertices),g.STATIC_DRAW);
  const index=g.createBuffer();g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,index);g.bufferData(g.ELEMENT_ARRAY_BUFFER,new Uint32Array(indices),g.STATIC_DRAW);
  return{buffer:b,index,count:indices.length,vertexCount:vertices.length/10,data};
 }
 bake(build){
  this.collect=[];build();const mesh=this.buffer(new Float32Array(this.collect));mesh.doubleSided=true;this.collect=null;return mesh;
 }
 adapt(seconds){if(!this.software)return;this.frameCount++;this.frameTime+=seconds;if(this.frameCount<24)return;const mean=this.frameTime/this.frameCount;if(mean>.055)this.scale=Math.max(.50,this.scale-.05);else if(mean<.030)this.scale=Math.min(.85,this.scale+.025);this.frameCount=0;this.frameTime=0;}
 async geometry(id){if(this.meshes[id])return this.meshes[id];const r=await fetch('./assets/meshes/'+id+'.mesh.gz');if(!r.ok)throw new Error('Missing spacecraft geometry: '+id);const bytes=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();const mesh=this.buffer(new Float32Array(bytes));mesh.doubleSided=true;mesh.metal=true;this.meshes[id]=mesh;return mesh;}
 async load(id){
  if(this.meshes[id])return;
  if(!id.endsWith('-rover')){await this.geometry(id);return;}
  const name=id.replace('-rover',''),parts=[];
  const body=await this.geometry(name+'-body');this.meshes[id]=body;
  if(name==='strider')for(let i=0;i<6;i++)parts.push({mesh:await this.geometry(name+'-leg-'+i),p:[(i<3?-1:1)*.67,.76,-[-.85,0,.85][i%3]],kind:'leg',phase:(i%3+(i<3?0:1))%2*Math.PI});
  if(name==='burrower'){
   for(let i=0;i<10;i++)parts.push({mesh:await this.geometry(name+'-wheel-'+i),p:[(i<5?-1:1)*1.14,.34,1-(i%5)*.5],kind:'wheel'});
   parts.push({mesh:await this.geometry(name+'-drill'),p:[0,.66,-1.7],kind:'drill'});
  }
  this.rigs[id]={body,parts,name};
 }
 rover(s,time){
  const rig=this.rigs[s.rover];if(!rig)return;
  const base=transform(s.p,[.75,.75,.75],s.yaw,s.pitch,rig.name==='skimmer'?s.bank:0);this.draw(rig.body,base);
  for(const part of rig.parts){const moving=Math.min(1,Math.abs(s.speed)),angle=part.kind==='leg'?Math.sin((s.roverPhase||0)+part.phase)*.28*moving:part.kind==='wheel'?-(s.roverPhase||0)*3:0,roll=part.kind==='drill'&&s.roverSample>0?time*18:0;
   this.draw(part.mesh,multiply(base,transform(part.p,[1,1,1],0,angle,roll)));
  }
  if(rig.name==='skimmer')for(const side of [-1,1])for(const z of [-.8,.8])this.draw(this.cyan,multiply(base,transform([side*1.05,.08,z],[.34,.34,.34],0,Math.PI/2)));
 }
 draw(mesh,m,mode=0,tint=[1,1,1],kind=0,points=false){
  const g=this.gl;if(!mesh)return;
  if(this.collect){const d=mesh.data;for(let i=0;i<d.length;i+=10){const p=[d[i],d[i+1],d[i+2]],n=[d[i+3],d[i+4],d[i+5]],np=[0,0,0],nn=[0,0,0];for(let r=0;r<3;r++){np[r]=m[12+r];for(let k=0;k<3;k++){np[r]+=m[k*4+r]*p[k];const q=m[k*4]**2+m[k*4+1]**2+m[k*4+2]**2;nn[r]+=m[k*4+r]*n[k]/q;}}this.collect.push(...np,...unit(nn),d[i+6]*tint[0],d[i+7]*tint[1],d[i+8]*tint[2],d[i+9]);}return;}
  if(mesh.doubleSided||mesh===this.cube)g.disable(g.CULL_FACE);else g.enable(g.CULL_FACE);
  const material=this.programs[mode===1?'planet':mode===2?'atmosphere':mode===4?'stars':mesh.metal?'metal':'solid'],u=material.uniform;
  g.useProgram(material.program);g.uniformMatrix4fv(u.VP,false,this.vp);g.uniform3fv(u.Eye,this.eye);
  g.bindBuffer(g.ARRAY_BUFFER,mesh.buffer);const sizes=[3,3,3,1],off=[0,12,24,36];for(let i=0;i<4;i++){g.enableVertexAttribArray(i);g.vertexAttribPointer(i,sizes[i],g.FLOAT,false,40,off[i]);}
  g.uniformMatrix4fv(u.Model,false,m);const n=new Float32Array(9);for(let c=0;c<3;c++){const q=m[c*4]**2+m[c*4+1]**2+m[c*4+2]**2;for(let r=0;r<3;r++)n[c*3+r]=m[c*4+r]/q;}g.uniformMatrix3fv(u.Normal,false,n);
  if(mode===1){g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,this.planetTextures[kind]);}
  g.uniform3fv(u.Tint,tint);if(points)g.drawArrays(g.POINTS,0,mesh.vertexCount||mesh.count);else if(mesh.index){g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,mesh.index);g.drawElements(g.TRIANGLES,mesh.count,g.UNSIGNED_INT,0);}else g.drawArrays(g.TRIANGLES,0,mesh.count);
 }
 planetTexture(kind){
  const g=this.gl,w=512,h=256,data=new Uint8Array(w*h*4),smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
  const noise=(x,y,z)=>{const a=Math.floor(x),b=Math.floor(y),c=Math.floor(z),f=[x-a,y-b,z-c].map(t=>t*t*(3-2*t));const hash=(x,y,z)=>{let n=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(z,2147483647);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;};let n=0;for(let i=0;i<2;i++)for(let j=0;j<2;j++)for(let k=0;k<2;k++)n+=hash(a+i,b+j,c+k)*(i?f[0]:1-f[0])*(j?f[1]:1-f[1])*(k?f[2]:1-f[2]);return n;};
  const fbm=(x,y,z)=>noise(x,y,z)*.55+noise(x*2.03,y*2.03,z*2.03)*.28+noise(x*4.17,y*4.17,z*4.17)*.17;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
   const u=i/w*Math.PI*2-Math.PI,v=j/(h-1)*Math.PI-Math.PI/2,x=Math.cos(v)*Math.cos(u),y=Math.sin(v),z=Math.cos(v)*Math.sin(u),n=fbm(x*7+kind*17,y*7,z*7),detail=noise(x*35,y*35,z*35);let col,emit=0;
   if(kind===0){const fissure=1-smooth(.009,.032,Math.abs(n-.51));col=[.065+detail*.12+fissure*.9,.035+detail*.065+fissure*.24,.023+detail*.035+fissure*.015];emit=fissure;}
   else if(kind===1){const ice=smooth(.38,.60,n),f=1-smooth(.008,.027,Math.abs(fbm(x*14,y*14,z*14)-.5));col=[.012+ice*.39+f*.025,.07+ice*.6+f*.12,.13+ice*.6+f*.17];}
   else{const cloud=smooth(.54,.69,fbm(x*11,y*11,z*11));col=[.20+n*.48,.12+n*.41,.035+n*.23].map((c,k)=>c*(1-cloud*.75)+[.72,.73,.68][k]*cloud*.75);}
   const at=(j*w+i)*4;for(let k=0;k<3;k++)data[at+k]=Math.min(255,col[k]*255);data[at+3]=emit*255;
  }
  const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,w,h,0,g.RGBA,g.UNSIGNED_BYTE,data);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);return t;
 }
 station(system,time){
  const p=[2,0,-40],g=this.gl;
  this.draw(this.torus,transform(p,[6,6,6],0,.15),0,[.36,.39,.45]);
  this.draw(this.gold,transform(p,[5.8,5.8,5.8],0,.15));
  this.draw(this.cyan,transform([2,0,-39.6],[5.5,5.5,5.5],0,.15));
  if(system===0){
   for(let i=0;i<3;i++){
    const x=-6+i*6;this.draw(this.sphere,transform([x,4,-44],[2,3,2]),0,[.27,.23,.18]);
    this.draw(this.gold,transform([x,4,-44],[2.2,2.2,2.2],0,Math.PI/2));
    for(let k=0;k<3;k++)this.draw(this.cube,transform([x,4,-44+k*2],[.22,.22,4]),0,[.35,.23,.09]);
   }
   for(const s of [-1,1]){this.draw(this.cube,transform([2+s*8,1,-43],[7,.18,3]),0,[.035,.10,.17]);for(let i=0;i<8;i++)this.draw(this.cube,transform([2+s*8-3+i*.8,1.12,-43],[.025,.03,3]),0,[.5,.3,.1]);}
  }else if(system===1){
   for(let i=0;i<4;i++){const a=i*Math.PI/2;this.draw(this.rock,transform([2+Math.cos(a)*8,Math.sin(a)*6,-47],[3.5,2.5,4],a,.1),3,[.06,.15,.20]);this.draw(this.sphere,transform([2+Math.cos(a)*6,Math.sin(a)*4,-43],[1.8,1.2,1.8]),0,[.27,.50,.58]);this.draw(this.cyan,transform([2+Math.cos(a)*6,Math.sin(a)*4,-41],[.7,.7,.7]));}
  }else{
   this.draw(this.sphere,transform([2,5,-45],[3.8,3.8,3.8]),0,[.65,.63,.52]);
   for(let i=0;i<5;i++){const a=i*Math.PI*2/5;const q=[2+Math.cos(a)*9,4+Math.sin(a)*8,-47];this.draw(this.sphere,transform(q,[2.8,2.8,.15],Math.sin(time*.08)*.1,.2),0,[.08,.30,.38]);this.draw(this.gold,transform(q,[2.9,2.9,2.9]));this.draw(this.cube,transform([q[0],q[1]/2,-47],[.15,Math.abs(q[1])+2,.15]),0,[.5,.34,.13]);}
  }
  // Permanent orbital rover deck and navigation lamps.
  this.draw(this.sphere,transform([2,-7,-44],[14,.65,14]),0,[.10,.16,.20]);
  for(let i=0;i<12;i++){const a=i*Math.PI/6;this.draw(this.sphere,transform([2+Math.cos(a)*12,-6.4,-44+Math.sin(a)*12],[.16,.16,.16]),0,[.1,.8,.9]);}
 }
 render(s,time){
  const g=this.gl,c=this.canvas,dpr=this.scale,w=Math.round(c.clientWidth*dpr),h=Math.round(c.clientHeight*dpr);if(c.width!==w||c.height!==h){c.width=w;c.height=h;}g.viewport(0,0,w,h);g.enable(g.DEPTH_TEST);g.enable(g.CULL_FACE);g.cullFace(g.BACK);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  const f=[-Math.sin(s.yaw)*Math.cos(s.pitch),Math.sin(s.pitch),-Math.cos(s.yaw)*Math.cos(s.pitch)];
  const off=s.roving?[6,5,10]:[5,5.7,13];const cs=Math.cos(s.yaw),sn=Math.sin(s.yaw);
  this.eye=add(s.p,[off[0]*cs+off[2]*sn,off[1],-off[0]*sn+off[2]*cs]);
  const aim=add(s.p,mul(f,s.roving?4:13));this.vp=multiply(perspective(.91,w/h),lookAt(this.eye,aim));
  this.draw(this.stars,transform(mul(s.p,.90)),4,[1,1,1],0,true);
  const pp=s.system===0?[-37,20,-127]:s.system===1?[-48,26,-158]:[-55,24,-175],r=[31,46,57][s.system];
  this.draw(this.planet,transform(pp,[r,r,r],time*.008),1,[1,1,1],s.system);
  g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE);g.depthMask(false);this.draw(this.planet,transform(pp,[r*1.025,r*1.025,r*1.025]),2,s.system===0?[1,.3,.06]:s.system===1?[.05,.6,.9]:[.7,.6,.25]);g.depthMask(true);g.disable(g.BLEND);
  this.draw(this.sphere,transform([42,30,-190],[8,8,8]),3,[.38,.42,.47]);
  this.draw(this.sphere,transform([22,13,-110],[3.4,3.4,3.4]),3,[.30,.35,.43]);
  this.draw(this.rockMesh,transform());
  this.draw(this.stationMeshes[s.system],transform());
  for(const [i,p]of [[0,[-14,-1,-10]],[1,[17,3,-29]],[2,[-8,-3,-64]]])if(!s.salvaged.includes(s.system+':'+i)){
   this.draw(this.cube,transform(p,[.7,.7,1.2],time*.2,.2),0,[.49,.33,.11]);this.draw(this.cyan,transform(p,[1,1,1],time*.3),0,[1,1,1]);
  }
  const id=s.roving?s.rover:s.ship;
  // A rover sortie leaves its carrier visibly berthed on the magnetic survey deck.
  if(s.roving)this.draw(this.meshes[s.ship],transform([-4,-5.65,-42],[.85,.85,.85],.25),0,[1,1,1]);
  if(s.roving)this.rover(s,time);else this.draw(this.meshes[id],transform(s.p,[1,1,1],s.yaw,s.pitch,s.bank),0,[1,1,1]);
  if(!s.roving&&Math.abs(s.speed)>1){
   for(const side of [-1,1]){const exhaust=[side*1.2,0,3.0];const pos=add(s.p,[exhaust[0]*cs+exhaust[2]*sn,-.1,-exhaust[0]*sn+exhaust[2]*cs]);this.draw(this.sphere,transform(pos,[.18,.18,.5+Math.abs(s.speed)*.055],s.yaw),0,[.025,.55,1]);}
  }
  return{station:this.screen([2,0,-38]),signal:this.screen([-7,5,-44]),planet:this.screen(add(pp,[0,r*.2,0]))};
 }
 screen(p){return project(p,this.vp,this.canvas.clientWidth,this.canvas.clientHeight);}
}

// Smooth meshes retain surface normals and curvature. Rock displacement is continuous.
function sphere(nx=72,ny=44,rough=false,uv=false){const a=[];const point=(u,v)=>{const p=[Math.sin(v)*Math.cos(u),Math.cos(v),Math.sin(v)*Math.sin(u)];const d=rough?1+.09*Math.sin(p[0]*7+p[1]*4)+.06*Math.cos(p[2]*11-p[1]*3)+.04*Math.sin(p[0]*19+p[2]*9):1;return{p:mul(p,d),n:p,col:uv?[u/Math.PI/2+.5,1-v/Math.PI,0]:[.6,.64,.68]};};for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const u=i/nx*Math.PI*2,v=j/ny*Math.PI;const p=[point(u,v),point(u+Math.PI*2/nx,v),point(u+Math.PI*2/nx,v+Math.PI/ny),point(u,v+Math.PI/ny)];for(const k of [0,1,2,0,2,3])a.push(...p[k].p,...p[k].n,...p[k].col,0);}return new Float32Array(a);}
function torus(n=64,m=10,tube=.075,col=[.24,.32,.4],emit=0){const a=[];const point=(u,v)=>({p:[(1+tube*Math.cos(v))*Math.cos(u),(1+tube*Math.cos(v))*Math.sin(u),tube*Math.sin(v)],n:[Math.cos(v)*Math.cos(u),Math.cos(v)*Math.sin(u),Math.sin(v)]});for(let i=0;i<n;i++)for(let j=0;j<m;j++){const u=i/n*Math.PI*2,v=j/m*Math.PI*2,p=[point(u,v),point(u+Math.PI*2/n,v),point(u+Math.PI*2/n,v+Math.PI*2/m),point(u,v+Math.PI*2/m)];for(const k of [0,1,2,0,2,3])a.push(...p[k].p,...p[k].n,...col,emit);}return new Float32Array(a);}
function box(){const a=[];for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){const n=[0,0,0];n[axis]=sign;const p=[];for(const [u,v]of [[-1,-1],[1,-1],[1,1],[-1,1]]){const q=[0,0,0];q[axis]=sign*.5;q[(axis+1)%3]=u*.5;q[(axis+2)%3]=v*.5;p.push(q);}for(const k of [0,1,2,0,2,3])a.push(...p[k],...n,.62,.66,.7,0);}return new Float32Array(a);}
