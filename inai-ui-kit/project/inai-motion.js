/* ===== INAI Motion Studio — animation engine (WAAPI) ===== */
(() => {
  const EASE = {
    expo: 'cubic-bezier(.16,1,.3,1)',
    pow:  'cubic-bezier(.22,1,.36,1)',
    io:   'cubic-bezier(.65,0,.35,1)',
    spring:'cubic-bezier(.34,1.56,.64,1)',
    soft: 'cubic-bezier(.4,0,.2,1)',
  };
  const $  = (s, r=document) => r.querySelector(s);
  const $$ = (s, r=document) => [...r.querySelectorAll(s)];
  const clamp = (v,a=0,b=1) => Math.max(a, Math.min(b, v));
  const lerp = (a,b,t) => a + (b-a)*t;

  const screens = $('#screens');
  const wipe = $('#wipe'), wipeMark = $('#wipeMark');

  // ---- animation factory: returns {anim,end}; paused, fill both ----
  function A(el, frames, opts={}) {
    const o = { duration: 600, easing: EASE.expo, fill: 'both', ...opts };
    const anim = el.animate(frames, o);
    anim.pause();
    return { anim, end: (o.delay||0) + o.duration };
  }

  // =================================================================
  //  SCENES
  // =================================================================
  const scenes = [
    {
      id:'splash', n:'01', t:'Splash', d:'Logo intro · shimmer',
      build(h){
        const out=[];
        $$('.brand span', h).forEach((s,i)=>{
          out.push(A(s,[{transform:'translateY(110%)',opacity:0,filter:'blur(8px)'},{transform:'translateY(0)',opacity:1,filter:'blur(0)'}],{duration:760,delay:120+i*95,easing:EASE.expo}));
        });
        out.push(A($('#brandShine',h),[{transform:'translateX(-130%)'},{transform:'translateX(130%)'}],{duration:900,delay:620,easing:EASE.io}));
        out.push(A($('#tagline',h),[{opacity:0,transform:'translateY(12px)',letterSpacing:'2px'},{opacity:1,transform:'translateY(0)',letterSpacing:'6px'}],{duration:900,delay:760,easing:EASE.expo}));
        return out;
      }
    },
    {
      id:'home', n:'02', t:'Home', d:'Screen entrance · scan hero',
      build(h){
        const out=[];
        const rows=['.h-top','.h-greet','.mini','.scan-hero','.recent'].map(s=>$(s,h));
        rows.forEach((el,i)=> out.push(A(el,[{opacity:0,transform:'translateY(18px)'},{opacity:1,transform:'translateY(0)'}],{duration:680,delay:120+i*110,easing:EASE.expo})));
        out.push(A($('#homeScan',h),[{transform:'scale(.6)'},{transform:'scale(1)'}],{duration:760,delay:430,easing:EASE.spring}));
        $$('.mini .m',h).forEach((m,i)=> out.push(A(m,[{opacity:0,transform:'translateY(10px) scale(.96)'},{opacity:1,transform:'translateY(0) scale(1)'}],{duration:600,delay:300+i*90,easing:EASE.spring})));
        return out;
      }
    },
    {
      id:'scan', n:'03', t:'Camera & Shutter', d:'Viewfinder · laser · capture',
      build(h){
        const out=[], card=$('.vf-card',h), laser=$('#laser',h);
        out.push(A(card,[{opacity:0,transform:'rotate(-3deg) scale(.9)'},{opacity:1,transform:'rotate(-3deg) scale(1)'}],{duration:600,delay:80,easing:EASE.expo}));
        out.push(A($('.vf-hint',h),[{opacity:0},{opacity:.85}],{duration:500,delay:200}));
        // laser sweeps down then up, twice
        out.push(A(laser,[{transform:'translateY(0)'},{transform:'translateY(140px)'},{transform:'translateY(0)'},{transform:'translateY(140px)'}],{duration:2200,delay:500,easing:EASE.io}));
        out.push(A(laser,[{opacity:0},{opacity:1}],{duration:300,delay:500}));
        // capture: shutter closes then opens in ONE timeline (single anim avoids fill-both conflicts)
        const T=2900;
        out.push(A($('#capBtn',h),[{transform:'scale(1)'},{transform:'scale(.82)'},{transform:'scale(1)'}],{duration:280,delay:T-120,easing:EASE.spring}));
        out.push(A(laser,[{opacity:1},{opacity:0}],{duration:160,delay:T-120}));
        out.push(A($('#flash',h),[{opacity:0},{opacity:.95},{opacity:0}],{duration:300,delay:T-40,easing:EASE.io}));
        out.push(A($('#shTop',h),[{transform:'translateY(-101%)',offset:0},{transform:'translateY(0)',offset:.28},{transform:'translateY(0)',offset:.55},{transform:'translateY(-101%)',offset:1}],{duration:980,delay:T,easing:EASE.expo}));
        out.push(A($('#shBot',h),[{transform:'translateY(101%)',offset:0},{transform:'translateY(0)',offset:.28},{transform:'translateY(0)',offset:.55},{transform:'translateY(101%)',offset:1}],{duration:980,delay:T,easing:EASE.expo}));
        out.push(A($('#seam',h),[{opacity:0},{opacity:1},{opacity:1},{opacity:0}],{duration:560,delay:T+200}));
        out.push(A(card,[{transform:'rotate(-3deg) scale(1.06)'},{transform:'rotate(-3deg) scale(1)'}],{duration:520,delay:T+560,easing:EASE.expo}));
        return out;
      }
    },
    {
      id:'ocr', n:'04', t:'OCR Recognition', d:'Scan line · field reveal',
      build(h){
        const out=[], line=$('#ocrline',h);
        out.push(A(line,[{transform:'translateY(0)',opacity:0},{transform:'translateY(0)',opacity:1}],{duration:200}));
        out.push(A(line,[{transform:'translateY(0)'},{transform:'translateY(150px)'}],{duration:1000,delay:120,easing:EASE.io}));
        out.push(A(line,[{opacity:1},{opacity:0}],{duration:300,delay:1120}));
        const fields=$$('.ofield',h);
        fields.forEach((f,i)=>{
          const start=820+i*340;
          out.push(A(f,[{opacity:0,transform:'translateY(10px)'},{opacity:1,transform:'translateY(0)'}],{duration:420,delay:start,easing:EASE.expo}));
          const txt=$('.txt',f), hl=$('.scan-hl',f);
          out.push(A(txt,[{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0 0 0)'}],{duration:480,delay:start+90,easing:EASE.soft}));
          out.push(A(hl,[{left:'0%',opacity:0},{left:'0%',opacity:1,offset:.12},{left:'100%',opacity:1,offset:.92},{left:'100%',opacity:0}],{duration:520,delay:start+70,easing:EASE.soft}));
        });
        return out;
      },
      onFrame(frac,h){
        const labels=['Reading text','Detecting fields','Parsing contact','5 fields found'];
        $('#ocrHudTxt',h).textContent = labels[Math.min(labels.length-1, Math.floor(frac*labels.length))];
      }
    },
    {
      id:'ai', n:'05', t:'AI Thinking', d:'Search · enrich · structure',
      build(h){
        const out=[];
        out.push(A($('#aiOrb',h),[{opacity:0,transform:'scale(.7)'},{opacity:1,transform:'scale(1)'}],{duration:700,easing:EASE.spring}));
        out.push(A($('.ai-cap',h),[{opacity:0},{opacity:.8}],{duration:500,delay:300}));
        // progress fill
        out.push(A($('#aiProg',h),[{width:'4%'},{width:'34%',offset:.3},{width:'66%',offset:.62},{width:'100%'}],{duration:3400,delay:200,easing:EASE.soft}));
        // status stack crossfade
        const stat=$('#aiStatus',h);
        const phases=['Reading text…','Identifying company…','Enriching profile…','Matching your network…','Contact ready'];
        stat.innerHTML = phases.map(p=>`<span style="position:absolute;left:0;right:0;opacity:0">${p}</span>`).join('');
        const spans=$$('span',stat);
        const seg=3300/phases.length;
        spans.forEach((sp,i)=>{
          const last=i===phases.length-1;
          const kf = last
            ? [{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)',offset:.4},{opacity:1,transform:'translateY(0)'}]
            : [{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)',offset:.2},{opacity:1,transform:'translateY(0)',offset:.78},{opacity:0,transform:'translateY(-8px)'}];
          out.push(A(sp,kf,{duration:seg*1.35,delay:200+i*seg,easing:EASE.expo}));
        });
        return out;
      }
    },
    {
      id:'result', n:'06', t:'Result Reveal', d:'Contact card materialises',
      build(h){
        const out=[];
        out.push(A($('#resCheck',h),[{opacity:0,transform:'scale(.3) rotate(-30deg)'},{opacity:1,transform:'scale(1) rotate(0)'}],{duration:640,delay:60,easing:EASE.spring}));
        out.push(A($('.res-tag',h),[{opacity:0},{opacity:1}],{duration:400,delay:280}));
        out.push(A($('#resCard',h),[{opacity:0,transform:'translateY(34px) scale(.97)'},{opacity:1,transform:'translateY(0) scale(1)'}],{duration:760,delay:340,easing:EASE.expo}));
        out.push(A($('.rc-av .ring',h),[{opacity:0,transform:'scale(.5)'},{opacity:1,transform:'scale(1)'}],{duration:620,delay:600,easing:EASE.spring}));
        $$('.rc-chips .chip',h).forEach((c,i)=> out.push(A(c,[{opacity:0,transform:'translateY(8px) scale(.8)'},{opacity:1,transform:'translateY(0) scale(1)'}],{duration:520,delay:760+i*120,easing:EASE.spring})));
        $$('.rc-row',h).forEach((r,i)=> out.push(A(r,[{opacity:0,transform:'translateX(-12px)'},{opacity:1,transform:'translateX(0)'}],{duration:480,delay:840+i*120,easing:EASE.expo})));
        out.push(A($('.res-cta',h),[{opacity:0,transform:'translateY(16px)'},{opacity:1,transform:'translateY(0)'}],{duration:560,delay:1080,easing:EASE.expo}));
        return out;
      }
    },
    {
      id:'game', n:'07', t:'Gamification', d:'Points · streak · level-up',
      build(h){
        const out=[];
        // confetti
        const cl=$('#confetti',h); cl.innerHTML='';
        const cols=['#570228','#7A1742','#B6A7CC','#CFC4DE','#C9A24B','#fffdf8'];
        for(let i=0;i<40;i++){
          const c=document.createElement('div'); c.className='conf';
          c.style.left=Math.random()*100+'%';
          c.style.background=cols[i%cols.length];
          c.style.borderRadius=Math.random()>.5?'50%':'2px';
          cl.appendChild(c);
          const dx=(Math.random()*120-60), dur=1600+Math.random()*1400, dl=900+Math.random()*700, rot=Math.random()*720-360;
          out.push(A(c,[{transform:'translate(0,-20px) rotate(0)',opacity:1},{transform:`translate(${dx}px,860px) rotate(${rot}deg)`,opacity:1,offset:.85},{transform:`translate(${dx}px,900px) rotate(${rot}deg)`,opacity:0}],{duration:dur,delay:dl,easing:'cubic-bezier(.3,.2,.5,1)'}));
        }
        out.push(A($('#gameDim',h),[{opacity:0},{opacity:1}],{duration:400}));
        out.push(A($('#reward',h),[{transform:'translateY(120%)'},{transform:'translateY(0)'}],{duration:760,delay:120,easing:EASE.spring}));
        out.push(A($('#rwBadge',h),[{opacity:0,transform:'translate(-50%,8px) scale(.6)'},{opacity:1,transform:'translate(-50%,0) scale(1)'}],{duration:560,delay:520,easing:EASE.spring}));
        out.push(A($('#rwPts',h),[{opacity:0,transform:'scale(.4)'},{opacity:1,transform:'scale(1.12)',offset:.7},{opacity:1,transform:'scale(1)'}],{duration:640,delay:560,easing:EASE.spring}));
        out.push(A($('.rw-sub',h),[{opacity:0},{opacity:1}],{duration:400,delay:760}));
        $$('.rw-stats .s',h).forEach((s,i)=> out.push(A(s,[{opacity:0,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],{duration:520,delay:900+i*120,easing:EASE.expo})));
        out.push(A($('.rw-level',h),[{opacity:0},{opacity:1}],{duration:400,delay:1100}));
        out.push(A($('#levelup',h),[{opacity:0,transform:'translate(-50%,-110%) scale(.4)'},{opacity:1,transform:'translate(-50%,-150%) scale(1.05)',offset:.7},{opacity:1,transform:'translate(-50%,-150%) scale(1)'}],{duration:720,delay:2350,easing:EASE.spring}));
        return out;
      },
      onFrame(frac,h){
        const total = Math.round(lerp(1240,1290, clamp((frac-0.25)/0.4)));
        $('#rwTotal',h).textContent = total.toLocaleString();
        const pct = Math.round(lerp(60,100, clamp((frac-0.3)/0.5)));
        $('#lvPct',h).textContent = pct+'%';
        $('#lvFill',h).style.width = pct+'%';
        const lv = frac>0.86 ? 'Lv 5' : 'Lv 4';
        $('#lvName',h).textContent = lv;
      }
    },
  ];

  // =================================================================
  //  ENGINE
  // =================================================================
  let curIdx = 0, curAnims = [], duration = 1, raf = 0, playing = false, flowing = false;

  function host(){ return $('#'+scenes[curIdx].id); }

  function showScreen(idx){
    $$('.screen', screens).forEach(s=>s.classList.remove('show'));
    $('#'+scenes[idx].id).classList.add('show');
  }

  function cancelAnims(){ curAnims.forEach(a=>{ try{a.anim.cancel();}catch(e){} }); curAnims=[]; }
  function stopRaf(){ if(raf) cancelAnimationFrame(raf); raf=0; }

  function loadScene(idx, autoplay=true){
    stopRaf(); cancelAnims();
    curIdx = idx;
    showScreen(idx);
    const sc = scenes[idx];
    curAnims = sc.build(host());
    duration = Math.max(1, ...curAnims.map(a=>a.end));
    setActiveBtn(idx);
    seek(0);
    if(autoplay) play();
  }

  function frameUpdate(ms){
    const frac = clamp(ms/duration);
    const sc = scenes[curIdx];
    if(sc.onFrame) sc.onFrame(frac, host());
    $('#scrub').value = Math.round(frac*1000);
    $('#timeLbl').textContent = (ms/1000).toFixed(1)+'s';
  }

  function seek(ms){
    ms = clamp(ms, 0, duration);
    curAnims.forEach(a=>{ try{ a.anim.currentTime = Math.min(ms, a.end); }catch(e){} });
    frameUpdate(ms);
  }

  function play(){
    playing = true;
    curAnims.forEach(a=>{
      if(a.anim.currentTime >= a.end) return;
      a.anim.play();
    });
    // if already at end, restart
    const lead = leadAnim();
    if(lead && lead.anim.currentTime >= duration-1){ restart(); return; }
    tick();
  }

  function leadAnim(){
    let best=null;
    for(const a of curAnims){ if(!best || a.end>best.end) best=a; }
    return best;
  }

  function tick(){
    const lead = leadAnim();
    const ms = lead ? (lead.anim.currentTime||0) : duration;
    frameUpdate(ms);
    if(ms < duration && playing){ raf = requestAnimationFrame(tick); }
    else { playing=false; stopRaf(); }
  }

  function restart(){ loadScene(curIdx, true); }

  // ---- transitions / flow ----
  const sleep = (ms)=>new Promise(r=>setTimeout(r,ms));
  async function doWipe(toIdx){
    wipe.style.pointerEvents='auto';
    const m1 = wipe.animate([{transform:'translateY(101%)'},{transform:'translateY(0)'}],{duration:380,easing:EASE.expo,fill:'forwards'});
    wipeMark.animate([{opacity:0,letterSpacing:'2px'},{opacity:1,letterSpacing:'8px'}],{duration:380,fill:'forwards'});
    await m1.finished;
    loadScene(toIdx, false);
    const m2 = wipe.animate([{transform:'translateY(0)'},{transform:'translateY(-101%)'}],{duration:440,easing:EASE.expo,fill:'forwards'});
    wipeMark.animate([{opacity:1},{opacity:0}],{duration:200,fill:'forwards'});
    play();
    await m2.finished;
    wipe.style.transform='translateY(101%)';
    wipe.style.pointerEvents='none';
  }

  async function playFlow(){
    if(flowing) return;
    flowing = true;
    const btn = $('#btnFlow'); btn.textContent='■ Stop';
    for(let i=0;i<scenes.length;i++){
      if(!flowing) break;
      if(i===0) loadScene(0,true); else await doWipe(i);
      await sleep(duration + 700);
    }
    flowing = false; btn.textContent='▶ Full flow';
  }
  function stopFlow(){ flowing=false; $('#btnFlow').textContent='▶ Full flow'; }

  // =================================================================
  //  STUDIO UI
  // =================================================================
  const list = $('#sceneList');
  scenes.forEach((s,i)=>{
    const b=document.createElement('button');
    b.className='sc-btn'; b.dataset.idx=i;
    b.innerHTML=`<span class="n">${s.n}</span><span><span class="t" style="display:block">${s.t}</span><span class="d">${s.d}</span></span>`;
    b.addEventListener('click',()=>{ stopFlow(); loadScene(i,true); });
    list.appendChild(b);
  });
  function setActiveBtn(idx){ $$('.sc-btn',list).forEach((b,i)=>b.classList.toggle('active', i===idx)); }

  $('#scrub').addEventListener('input', e=>{
    playing=false; stopRaf(); stopFlow();
    curAnims.forEach(a=>a.anim.pause());
    seek((+e.target.value/1000)*duration);
  });
  $('#btnReplay').addEventListener('click', ()=>{ stopFlow(); restart(); });
  $('#btnFlow').addEventListener('click', ()=>{ if(flowing) stopFlow(); else playFlow(); });

  // tap inside the phone replays current scene
  $('.screen-host').addEventListener('click', (e)=>{
    if(e.target.closest('#wipe')) return;
    if(!flowing) restart();
  });

  // boot
  window.addEventListener('load', ()=>{ setTimeout(()=>playFlow(), 300); });
  loadScene(0, false);
})();
