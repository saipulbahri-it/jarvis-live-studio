/* Video engine controls. One audio source (control tab); overlay always muted. */
'use strict';
class VideoAvatar {
 constructor(el,onChange){this.el=el;this.onChange=onChange;this.url='';this.current=null;this.serial=0;this.clip='';this.source='';this.phase='idle';this.el.addEventListener('timeupdate',()=>this.onChange());}
 get state(){return this.current?{src:this.url,time:this.el.currentTime||0,playing:!this.el.paused,serial:this.serial,source:this.source}:null}
 import(file){if(!file||!(['video/mp4','video/webm'].includes(file.type)||(!file.type&&/\.(mp4|webm)$/i.test(file.name)))||file.size>150*1024*1024)throw Error('MP4/WebM maksimum 150 MB');if(this.clip)URL.revokeObjectURL(this.clip);this.clip=URL.createObjectURL(file);return file.name;}
 play(src,source){this.stop();const el=this.el;this.url=src;this.source=source;this.serial++;el.src=src;el.hidden=false;el.muted=false;this.phase='playing';return new Promise((resolve,reject)=>{let timer;const cleanup=()=>{clearTimeout(timer);el.onended=null;el.onerror=null;};const done=(ok,err)=>{if(!this.current)return;cleanup();this.current=null;el.pause();el.hidden=true;el.removeAttribute('src');el.load();this.url='';this.phase='idle';this.onChange();err?reject(err):resolve(ok)};this.current={done};el.onended=()=>done(true);el.onerror=()=>done(false,Error('Video tidak dapat diputar'));timer=setTimeout(()=>done(false,Error('Playback timeout')),180000);this.onChange();el.play().catch(err=>done(false,err));});}
 stop(){if(this.current)this.current.done(false);}
}
