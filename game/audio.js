// Original Web Audio instruments: reactor hum, range pings, oxygen alerts and relay chords.
export class Sound{
 constructor(){this.ctx=null;this.muted=false;}
 start(){if(this.ctx){this.ctx.resume();return;}this.ctx=new AudioContext();this.bus=this.ctx.createGain();this.bus.gain.value=.15;this.bus.connect(this.ctx.destination);
  this.hum=this.ctx.createOscillator();this.hum.type='triangle';this.hum.frequency.value=42;this.engine=this.ctx.createGain();this.engine.gain.value=.03;this.hum.connect(this.engine).connect(this.bus);this.hum.start();
  this.pad=this.ctx.createOscillator();this.pad.type='sine';this.pad.frequency.value=82.41;this.padGain=this.ctx.createGain();this.padGain.gain.value=.025;this.pad.connect(this.padGain).connect(this.bus);this.pad.start();
 }
 toggle(){this.muted=!this.muted;if(this.bus)this.bus.gain.setTargetAtTime(this.muted?0:.15,this.ctx.currentTime,.1);return this.muted;}
 thrust(speed){if(this.ctx){this.hum.frequency.setTargetAtTime(38+Math.abs(speed)*1.2,this.ctx.currentTime,.12);this.engine.gain.setTargetAtTime(.03+Math.min(.12,Math.abs(speed)*.003),this.ctx.currentTime,.1);}}
 tone(f=440,d=.3,kind='sine',gain=.2){if(!this.ctx)return;const o=this.ctx.createOscillator(),g=this.ctx.createGain(),t=this.ctx.currentTime;o.type=kind;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.72,t+d);g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(gain,t+.015);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(this.bus);o.start();o.stop(t+d+.02);}
 chord(){[220,277.18,329.63,440].forEach((f,i)=>setTimeout(()=>this.tone(f,1.5,'sine',.22),i*110));}
}
