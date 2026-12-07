/* Subject-independent, deterministic presentation runtime. */
class TeachingAnimation {
  constructor(options) {
    this.o=options;this.spec=options.spec;this.stages=options.stages||[];this.playing=false;this.raf=null;this.time=0;
    this.stage=document.getElementById('stage');this.lens=document.getElementById('lens');this.name=document.getElementById('device-name');
    Object.assign(this.stage.style,{width:this.spec.width+'px',height:this.spec.height+'px'});
    document.getElementById('links').setAttribute('viewBox',`0 0 ${this.spec.width} ${this.spec.height}`);
    this.line=document.getElementById('connector');this.origin=document.getElementById('origin');
    this.capture=new URLSearchParams(location.search).has('capture');
    document.body.classList.toggle('capture',this.capture);
    window.animationSpec={...this.spec};window.animationReady=false;
    window.renderAt=t=>this.renderAt(t);
    window.addEventListener('resize',()=>this.resize());this.resize();
    document.getElementById('replay')?.addEventListener('click',()=>this.play(0));
    document.getElementById('pause')?.addEventListener('click',()=>this.playing?this.pause():this.play(this.time));
    document.getElementById('fullscreen')?.addEventListener('click',()=>document.documentElement.requestFullscreen?.());
  }
  resize(){const s=Math.min(innerWidth/this.spec.width,innerHeight/this.spec.height);this.stage.style.transform=`scale(${s})`;}
  smooth(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);}
  async ready(promise){await promise;await document.fonts.ready;this.renderAt(0);window.animationReady=true;if(!this.capture&&this.o.autoplay)this.play(0);}
  renderAt(value){
    const t=Math.max(0,Math.min(this.spec.duration,Number(value)||0));this.time=t;
    this.o.update(t);
    const scene=this.stages.find(s=>s.start<=t&&t<s.end)||null;
    let p=0;
    if(scene){
      const enter=scene.enter??.5,leave=scene.leave??.4;
      const a=Math.min(1,(t-scene.start)/enter),b=(scene.end-t)/leave;
      p=Math.min(1-Math.pow(1-Math.max(0,a),3),this.smooth(b));
      const anchor=this.o.anchor(scene),x=anchor.x,y=anchor.y;
      const left=x>this.spec.width*.58?60:this.spec.width-750,top=100,w=690,h=560;
      Object.assign(this.lens.style,{left:left+'px',top:top+'px',width:w+'px',height:h+'px',opacity:String(this.smooth(p*2)),transform:`translate(${(x-left-w/2)*(1-p)}px,${(y-top-h/2)*(1-p)}px) scale(${.05+.95*p})`});
      this.name.textContent=scene.name;
      Object.assign(this.name.style,{left:left+'px',top:top+h+18+'px',width:w+'px',opacity:String(this.smooth((p-.15)/.75))});
      const endX=x>this.spec.width*.58?left+w-5:left+5;
      this.line.setAttribute('d',`M${x} ${y} Q${(x+endX)/2} ${Math.min(y,top+160)-55} ${endX} ${top+160}`);
      this.origin.setAttribute('cx',x);this.origin.setAttribute('cy',y);
    }
    this.stage.classList.toggle('has-detail',!!scene&&p>.001);
    document.getElementById('links').style.opacity=String(this.smooth((p-.2)/.8));
    this.o.render(t,scene);
    window.currentAnimationState={time:t,stage:scene?.id||null,popup:p,name:scene?.name||null};
    return window.currentAnimationState;
  }
  play(from=0){this.pause();this.playing=true;const start=performance.now()-from*1000;const tick=now=>{this.renderAt((now-start)/1000);if(this.time<this.spec.duration&&this.playing)this.raf=requestAnimationFrame(tick);else this.playing=false;};this.raf=requestAnimationFrame(tick);}
  pause(){this.playing=false;if(this.raf!==null)cancelAnimationFrame(this.raf);}
}
window.TeachingAnimation=TeachingAnimation;
