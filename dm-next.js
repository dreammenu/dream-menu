/* Dream Menu: the experience layer (v130, 18 Dec 2026). See dm-next.css.
   1. Bars draw when they come into view.
   2. Links are fetched a moment before they are opened, so pages change quickly.
   3. The home hero carries the atlas: every venue guests have named in Britain and Ireland (nx-atlas.js,
      written by tools/build_next.py from the same venue data as the map). It only shows what the map shows.
   Nothing here reads or changes a figure. */
(function(){
'use strict';
var doc=document, root=doc.documentElement;
var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function $(s,c){return (c||doc).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||doc).querySelectorAll(s))}

/* ---------- 1. bars ---------- */
var BARS='.hb-t>i,.bt>i,.hv-t>i,.t>i:not([class])';
function bars(scope){
  if(calm||!('IntersectionObserver' in window))return;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(!e.isIntersecting)return;
      var tr=e.target, el=tr._nxBar; io.unobserve(tr); if(!el)return;
      el.classList.remove('nx-wait'); el.classList.add('nx-draw');
    });
  },{rootMargin:'0px 0px -6% 0px'});
  var vh=window.innerHeight, row=0, lastTop=-1;
  $$(BARS,scope||$('main')||doc).forEach(function(el){
    if(el.classList.contains('nx-draw')||el.classList.contains('nx-wait'))return;
    if(!/width\s*:/.test(el.getAttribute('style')||''))return;      /* only bars whose length is a figure */
    var r=el.getBoundingClientRect();
    if(!r.width&&!r.height)return;                                    /* hidden (a closed tab or fold): leave alone */
    if(Math.abs(r.top-lastTop)>2){row=(r.top-lastTop<120&&lastTop>=0)?row+1:0;lastTop=r.top}
    el.style.setProperty('--nx-d',Math.min(row,8)*0.05+'s');
    if(r.top<vh*0.94){el.classList.add('nx-draw');return}             /* already on screen: draw now */
    /* watch the track, not the bar: a bar squeezed to nothing has no area for the browser to see arriving */
    el.classList.add('nx-wait'); var tr=el.parentNode; tr._nxBar=el; io.observe(tr);
  });
}

/* ---------- 2. quick page changes ---------- */
function speculate(){
  try{
    if(!(window.HTMLScriptElement&&HTMLScriptElement.supports&&HTMLScriptElement.supports('speculationrules')))return;
    if(navigator.connection&&navigator.connection.saveData)return;
    var s=doc.createElement('script'); s.type='speculationrules';
    s.textContent=JSON.stringify({prefetch:[{where:{and:[{href_matches:'/*'},
      {not:{href_matches:['/logout*','/login*','/api/*','/partner/*','/*.png','/*.svg','/*.pdf']}}]},eagerness:'moderate'}]});
    doc.head.appendChild(s);
  }catch(e){}
}

/* ---------- 2b. every dish named on the home page opens its own page ---------- */
function dishLinks(){
  var nav=window.DM_NAV; if(!nav||!nav.dishes)return;
  var by={}; nav.dishes.forEach(function(d){by[d.t.toLowerCase()]=d.u});
  $$('.h-menu li .d, .ccard .hb-l').forEach(function(el){
    if(el.querySelector('a'))return;
    var u=by[(el.textContent||'').trim().toLowerCase()]; if(!u)return;
    var a=doc.createElement('a'); a.href=u; a.className='nx-dish'; a.textContent=el.textContent; el.textContent=''; el.appendChild(a);
  });
}

/* ---------- 3. the atlas ---------- */
function atlas(){
  var hero=$('.h-hero'); if(!hero||!window.CanvasRenderingContext2D)return;
  var copy=$('.h-copy',hero), card=$('.h-menu-in',hero); if(!copy||!card)return;
  var cv=doc.createElement('canvas'); cv.className='nx-atlas'; cv.setAttribute('aria-hidden','true');
  hero.insertBefore(cv,hero.firstChild);
  var cap=doc.createElement('p'); cap.className='nx-cap';
  cap.innerHTML='<i></i>Every light is a place a guest named. <a href="/map">Open the map</a>';
  hero.appendChild(cap);
  /* the name of the venue under the pointer: a small label above everything, so the card never hides it */
  var tip=doc.createElement('div'); tip.className='nx-tip'; tip.setAttribute('aria-hidden','true'); tip.innerHTML='<b></b><span></span>';
  hero.appendChild(tip);
  function tipAt(pq,nm,a){
    if(tip._n!==nm){tip._n=nm; tip.firstChild.textContent=nm[0]; tip.lastChild.textContent=nm[1]||''; tip.lastChild.style.display=nm[1]?'':'none'}
    var bw=tip.offsetWidth, bh=tip.offsetHeight, bx=pq[0]+14, by=pq[1]-bh-10;
    if(bx+bw>W-8)bx=pq[0]-bw-14; if(bx<8)bx=8; if(by<8)by=pq[1]+14;
    tip.style.transform='translate('+Math.round(bx)+'px,'+Math.round(by)+'px)'; tip.style.opacity=String(a);
  }
  var A=null, ctx=cv.getContext('2d'), W=0, H=0, dpr=1, T=null, hot=-1, pulse=null, raf=0, seen=false, t0=0;
  var glowG=sprite(222,189,26), glowB=sprite(170,179,238);

  function sprite(r,g,b){
    var c=doc.createElement('canvas'); c.width=c.height=64; var x=c.getContext('2d');
    var gr=x.createRadialGradient(32,32,0,32,32,32);
    gr.addColorStop(0,'rgba('+r+','+g+','+b+',.55)'); gr.addColorStop(.25,'rgba('+r+','+g+','+b+',.16)'); gr.addColorStop(1,'rgba('+r+','+g+','+b+',0)');
    x.fillStyle=gr; x.fillRect(0,0,64,64); return c;
  }
  function hash(i){var x=Math.sin(i*127.1+311.7)*43758.5453; return x-Math.floor(x)}

  /* where Britain sits: on wide screens between the words and the menu card, on phones behind the card */
  function layout(){
    var hr=hero.getBoundingClientRect(), cr=copy.getBoundingClientRect(), kr=card.getBoundingClientRect();
    W=hr.width; H=hr.height; dpr=Math.min(window.devicePixelRatio||1,2);
    cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr);
    var two=kr.left>cr.left+cr.width*0.6, s, ox, oy;
    if(two){
      var gapL=Math.min(cr.right,kr.left-40)-hr.left, gapR=kr.left-hr.left;
      s=Math.max(H*1.06,700)/A.h;                      /* Britain a little taller than the hero */
      var ax=(gapL+gapR)/2+(gapR-gapL)*0.08, ay=H*0.40; /* the central belt sits in the gap */
      ox=ax-470*s; oy=ay-372*s;
      cap.style.left=Math.max(16,Math.min(gapL+10,W-250))+'px'; cap.style.bottom='22px'; cap.style.right='auto';
      cap.hidden=(gapR-gapL)<150;
    }else{
      /* phones: Britain sits to the right of the headline, where the short lines leave room, and fades under the words */
      s=560/A.h; ox=W*0.77-470*s; oy=Math.max(150,(cr.top-hr.top)+96)-372*s;
      cap.hidden=true;
    }
    T={s:s,ox:ox,oy:oy,two:two,copy:{l:cr.left-hr.left,r:cr.right-hr.left,t:cr.top-hr.top,b:cr.bottom-hr.top},
       card:{l:kr.left-hr.left,r:kr.right-hr.left,t:kr.top-hr.top,b:kr.bottom-hr.top}};
  }
  function px(p){return [T.ox+p[0]*T.s, T.oy+p[1]*T.s]}
  function pos(i){
    var p=A.pts[i], q=px(p);
    if(!p[2]){var a=hash(i)*6.283, r=(0.6+hash(i+9)*2.6)*Math.max(1,T.s*1.4); q[0]+=Math.cos(a)*r; q[1]+=Math.sin(a)*r*0.8}
    return q;
  }
  function inside(x,y,b,pad){return x>b.l-pad&&x<b.r+pad&&y>b.t-pad&&y<b.b+pad}

  function draw(now){
    raf=0; if(!A||!T)return;
    var k=calm?1:Math.min(1,(now-t0)/1600); k=1-Math.pow(1-k,3);
    ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,W,H);
    /* land */
    ctx.lineJoin='round'; ctx.lineWidth=1;
    A.coast.forEach(function(ring){
      ctx.beginPath();
      for(var i=0;i<ring.length;i+=2){var x=T.ox+ring[i]*T.s, y=T.oy+ring[i+1]*T.s; if(i)ctx.lineTo(x,y); else ctx.moveTo(x,y)}
      ctx.closePath(); ctx.fillStyle='rgba(170,179,238,'+(0.055*k)+')'; ctx.fill();
      ctx.strokeStyle='rgba(201,205,230,'+(0.26*k)+')'; ctx.stroke();
    });
    /* venues: glow first so dense cities bloom, then the points */
    ctx.globalCompositeOperation='lighter';
    var n=A.pts.length, show=Math.floor(n*k), i, q, g;
    for(i=0;i<show;i++){q=P[i]; g=A.pts[O[i]][2]?glowG:glowB; var r=A.pts[O[i]][2]?11:8; ctx.globalAlpha=A.pts[O[i]][2]?0.4:0.26; ctx.drawImage(g,q[0]-r,q[1]-r,r*2,r*2)}
    ctx.globalAlpha=1; ctx.globalCompositeOperation='source-over';
    for(i=0;i<show;i++){q=P[i]; var ex=A.pts[O[i]][2];
      ctx.fillStyle=ex?'rgba(244,214,74,.95)':'rgba(190,197,240,.7)'; ctx.beginPath(); ctx.arc(q[0],q[1],ex?1.25:1,0,6.283); ctx.fill()}
    /* city names, where there is room */
    if(k>0.6&&T.two){
      ctx.font='700 10.5px "League Spartan","Arial Black",Arial,sans-serif'; ctx.textBaseline='middle';
      try{ctx.letterSpacing='1.2px'}catch(e){}
      var placed=[], named=[];
      var SHORT={'Newcastle upon Tyne':'Newcastle'};
      A.cities.forEach(function(c){
        var q=px([c[1],c[2]]), txt=(SHORT[c[0]]||c[0]).toUpperCase(), tw=ctx.measureText(txt).width;
        /* a smaller place beside a bigger one goes unnamed (the list runs from the most venues down) */
        for(var m=0;m<named.length;m++){if(Math.abs(named[m][0]-q[0])<58&&Math.abs(named[m][1]-q[1])<34&&named.length>1)return}
        /* try the right of the city, then the left, then above and below: first place that is clear wins */
        var R=[q[0]+15,q[1],0], L=[q[0]-15-tw,q[1],1], UL=[q[0]-tw-4,q[1]-20,2], DL=[q[0]-tw-4,q[1]+20,2], UR=[q[0]+6,q[1]-20,2], DR=[q[0]+6,q[1]+20,2];
        /* keep clear of the bigger city next door: its name goes on the far side */
        var nb=null, nd=1e9; A.cities.forEach(function(o){if(o===c)return; var d=Math.abs(o[1]-c[1])+Math.abs(o[2]-c[2]); if(d<nd&&(A.cities.indexOf(o)<A.cities.indexOf(c)||A.cities.indexOf(c)===0&&A.cities.indexOf(o)===1)){nd=d;nb=o}});
        var tries=(nb&&nd<140&&nb[1]>c[1])?[L,DL,UL,R,DR]:[R,UR,DR,L,DL], hit=null;
        for(var t=0;t<tries.length&&!hit;t++){
          var tx=tries[t][0], ty=tries[t][1], box={l:tx-5,r:tx+tw+5,t:ty-9,b:ty+9}, ok=true;
          if(box.r>T.card.l-6&&box.l<T.card.r+6&&box.b>T.card.t-6&&box.t<T.card.b+6)ok=false;
          if(T.two&&box.l<T.copy.r-34)ok=false;
          if(box.t<8||box.b>H-8||box.r>W-6||box.l<6)ok=false;
          for(var j=0;ok&&j<placed.length;j++){var o=placed[j]; if(box.l<o.r&&box.r>o.l&&box.t<o.b&&box.b>o.t)ok=false}
          if(ok)hit={tx:tx,ty:ty,box:box,side:tries[t][2]};
        }
        if(!hit)return;
        placed.push(hit.box); named.push(q);
        ctx.globalAlpha=(k-0.6)/0.4;
        if(hit.side<2){ctx.strokeStyle='rgba(255,255,255,.45)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(q[0]+(hit.side?-5:5),q[1]); ctx.lineTo(hit.side?hit.tx+tw+3:hit.tx-3,hit.ty); ctx.stroke()}
        ctx.fillStyle='rgba(255,255,255,.92)'; ctx.fillText(txt,hit.tx,hit.ty);
        ctx.globalAlpha=1;
      });
      try{ctx.letterSpacing='0px'}catch(e){}
    }
    /* the venue under the pointer, or the one the atlas is calling out */
    var f=hot>=0?{i:hot,a:1}:pulse, shown=false;
    if(f&&k>=1){
      var p=A.pts[O[f.i]], pq=P[f.i], nm=A.names[p[3]], a=f.a;
      if(nm){
        var age=hot>=0?0.5:f.t;
        ctx.strokeStyle='rgba(244,214,74,'+(0.9*a*(1-age))+')'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(pq[0],pq[1],4+age*22,0,6.283); ctx.stroke();
        ctx.fillStyle='rgba(255,255,255,'+a+')'; ctx.beginPath(); ctx.arc(pq[0],pq[1],2.6,0,6.283); ctx.fill();
        tipAt(pq,nm,a);
        shown=true;
        ctx.globalAlpha=1;
      }
    }
    if(!shown)tip.style.opacity='0';
    if(k<1||(pulse&&hot<0))tick();
  }
  function tick(){if(!raf)raf=requestAnimationFrame(step)}
  function step(now){
    if(pulse&&hot<0){pulse.t=(now-pulse.t0)/2600; pulse.a=pulse.t<0.12?pulse.t/0.12:(pulse.t>0.8?Math.max(0,(1-pulse.t)/0.2):1); if(pulse.t>=1)pulse=null}
    draw(now);
  }
  var O=[], P=[], NAMED=[];
  function place(){
    layout();
    P=O.map(function(i){return pos(i)});
    NAMED=[];
    for(var j=0;j<O.length;j++){var p=A.pts[O[j]], q=P[j];
      if(p[3]>=0&&q[0]>8&&q[0]<W-8&&q[1]>8&&q[1]<H-8&&!inside(q[0],q[1],T.card,4)&&!(T.two&&q[0]<T.copy.r+10))NAMED.push(j)}
  }
  function start(){
    A=window.DM_ATLAS; if(!A||!A.pts)return;
    /* points appear from the north down, a few out of turn */
    O=A.pts.map(function(_,i){return i}).sort(function(a,b){return (A.pts[a][1]+hash(a)*260)-(A.pts[b][1]+hash(b)*260)});
    place(); cv.classList.add('on'); t0=performance.now(); tick();
    var rt=0; window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){place();tick()},120)});
    if(doc.fonts&&doc.fonts.ready)doc.fonts.ready.then(function(){place();tick()});
    /* the pointer finds the nearest named venue */
    hero.addEventListener('pointermove',function(e){
      if(e.pointerType==='touch')return;
      var r=hero.getBoundingClientRect(), x=e.clientX-r.left, y=e.clientY-r.top, best=-1, bd=900;
      for(var j=0;j<NAMED.length;j++){var q=P[NAMED[j]], d=(q[0]-x)*(q[0]-x)+(q[1]-y)*(q[1]-y); if(d<bd){bd=d;best=NAMED[j]}}
      if(best!==hot){hot=best;tick()}
      hero.style.cursor=(hot>=0&&!e.target.closest('a,button,input,.h-menu-in'))?'pointer':'';
    });
    hero.addEventListener('pointerleave',function(){if(hot>=0){hot=-1;tick()}hero.style.cursor=''});
    /* a click on a lit venue opens it on the map */
    hero.addEventListener('click',function(e){
      if(hot<0||e.target.closest('a,button,input,form,summary,label,.h-menu-in'))return;
      var nm=A.names[A.pts[O[hot]][3]]; if(nm&&nm[2])location.href='/map#venue-'+nm[2];
    });
    /* left alone, it calls out a venue every few seconds while the hero is on screen */
    if(!calm&&'IntersectionObserver' in window){
      new IntersectionObserver(function(es){seen=es[0].isIntersecting},{threshold:0.25}).observe(hero);
      setInterval(function(){
        if(!seen||doc.hidden||hot>=0||pulse||!NAMED.length)return;
        var j=NAMED[Math.floor(Math.random()*NAMED.length)];
        pulse={i:j,t0:performance.now(),t:0,a:0}; tick();
      },3400);
    }
  }
  var s=doc.createElement('script'); s.src='/nx-atlas.js'; s.async=true; s.onload=start; doc.head.appendChild(s);

  /* the menu card leans a little towards the pointer */
  if(!calm&&window.matchMedia('(hover:hover)').matches){
    hero.addEventListener('pointermove',function(e){
      var r=card.getBoundingClientRect(), dx=(e.clientX-(r.left+r.width/2))/r.width, dy=(e.clientY-(r.top+r.height/2))/r.height;
      if(Math.abs(dx)>1.6||Math.abs(dy)>1.2){card.style.removeProperty('--nx-rx');card.style.removeProperty('--nx-ry');return}
      card.style.setProperty('--nx-ry',(dx*5).toFixed(2)+'deg'); card.style.setProperty('--nx-rx',(-dy*4).toFixed(2)+'deg');
    });
    hero.addEventListener('pointerleave',function(){card.style.removeProperty('--nx-rx');card.style.removeProperty('--nx-ry')});
  }
}

function go(){
  dishLinks(); bars(); speculate(); atlas();
  /* charts and lists drawn after load (rankings, the generator, partner pages) get the same treatment */
  if(!calm&&'MutationObserver' in window){
    var main=$('main'), t=0;
    if(main)new MutationObserver(function(){clearTimeout(t);t=setTimeout(function(){bars()},180)}).observe(main,{childList:true,subtree:true});
  }
}
if(doc.readyState==='loading')doc.addEventListener('DOMContentLoaded',go); else go();
})();
