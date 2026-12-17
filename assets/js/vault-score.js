// A detuned pedal under the puzzle gives way to a harp and bell ostinato.
function vaultScore(button) {
  let ac, master, drone, phrase, timer, solved=false, bar=0, next=0;
  let muted=window.frameElement?.dataset?.muted==='true';
  function gain(out,volume){
    const g=ac.createGain();g.gain.value=volume;g.connect(out);return g;
  }
  function note(bus,midi,t,d,v,type='sine'){
    const env=gain(bus,0), osc=ac.createOscillator();
    osc.type=type;osc.frequency.value=440*2**((midi-69)/12);
    env.gain.setValueAtTime(0,t);
    env.gain.linearRampToValueAtTime(v,t+.025);
    env.gain.exponentialRampToValueAtTime(.0001,t+d);
    osc.connect(env);osc.start(t);osc.stop(t+d+.04);
    osc.onended=()=>env.disconnect();
  }
  function schedule(){
    if(!solved||ac.state!=='running')return;
    if(next<ac.currentTime)next=ac.currentTime+.04;
    const chords=[[50,57,62,66],[45,52,61,64],[47,54,59,62],[43,50,59,62],
                  [50,57,62,66],[42,49,57,61],[43,50,59,62],[45,52,57,64]];
    const melody=[[78,81,76],[73,76,69],[71,74,78],[79,78,74],
                  [81,85,81],[76,73,69],[71,74,79],[76,73,69]];
    while(next<ac.currentTime+.4){
      const chord=chords[bar];
      note(phrase,chord[0]-12,next,3,.18);
      [0,1,2,3,1,2,3,2].forEach((j,i)=>note(phrase,chord[j],next+i*.32,1.8,.085,'triangle'));
      melody[bar].forEach((n,i)=>{
        const t=next+[0,.96,1.6][i];
        note(phrase,n,t,2.4,.092);note(phrase,n+12,t,.85,.019);
        note(phrase,n,t+.48,1.7,.023);
      });
      next+=2.56;bar=(bar+1)%8;
    }
  }
  function sync(value){
    solved=value;
    if(!ac)return;
    const t=ac.currentTime;
    drone.gain.setTargetAtTime(solved?0:1,t,.38);
    if(phrase){
      const old=phrase;old.gain.setTargetAtTime(0,t,.08);
      setTimeout(()=>old.disconnect(),800);
    }
    clearInterval(timer);phrase=null;
    if(solved){
      phrase=gain(master,1);bar=0;next=t+.045;
      schedule();timer=setInterval(schedule,180);
    }
  }
  function start(){
    if(muted||!window.AudioContext)return;
    if(!ac){
      ac=new AudioContext();master=gain(ac.destination,.56);drone=gain(master,0);
      [73.42,74.04,110,146.83,155.56].forEach((f,i)=>{
        const o=ac.createOscillator();o.frequency.value=f;
        const level=gain(drone,[.093,.059,.034,.025,.013][i]);
        const lfo=ac.createOscillator();lfo.frequency.value=.064+i*.021;
        lfo.connect(gain(level.gain,level.gain.value*.75));lfo.start();
        o.connect(level);o.start();
      });
      sync(solved);
    }
    if(ac.state==='suspended')ac.resume().catch(()=>{});
  }
  function label(){
    button.textContent=muted?'♪ ×':'♪';
    button.title=muted?'Zapnout zvuk':'Vypnout zvuk';
  }
  button.onclick=()=>{
    muted=!muted;label();start();
    if(master)master.gain.setTargetAtTime(muted?0:.56,ac.currentTime,.025);
  };
  label();
  if(window.navigator?.userActivation?.hasBeenActive)start();
  for(const name of ['pointerdown','keydown'])document.addEventListener(name,start,{capture:true});
  return {sync,chime(){if(ac)[74,81,86].forEach((n,i)=>note(master,n,ac.currentTime+i*.11,1.5,.15));}};
}
