/* Local photo puppet: no network, no model weights. Coordinates normalized to source image. */
(function(g){
'use strict';
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const defaults={x:.50,y:.426,w:.136,eyeX1:.423,eyeX2:.558,eyeY:.311};
class PhotoAvatar {
 constructor(canvas){this.canvas=canvas;this.ctx=canvas.getContext('2d');this.img=new Image();this.cal={...defaults};this.level=0;this.target=0;this.speaking=false;this.phase=0;this.enabled=true;this.source='';this.nextBlink=performance.now()+3000;this.load('/portrait.webp');this.tick=this.tick.bind(this);this.raf=requestAnimationFrame(this.tick)}
 load(src){if(src===this.source)return;this.source=src;const img=new Image();img.onload=()=>{if(this.source===src)this.img=img};img.src=src}
 set(d){this.speaking=!!d.speaking;this.target=clamp(Number(d.level)||0,0,1);this.approx=!!d.approx;this.cal={...defaults,...d.cal};this.enabled=d.enabled!==false;}
 tick(t){this.raf=requestAnimationFrame(this.tick);if(!this.enabled||this.canvas.hidden||this.canvas.getClientRects().length===0)return;const {canvas:c,ctx:q,img:i,cal:k}=this;if(!i.naturalWidth)return;const sw=i.naturalWidth,sh=i.naturalHeight,W=c.width,H=c.height;
 let target=this.speaking?(this.approx ? .15+.35*Math.pow(Math.abs(Math.sin(t/93)*Math.cos(t/173)),1.3) : this.target):0;this.level+=(target-this.level)*.32;const a=this.level;
 // Cover vertical frame; gentle global breathing/pose motion, not actual head tracking.
 const scale=Math.max(W/sw,H/sh)*1.025, dw=sw*scale,dh=sh*scale,dx=(W-dw)/2+Math.sin(t/2100)*W*.003,dy=(H-dh)/2+Math.sin(t/2700)*H*.002;
 q.clearRect(0,0,W,H);q.drawImage(i,dx,dy,dw,dh);
 // Move the lower lip and surrounding skin with a tapered strip deformation.
 // An interior slit is synthesized; this is a stylized puppet, not neural lip sync.
 if(a>.025){const cx=k.x*sw,cy=k.y*sh,rx=k.w*sw/2,ry=sh*.042,amp=sh*.014*a;
 for(let n=0;n<40;n++){const sx=cx-rx*1.55+n*(rx*3.1/40),strip=rx*3.1/40+.75;const u=(sx+strip/2-cx)/rx;const f=Math.pow(Math.max(0,1-Math.abs(u)/1.55),.8);const shift=amp*f;const x=dx+sx*scale;const y=dy+cy*scale;
 q.drawImage(i,sx,cy,strip,ry,x,y+shift*scale,strip*scale,(ry-shift)*scale);
 }
 q.save();q.beginPath();q.ellipse(dx+cx*scale,dy+cy*scale+amp*scale*.45,rx*scale*.85,Math.max(.6,amp*scale*.53),-.025,0,Math.PI*2);q.fillStyle='#39201c';q.fill();q.restore();}
 // Only default portrait has calibrated eye positions. Blink is a small lid compression.
 if(t>this.nextBlink+160)this.nextBlink=t+3000+Math.random()*2400;
 const blink=t>=this.nextBlink?Math.sin(Math.PI*clamp((t-this.nextBlink)/160,0,1)):0;
 if(blink>.1&&k.blink!==false){for(const ex of [k.eyeX1,k.eyeX2]){const x=ex*sw,y=k.eyeY*sh,ww=sw*.085,hh=sh*.012;const xx=dx+(x-ww/2)*scale,yy=dy+(y-hh/2)*scale; q.drawImage(i,x-ww/2,y-hh*.9,ww,hh*.45,xx,yy,ww*scale,hh*scale*blink);}}
 }
 destroy(){cancelAnimationFrame(this.raf)}
}
g.PhotoAvatar=PhotoAvatar;g.avatarDefaults=defaults;
})(window);
