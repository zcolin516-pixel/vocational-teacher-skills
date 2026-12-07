/* Runnable non-fire example: sensor input, controller indication, then pusher movement.
   Teaching illustration only. Rebuild this scene and its state model for each new subject. */
const T=THREE,P=PROJECT;
const material=(color,metalness=0)=>new T.MeshStandardMaterial({color,roughness:.48,metalness});
const steel=material('#a4b0b8',.65),dark=material('#304650'),white=material('#e8ece8'),floor=material('#bfcbd0');
function box(parent,w,h,d,ma,x=0,y=0,z=0){const m=new T.Mesh(new T.BoxGeometry(w,h,d),ma);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
function cylinder(parent,r,h,ma,x=0,y=0,z=0){const m=new T.Mesh(new T.CylinderGeometry(r,r,h,40),ma);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
function renderer(canvas,w,h){let r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});r.setSize(w,h,false);r.setPixelRatio(1);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.ACESFilmicToneMapping;return r;}
function scene(){let s=new T.Scene();s.background=new T.Color('#d4dade');s.add(new T.HemisphereLight(0xf1f6ff,0x778a92,2.4));let l=new T.DirectionalLight(0xfff1db,3);l.position.set(-5,10,8);l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-10,right:10,top:10,bottom:-10});s.add(l);return s;}
const s=scene(),r=renderer(document.querySelector('#world'),P.spec.width,P.spec.height),cam=new T.PerspectiveCamera(37,16/9,.1,100);cam.position.set(11,8,12);cam.lookAt(0,1,0);
box(s,40,.2,40,floor,0,-.2,0);box(s,9,.4,2.8,dark,0,1.15,0);
const rollers=[];for(let i=0;i<22;i++){let q=cylinder(s,.13,2.6,steel,-4.1+i*.39,1.42,0);q.rotation.x=Math.PI/2;rollers.push(q);}
for(let x of [-3.5,3.5])for(let z of [-1.05,1.05])box(s,.14,1.1,.14,steel,x,.55,z);
box(s,2.4,.15,3.5,steel,0,1.1,2.75);
function sensor(parent){let g=new T.Group();parent.add(g);box(g,.26,.62,.32,dark,0,.3,0);let lens=cylinder(g,.072,.03,material('#9b2032'),0,.32,.18);lens.rotation.x=Math.PI/2;const led=new T.MeshStandardMaterial({color:'#5b2124',emissive:'#ef182b',emissiveIntensity:0});box(g,.045,.06,.026,led,.065,.52,.18);return{g,update(t){led.emissiveIntensity=t>=2?1.4:0;}};}
function controller(parent){let g=new T.Group();parent.add(g);box(g,.95,.95,.30,white,0,.5,0);box(g,.72,.28,.04,dark,0,.71,.18);const led=new T.MeshStandardMaterial({color:'#415e4a',emissive:'#49ba78',emissiveIntensity:0});for(let i=0;i<4;i++)box(g,.075,.075,.04,led,-.25+i*.17,.42,.18);for(let i=0;i<5;i++)box(g,.055,.12,.03,steel,-.27+i*.135,.18,.18);return{g,update(t){led.emissiveIntensity=t>=4.4?1.5:0;}};}
function actuator(parent){let g=new T.Group();parent.add(g);let c=cylinder(g,.19,1.3,steel,0,.30,0);c.rotation.x=Math.PI/2;let rod=box(g,.12,.12,1.15,steel,0,.30,.65);let head=box(g,.9,.65,.12,dark,0,.32,1.15);return{g,rod,head,update(t){let p=stroke(t);rod.position.z=.65+p*.62;head.position.z=1.15+p*1.25;}};}
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
function stroke(t){return ease((t-7)/1.6)*(1-ease((t-9.3)/1));}
const a=sensor(s);a.g.position.set(-1.4,1.48,-1.15);
const b=controller(s);b.g.position.set(-3,.3,-2.6);
const c=actuator(s);c.g.position.set(0,1.5,-2.65);
const piece=box(s,.9,.85,.85,material('#b8895c',.18),-3.6,1.95,0);
const beam=new T.Mesh(new T.CylinderGeometry(.008,.008,2.25,8),new T.MeshBasicMaterial({color:'#c73137',transparent:true,opacity:.3}));beam.rotation.x=Math.PI/2;beam.position.set(-1.4,1.81,0);s.add(beam);
const dr=renderer(document.querySelector('#detail'),840,690),dc=new T.PerspectiveCamera(36,840/690,.01,30),detail={};
for(let [id,fn] of Object.entries({sensor,controller,actuator})){let ds=scene();let model=fn(ds);box(ds,6,.10,6,floor,0,-.15,0);detail[id]={s:ds,model};}
const positions={sensor:[-1.4,1.8,-1.15],controller:[-3,.8,-2.6],actuator:[0,1.8,-1.7]};
const app=new TeachingAnimation({spec:P.spec,stages:P.stages,autoplay:true,
 update(t){a.update(t);b.update(t);c.update(t);piece.position.x=-3.6+3.6*ease(t/3.2);piece.position.z=1.7*ease((t-7)/1.6);for(let i=0;i<rollers.length;i++)rollers[i].rotation.y=Math.min(t,3.2)*1.7;beam.material.opacity=t>=2?.12:.32;},
 anchor(stage){let v=new T.Vector3(...positions[stage.id]).project(cam);return{x:(v.x*.5+.5)*P.spec.width,y:(-.5*v.y+.5)*P.spec.height};},
 render(t,stage){r.render(s,cam);if(stage){let d=detail[stage.id];d.model.update(t);if(stage.id==='sensor'){dc.position.set(1.1,.9,1.65);dc.lookAt(0,.30,0);}else if(stage.id==='controller'){dc.position.set(1.35,1.2,2.4);dc.lookAt(0,.5,0);}else{dc.position.set(2,1.9,4.0);dc.lookAt(0,.3,.7);}dr.render(d.s,dc);}}
});
app.ready(Promise.resolve());
