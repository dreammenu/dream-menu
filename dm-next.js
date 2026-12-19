/* Dream Menu: the experience layer (v130 to v133, 18 Dec 2026). See dm-next.css.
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


/* ---------- 0. night and light (v131) ---------- */
function themeSwitch(){
  var wrap=$('header.top .wrap'); if(!wrap||$('.nx-theme'))return;
  var b=doc.createElement('button'); b.type='button'; b.className='nx-theme';
  b.innerHTML='<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>'+
    '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/></svg>';
  function label(){var d=root.getAttribute('data-theme')!=='light'; b.setAttribute('aria-label',d?'Switch to the light version':'Switch to the night version'); b.title=b.getAttribute('aria-label'); b.setAttribute('aria-pressed',d?'false':'true')}
  function set(t){root.setAttribute('data-theme',t); try{localStorage.setItem('dm-theme',t)}catch(e){} label(); window.dispatchEvent(new Event('dm-theme'))}
  b.addEventListener('click',function(){
    var t=root.getAttribute('data-theme')==='light'?'dark':'light';
    if(doc.startViewTransition&&!calm)doc.startViewTransition(function(){set(t)}); else set(t);
  });
  label();
  var search=$('.msearch',wrap); if(search&&search.parentNode===wrap)wrap.insertBefore(b,search.nextSibling); else wrap.appendChild(b);
  /* phones have no room in the header: the same switch sits in the footer as words */
  var fb=$('.footband');
  if(fb){var f=doc.createElement('button'); f.type='button'; f.className='nx-theme-foot';
    var words=function(){f.textContent=root.getAttribute('data-theme')==='light'?'Switch to the night version':'Switch to the light version'};
    f.addEventListener('click',function(){b.click()}); window.addEventListener('dm-theme',words); words(); fb.appendChild(f)}
  /* paper stays white: printing and Save as PDF use the light version, then the visitor's choice comes back */
  var was=null;
  window.addEventListener('beforeprint',function(){was=root.getAttribute('data-theme'); root.setAttribute('data-theme','light')});
  window.addEventListener('afterprint',function(){if(was)root.setAttribute('data-theme',was); was=null});
}

/* ---------- 1. bars ---------- */
var BARS='.hb-t>i,.bt>i,.hv-t>i,.t>i:not([class]),.dx-row>i>b';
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
  var glowG=glowSprite(222,189,26), glowB=glowSprite(170,179,238);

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
    if(k>0.6&&T.two){      /* phones: the words sit over the map, so city names stay off and the venue call-outs do the naming */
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
    /* v144 (19 Dec 2026, Gordon: "I don't like the venue titles popping up randomly on the home page visual, remove that
       popping up element but retain the light map"). The map no longer calls out a venue every few seconds, and no name
       appears under the pointer or a tap. The lights, the city names and the "Open the map" link stay. */
  }
  loadAtlas(start);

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

/* ---------- the atlas data: loaded once, shared by the home hero and the local maps ---------- */
function loadAtlas(cb){
  if(window.DM_ATLAS&&window.DM_ATLAS.pts)return cb(window.DM_ATLAS);
  if(loadAtlas.q){loadAtlas.q.push(cb);return}
  loadAtlas.q=[cb];
  var s=doc.createElement('script'); s.src='/nx-atlas.js'; s.async=true;
  s.onload=function(){
    var A=window.DM_ATLAS; if(!A||!A.v)return;
    var f=A.f; A.pts=[];           /* the national drawing: venues inside its frame, placed on its grid */
    A.v.forEach(function(p){var la=p[0]/1e4, lo=p[1]/1e4; if(lo>f[0]&&lo<f[4]&&la>f[5]&&la<f[1])A.pts.push([Math.round((lo-f[0])*f[2]/f[3]*1000),Math.round((f[1]-la)/f[3]*1000),p[2],p[3]])});
    loadAtlas.q.forEach(function(c){try{c(A)}catch(e){}});
  };
  doc.head.appendChild(s);
}
function glowSprite(r,g,b){
  var c=doc.createElement('canvas'); c.width=c.height=64; var x=c.getContext('2d');
  var gr=x.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba('+r+','+g+','+b+',.55)'); gr.addColorStop(.25,'rgba('+r+','+g+','+b+',.16)'); gr.addColorStop(1,'rgba('+r+','+g+','+b+',0)');
  x.fillStyle=gr; x.fillRect(0,0,64,64); return c;
}

/* ---------- 4. the local map: what is around a venue, and where a city's or neighbourhood's places are ---------- */
function localAtlas(){
  var hero=$('main>.pg-hero'), path=location.pathname.replace(/\.html$/,'');
  var kind=/^\/venue\/[^/]+$/.test(path)?'venue':(/^\/(city|area)\/[^/]+$/.test(path)?'place':null);
  if(!hero||!kind||!window.CanvasRenderingContext2D)return;
  var wrap=$('.wrap',hero); if(!wrap||$('.has-ins',hero))return;
  loadAtlas(function(A){
    var byId={}; A.names.forEach(function(n,i){byId[n[2]]=i});
    var nameOf={}; A.v.forEach(function(p,i){if(p[3]>=0)nameOf[p[3]]=i});
    function vOf(slug){var k=byId[slug+'-x']; if(k==null)k=byId[slug]; return k==null?-1:nameOf[k]}
    var KM=111.32, c0=null, rk=1, self=-1, linked=[], href={};
    function km(a,b){var dy=(a[0]-b[0])/1e4*110.57, dx=(a[1]-b[1])/1e4*KM*Math.cos(b[0]/1e4*Math.PI/180); return Math.sqrt(dx*dx+dy*dy)}
    var NICE=[0.25,0.5,1,2,3,5,10,20,30,50];
    if(kind==='venue'){
      var g=$('.gplace[data-la]',hero); self=vOf(path.split('/').pop());
      if(g)c0=[Math.round(parseFloat(g.getAttribute('data-la'))*1e4),Math.round(parseFloat(g.getAttribute('data-lo'))*1e4)];
      else if(self>=0)c0=[A.v[self][0],A.v[self][1]];
      if(!c0||isNaN(c0[0]))return;
      var ds=[]; A.v.forEach(function(p,i){if(p[2]&&i!==self){var d=km(p,c0); if(d<=50)ds.push(d)}}); ds.sort(function(a,b){return a-b});
      if(ds.length<3)return;                       /* nothing else nearby to show */
      var want=ds[Math.min(ds.length-1,11)]; rk=NICE[NICE.length-1];
      for(var n=0;n<NICE.length;n++)if(NICE[n]>=want){rk=NICE[n];break}
      if(rk<0.5)rk=0.5;
    }else{
      $$('main a[href^="/venue/"]').forEach(function(a){var sl=a.getAttribute('href').split('/').pop().split('#')[0].split('?')[0], i=vOf(sl); if(i>=0&&linked.indexOf(i)<0){linked.push(i);href[i]=a.getAttribute('href')}});
      if(linked.length<3)return;
      var las=linked.map(function(i){return A.v[i][0]}).sort(function(a,b){return a-b}), los=linked.map(function(i){return A.v[i][1]}).sort(function(a,b){return a-b});
      c0=[las[las.length>>1],los[los.length>>1]];
      var dd=linked.map(function(i){return km(A.v[i],c0)}).sort(function(a,b){return a-b}), w=dd[Math.min(dd.length-1,Math.floor(dd.length*0.85))]*1.12;
      rk=NICE[NICE.length-1]; for(var m=0;m<NICE.length;m++)if(NICE[m]>=w){rk=NICE[m];break}
      if(rk<0.5)rk=0.5;
    }
    /* the venues in view */
    var cosl=Math.cos(c0[0]/1e4*Math.PI/180), IN=[];
    A.v.forEach(function(p,i){
      if(!p[2]&&i!==self)return;                  /* approximate pins sit on a town centre: left out of a close view */
      var x=(p[1]-c0[1])/1e4*KM*cosl/rk, y=(c0[0]-p[0])/1e4*110.57/rk, r=Math.sqrt(x*x+y*y);
      if(r<=1.0)IN.push({i:i,x:x,y:y,r:r,hi:linked.indexOf(i)>=0,self:i===self});
    });
    if(IN.length<3)return;
    IN.sort(function(a,b){return a.r-b.r});
    function dist(k){return k<1?(k*1000)+' m':k+' km'}
    /* venue pages: the nearest named places carry a number on the map and their name in a list beside it */
    var NEAR=[];
    if(kind==='venue'){
      IN.forEach(function(o){if(!o.self&&A.v[o.i][3]>=0&&NEAR.length<8){o.num=NEAR.length+1; NEAR.push(o)}});
    }
    /* neighbours on the same street sit on top of each other: their numbers fan out, each tied to its light by a short line */
    function fan(){
      var c=S/2, min=20;
      NEAR.forEach(function(o){var q=P(o); o.mx=q[0]; o.my=q[1]});
      for(var it=0;it<60;it++){
        NEAR.forEach(function(o,a){
          var dx=o.mx-c, dy=o.my-c, d=Math.sqrt(dx*dx+dy*dy)||0.01;
          if(d<19){var ang=d<0.5?(a*2.4):Math.atan2(dy,dx); o.mx=c+Math.cos(ang)*19; o.my=c+Math.sin(ang)*19}
          for(var b=a+1;b<NEAR.length;b++){var p=NEAR[b], ex=p.mx-o.mx, ey=p.my-o.my, e=Math.sqrt(ex*ex+ey*ey);
            if(e<min){if(e<0.01){ex=Math.cos(b*2.4);ey=Math.sin(b*2.4);e=1} var push=(min-e)/2; ex/=e; ey/=e; o.mx-=ex*push; o.my-=ey*push; p.mx+=ex*push; p.my+=ey*push}}
        });
      }
    }
    function linkFor(o){var nm=A.names[A.v[o.i][3]]; return href[o.i]||(nm[3]?'/venue/'+nm[3]:'/map#venue-'+nm[2])}
    function metres(o){var m=o.r*rk*1000; return m<950?(Math.max(10,Math.round(m/10)*10))+' m':(Math.round(m/100)/10)+' km'}
    var box=doc.createElement('div'); box.className='nx-local';
    box.innerHTML='<canvas aria-hidden="true"></canvas><p class="nx-local-cap"><i></i>'+(kind==='venue'?'Other places guests named nearby':'Where guests go here')+'. Rings at '+dist(rk/2)+' and '+dist(rk)+'. '+(window.matchMedia&&window.matchMedia('(hover:hover)').matches?'Point at a light for its name':'Tap a light for its name')+'. <a href="'+(kind==='venue'?'/map#venue-'+(self>=0?A.names[A.v[self][3]][2]:''):'/map')+'">Open the map</a></p>';
    var sky=$('.ct-sky',wrap); if(sky)wrap.insertBefore(box,sky); else wrap.appendChild(box);
    if(NEAR.length){
      var near=doc.createElement('div'); near.className='nx-near';
      near.innerHTML='<p>Nearest places guests named</p><ol>'+NEAR.map(function(o){var nm=A.names[A.v[o.i][3]];
        return '<li><a href="'+linkFor(o)+'" data-n="'+o.num+'"><i>'+o.num+'</i><b>'+nm[0].replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</b><span>'+metres(o)+'</span></a></li>'}).join('')+'</ol>';
      wrap.appendChild(near);
      near.addEventListener('pointerover',function(e){var a=e.target.closest('a[data-n]'); if(!a)return; var n=+a.getAttribute('data-n'); for(var j=0;j<IN.length;j++)if(IN[j].num===n){hot=j;tick();break}});
      near.addEventListener('pointerleave',function(){hot=-1;tick()});
    }
    hero.classList.add('nx-has-local');
    var tip=doc.createElement('div'); tip.className='nx-tip'; tip.setAttribute('aria-hidden','true'); tip.innerHTML='<b></b><span></span>'; box.appendChild(tip);
    var cv=$('canvas',box), ctx=cv.getContext('2d'), S=0, dpr=1, R=0, hot=-1, t0=performance.now(), raf=0, seen=true;
    var gG=glowSprite(237,202,69), gB=glowSprite(170,179,238);
    function size(){var w=cv.clientWidth; S=w; dpr=Math.min(window.devicePixelRatio||1,2); cv.width=cv.height=Math.round(w*dpr); R=w/2-14; fan()}
    function P(o){return [S/2+o.x*R,S/2+o.y*R]}
    function draw(now){
      raf=0; var k=calm?1:Math.min(1,(now-t0)/1500), c=S/2;
      ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,S,S);
      /* the scope */
      var bg=ctx.createRadialGradient(c,c,0,c,c,R); bg.addColorStop(0,'rgba(86,96,196,.34)'); bg.addColorStop(.7,'rgba(40,46,120,.2)'); bg.addColorStop(1,'rgba(13,16,48,.05)');
      ctx.fillStyle=bg; ctx.beginPath(); ctx.arc(c,c,R,0,6.283); ctx.fill();
      ctx.lineWidth=1; ctx.strokeStyle='rgba(201,205,230,.34)'; ctx.beginPath(); ctx.arc(c,c,R,0,6.283); ctx.stroke();
      ctx.setLineDash([2,5]); ctx.strokeStyle='rgba(201,205,230,.3)'; ctx.beginPath(); ctx.arc(c,c,R/2,0,6.283); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle='rgba(201,205,230,.14)'; ctx.beginPath(); ctx.moveTo(c-R,c); ctx.lineTo(c+R,c); ctx.moveTo(c,c-R); ctx.lineTo(c,c+R); ctx.stroke();
      ctx.font='700 9.5px "League Spartan","Arial Black",Arial,sans-serif'; ctx.fillStyle='rgba(201,205,230,.8)'; ctx.textBaseline='middle'; ctx.textAlign='center';
      ctx.fillText('N',c,c-R+9); ctx.textAlign='left';
      ctx.fillText(dist(rk/2).toUpperCase(),c+R/2*0.72+4,c-R/2*0.72-6); ctx.fillText(dist(rk).toUpperCase(),c+R*0.72+2,c-R*0.72-8);
      /* the lights arrive from the centre outwards */
      ctx.save(); ctx.beginPath(); ctx.arc(c,c,R,0,6.283); ctx.clip();
      ctx.globalCompositeOperation='lighter';
      IN.forEach(function(o){if(o.r>k*1.05)return; var q=P(o), big=o.hi||o.self, r=big?16:10; ctx.globalAlpha=big?0.75:0.42; ctx.drawImage(big?gG:(kind==='place'?gB:gG),q[0]-r,q[1]-r,r*2,r*2)});
      ctx.globalAlpha=1; ctx.globalCompositeOperation='source-over';
      IN.forEach(function(o){if(o.r>k*1.05)return; var q=P(o);
        if(o.self)return;
        ctx.fillStyle=(kind==='place'&&!o.hi)?'rgba(190,197,240,.8)':'rgba(244,214,74,.96)'; ctx.beginPath(); ctx.arc(q[0],q[1],o.hi?2.6:1.7,0,6.283); ctx.fill()});
      ctx.restore();
      /* this venue, at the centre */
      if(kind==='venue'){
        ctx.font='800 10px "League Spartan","Arial Black",Arial,sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
        NEAR.forEach(function(o){if(k<0.5)return; var q=P(o);
          ctx.strokeStyle='rgba(237,202,69,.7)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(q[0],q[1]); ctx.lineTo(o.mx,o.my); ctx.stroke()});
        NEAR.forEach(function(o){if(k<0.5)return;
          ctx.fillStyle='#edca45'; ctx.beginPath(); ctx.arc(o.mx,o.my,9,0,6.283); ctx.fill(); ctx.strokeStyle='rgba(13,16,48,.9)'; ctx.lineWidth=1.5; ctx.stroke();
          ctx.fillStyle='#0b0b0b'; ctx.fillText(String(o.num),o.mx,o.my+0.5)});
        ctx.textAlign='left';
        var ph=calm?0.4:((now-t0)%2600)/2600;
        ctx.strokeStyle='rgba(244,214,74,'+(0.85*(1-ph))+')'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(c,c,6+ph*26,0,6.283); ctx.stroke();
        ctx.fillStyle='#fff'; ctx.beginPath(); ctx.arc(c,c,4,0,6.283); ctx.fill(); ctx.strokeStyle='rgba(13,16,48,.9)'; ctx.lineWidth=1.5; ctx.stroke();
      }else if(k>0.7){
        /* a city's most-named places carry their names (the page lists them most-named first) */
        ctx.font='600 11px "Public Sans",system-ui,sans-serif'; var placed=[], shown=0;
        for(var a=0;a<linked.length&&shown<10;a++){
          var o=null; for(var b=0;b<IN.length;b++)if(IN[b].i===linked[a]){o=IN[b];break}
          if(!o||o.r>0.86)continue;
          var q=P(o), nm=A.names[A.v[o.i][3]][0]; if(nm.length>22)nm=nm.slice(0,21)+'\u2026';
          var tw=ctx.measureText(nm).width, tries=[[q[0]+8,q[1]],[q[0]-8-tw,q[1]],[q[0]-tw/2,q[1]-13],[q[0]-tw/2,q[1]+13]], hit=null;
          for(var t=0;t<tries.length&&!hit;t++){var bx={l:tries[t][0]-3,r:tries[t][0]+tw+3,t:tries[t][1]-8,b:tries[t][1]+8}, ok=bx.l>4&&bx.r<S-4&&bx.t>4&&bx.b<S-4;
            for(var j=0;ok&&j<placed.length;j++){var z=placed[j]; if(bx.l<z.r&&bx.r>z.l&&bx.t<z.b&&bx.b>z.t)ok=false}
            if(ok)hit=[tries[t],bx]}
          if(!hit)continue; placed.push(hit[1]); shown++;
          ctx.globalAlpha=(k-0.7)/0.3; ctx.lineWidth=3; ctx.strokeStyle='rgba(13,16,48,.85)'; ctx.strokeText(nm,hit[0][0],hit[0][1]); ctx.fillStyle='#fff'; ctx.fillText(nm,hit[0][0],hit[0][1]); ctx.globalAlpha=1;
        }
      }
      /* the place under the pointer */
      if(hot>=0&&k>=1){var h=IN[hot], hq=h.num?[h.mx,h.my]:P(h), hn=A.names[A.v[h.i][3]];
        ctx.strokeStyle='rgba(255,255,255,.95)'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(hq[0],hq[1],h.num?12:7,0,6.283); ctx.stroke();
        if(hn){tip.firstChild.textContent=hn[0]; tip.lastChild.textContent=h.self?'This venue':(hn[1]||''); var bw=tip.offsetWidth, bh=tip.offsetHeight, tx=hq[0]+12, ty=hq[1]-bh-8;
          if(tx+bw>S)tx=Math.max(0,hq[0]-bw-12); if(ty<-10)ty=hq[1]+12; tip.style.transform='translate('+Math.round(tx)+'px,'+Math.round(ty)+'px)'; tip.style.opacity='1'}
      }else tip.style.opacity='0';
      if(k<1||(kind==='venue'&&!calm&&seen&&!doc.hidden))raf=requestAnimationFrame(draw);
    }
    function tick(){if(!raf)raf=requestAnimationFrame(draw)}
    size(); tick();
    var rt=0; window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){size();tick()},120)});
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){seen=es[0].isIntersecting; if(seen)tick()},{threshold:0.1}).observe(box);
    function find(e){var r=cv.getBoundingClientRect(), x=e.clientX-r.left, y=e.clientY-r.top, best=-1, bd=400;
      for(var j=0;j<IN.length;j++){if(A.v[IN[j].i][3]<0)continue; var o=IN[j], q=o.num?[o.mx,o.my]:P(o), d=(q[0]-x)*(q[0]-x)+(q[1]-y)*(q[1]-y); if(o.num)d*=0.5; if(d<bd){bd=d;best=j}} return best}
    cv.addEventListener('pointermove',function(e){var b=find(e); if(b!==hot){hot=b;tick()} cv.style.cursor=(hot>=0&&!IN[hot].self)?'pointer':''});
    cv.addEventListener('pointerleave',function(){if(hot>=0){hot=-1;tick()}});
    /* a mouse click opens the place; on a touch screen the first tap names it and a second tap opens it */
    var tapped=-1;
    cv.addEventListener('click',function(e){var b=find(e); if(b<0||IN[b].self){tapped=-1;hot=-1;tick();return}
      var touch=window.matchMedia&&!window.matchMedia('(hover:hover)').matches;
      if(touch&&tapped!==b){tapped=b;hot=b;tick();return}
      location.href=linkFor(IN[b])});
  });
}

/* ---------- 4c. "The dishes people choose" as a scroll story (v145, home page) ----------
   The five course cards become one pinned chart: as the page scrolls, the chart moves from starter to drink and the
   dream menu fills in beside it. It reads the labels, bar widths and figures already printed in the cards, so it shows
   nothing the page did not already show. Reduced motion, or a browser without sticky positioning, keeps the cards. */
function story(){
  var grid=$('#courses .cgrid'); if(!grid||calm||!window.CSS||!CSS.supports||!CSS.supports('position','sticky'))return;
  var data=$$('.ccard',grid).map(function(c){var e=$('header .eyebrow',c), n=$('header .n',c);
    return {c:e?e.textContent.trim():'', n:n?n.textContent.trim():'', rows:$$('ol.hb li',c).map(function(li){var i=$('.hb-t i',li), l=$('.hb-l',li), v=$('.hb-v',li);
      return {l:l?l.textContent.trim():'', w:i?parseFloat(i.style.width)||0:0, v:v?v.textContent.trim():''}}).slice(0,5)}});
  if(data.length<3||data.some(function(d){return d.rows.length<3||!d.c}))return;
  var N=data.length, ROWS=Math.max.apply(null,data.map(function(d){return d.rows.length}));
  function el(t,c,h){var e=doc.createElement(t); if(c)e.className=c; if(h!=null)e.innerHTML=h; return e}
  function esc(x){return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
  var wrap=el('div','nx-story'); wrap.style.setProperty('--steps',N);
  var stage=el('div','nx-st-stage'); stage.setAttribute('aria-hidden','true');
  var copy=el('div','nx-st-copy','<p class="nx-st-k"></p><h3 class="nx-st-h"></h3><p class="nx-st-p"></p><ol class="nx-st-menu">'+data.map(function(d){return '<li><span>'+esc(d.c)+'</span><b>'+esc(d.rows[0].l)+'</b></li>'}).join('')+'</ol>');
  var chart=el('div','nx-st-chart'), rows=[];
  for(var r=0;r<ROWS;r++){var row=el('div','nx-st-row','<span class="l"></span><span class="t"><i></i></span><span class="v"></span>'); chart.appendChild(row); rows.push(row)}
  var dots=el('div','nx-st-dots',data.map(function(d,i){return '<button type="button" tabindex="-1" data-i="'+i+'">'+esc(d.c)+'</button>'}).join(''));
  stage.appendChild(copy); stage.appendChild(chart); stage.appendChild(dots); wrap.appendChild(stage);
  grid.parentNode.insertBefore(wrap,grid); grid.classList.add('nx-vh');
  var cur=-1, K=$('.nx-st-k',copy), H=$('.nx-st-h',copy), P=$('.nx-st-p',copy), M=$$('.nx-st-menu li',copy), D=$$('button',dots);
  function show(i){
    if(i===cur)return; cur=i; var d=data[i];
    K.textContent='Course '+(i+1)+' of '+N; H.textContent=d.c; P.textContent='Most named: '+d.rows[0].l+', '+d.rows[0].v+' of '+d.n+'.';
    stage.classList.remove('nx-st-in'); void stage.offsetWidth; stage.classList.add('nx-st-in');
    rows.forEach(function(row,j){var x=d.rows[j]; row.style.visibility=x?'':'hidden'; if(!x)return;
      row.firstChild.textContent=x.l; row.lastChild.textContent=x.v; row.children[1].firstChild.style.width=x.w+'%'; row.classList.toggle('nx-st-top',j===0)});
    M.forEach(function(li,j){li.classList.toggle('on',j<=i); li.classList.toggle('now',j===i)});
    D.forEach(function(b,j){b.classList.toggle('on',j===i)});
  }
  function span(){return Math.max(1,wrap.offsetHeight-stage.offsetHeight)}
  var raf=0;
  function tick(){raf=0; var top=parseFloat(getComputedStyle(stage).top)||0, p=(top-wrap.getBoundingClientRect().top)/span();
    show(Math.max(0,Math.min(N-1,Math.floor(Math.max(0,Math.min(0.9999,p))*N))))}
  window.addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(tick)},{passive:true});
  window.addEventListener('resize',function(){if(!raf)raf=requestAnimationFrame(tick)});
  dots.addEventListener('click',function(e){var b=e.target.closest('button[data-i]'); if(!b)return;
    var top=parseFloat(getComputedStyle(stage).top)||0, y=wrap.getBoundingClientRect().top+window.pageYOffset-top+span()*((+b.getAttribute('data-i')+0.15)/N);
    window.scrollTo({top:y,behavior:'smooth'})});
  show(0); tick();
}

/* ---------- 5. cards catch the light of the pointer (night theme) ---------- */
function spotlight(){
  if(!window.matchMedia('(hover:hover)').matches)return;
  var SPOT='.card,.ccard,.hf-card,.hb-card,.dmx-strip li,.tablewrap,.hp-food', cur=null;
  doc.addEventListener('pointermove',function(e){
    var el=e.target.closest?e.target.closest(SPOT):null;
    if(cur&&cur!==el){cur.style.removeProperty('--mx');cur.style.removeProperty('--my')}
    cur=el; if(!el)return;
    var r=el.getBoundingClientRect(); el.style.setProperty('--mx',(e.clientX-r.left)+'px'); el.style.setProperty('--my',(e.clientY-r.top)+'px');
  },{passive:true});
}

/* ---------- 6. lines draw themselves: chart lines, the city sketches and the small drawings ---------- */
function lines(scope){
  if(calm||!('IntersectionObserver' in window)||!Element.prototype.animate)return;
  if(!lines.io){
    lines.pending=[];
    lines.io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){lines.io.unobserve(e.target);run(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
    window.addEventListener('beforeprint',function(){lines.pending.forEach(clear);lines.pending=[]});
  }
  function clear(p){p.style.removeProperty('stroke-dasharray');p.style.removeProperty('stroke-dashoffset')}
  function parts(svg){
    return $$('path,polyline,line',svg).filter(function(p){
      if(p.closest('defs,marker,clipPath,pattern')||p.hasAttribute('pathLength')||p.getAttribute('stroke-dasharray'))return false;
      var cs=getComputedStyle(p); if(cs.stroke==='none'||(cs.fill!=='none'&&cs.fill!=='rgba(0, 0, 0, 0)')||cs.strokeDasharray!=='none'||cs.display==='none')return false;
      return true;
    });
  }
  function run(svg){
    var ps=svg._nx||[], n=ps.length;
    ps.forEach(function(o,i){
      var a=o.p.animate([{strokeDashoffset:o.len},{strokeDashoffset:0}],{duration:Math.min(1900,700+o.len*1.1),delay:Math.min(i,24)*(n>12?28:90),easing:'cubic-bezier(.3,.6,.2,1)',fill:'backwards'});
      o.p.style.strokeDashoffset='0';
      a.onfinish=a.oncancel=function(){clear(o.p)};
    });
    setTimeout(function(){ps.forEach(function(o){clear(o.p)})},5200);
    svg._nx=null;
  }
  var vh=window.innerHeight;
  $$('svg',scope||$('main')||doc).forEach(function(svg){
    if(svg._nxSeen||svg.closest('.dmi-badge,.pgate,button,a.btn,.mnav'))return; svg._nxSeen=1;
    if(svg.classList.contains('dmi'))return;
    var r=svg.getBoundingClientRect(); if(r.width<90||r.height<24)return;
    var ps=parts(svg).slice(0,90), list=[];
    ps.forEach(function(p){var len=0; try{len=p.getTotalLength()}catch(e){} if(len<30)return; list.push({p:p,len:len})});
    if(!list.length)return;
    list.forEach(function(o){o.p.style.strokeDasharray=o.len+' '+o.len; o.p.style.strokeDashoffset=String(o.len); lines.pending.push(o.p)});
    svg._nx=list;
    if(r.top<vh*0.92&&r.bottom>0)run(svg); else lines.io.observe(svg);
  });
}

/* ---------- 7. figures you can read at a glance (v132) ---------- */
/* a percentage tile carries a dial filled to that percentage */
function dials(){
  $$('.pg-facts>div').forEach(function(d){
    if(d.querySelector('.nx-dial'))return;
    var b=d.querySelector('b'); if(!b)return;
    var m=/^\s*(\d+(?:\.\d+)?)%\s*$/.exec(b.textContent||''); if(!m)return;      /* masked figures have no number: no dial */
    var p=Math.max(0,Math.min(100,parseFloat(m[1]))), ic=d.querySelector('.dmi-fact');
    var svg='<svg class="nx-dial wait" viewBox="0 0 44 44" aria-hidden="true" style="--p:'+Math.max(p,1.5).toFixed(1)+'"><circle class="tr" cx="22" cy="22" r="18"/><circle class="ar" cx="22" cy="22" r="18" pathLength="100"/></svg>';
    if(ic)ic.outerHTML=svg; else{d.insertAdjacentHTML('afterbegin',svg); d.style.display='grid'}
  });
  var ds=$$('.nx-dial.wait'); if(!ds.length)return;
  if(calm||!('IntersectionObserver' in window)){ds.forEach(function(x){x.classList.remove('wait')});return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);setTimeout(function(){e.target.classList.remove('wait')},120)}})});
  ds.forEach(function(x){io.observe(x)});
}
/* "For which course" is parts of one whole: one bar split by course, each row below in its colour */
var COURSE_C=[[/^starter/i,'#5f8ff0'],[/^main/i,'#ef7d4a'],[/^side/i,'#35c08e'],[/^dessert/i,'#ea86b0'],[/^soft/i,'#edb23a'],[/^alcohol|^drink/i,'#a895f5'],[/hidden|next stop/i,'#9aa3c4']];
function mixes(){
  $$('main .card').forEach(function(card){
    var h=card.querySelector('h2'), ol=card.querySelector('ol.pg-bars');
    if(!h||!ol||ol.classList.contains('nx-mixed')||!/^\s*for which course/i.test(h.textContent||''))return;
    var rows=$$('li',ol).map(function(li){var l=li.querySelector('.l'), v=li.querySelector('.v'), n=v?parseFloat(v.textContent):NaN, c=null;
      COURSE_C.forEach(function(k){if(!c&&l&&k[0].test(l.textContent.trim()))c=k[1]}); return {li:li,l:l?l.textContent.trim():'',n:n,c:c}});
    if(rows.length<2||rows.some(function(r){return isNaN(r.n)||!r.c}))return;
    var sum=rows.reduce(function(a,r){return a+r.n},0); if(sum<97||sum>103)return;       /* only when the rows really are the whole */
    var bar=doc.createElement('div'); bar.className='nx-mix'; bar.setAttribute('role','img');
    bar.setAttribute('aria-label',rows.map(function(r){return r.l+' '+r.n+'%'}).join(', '));
    bar.innerHTML=rows.map(function(r,i){return '<span style="flex:'+r.n+' 0 0;background:'+r.c+';animation-delay:'+(i*0.07)+'s" title="'+r.l+': '+r.n+'%">'+(r.n>=14?Math.round(r.n)+'%':'')+'</span>'}).join('');
    rows.forEach(function(r){r.li.style.setProperty('--mc',r.c)});
    ol.classList.add('nx-mixed'); ol.parentNode.insertBefore(bar,ol);
  });
}

/* ---------- 8. infographic blocks (v133): less to read, more to see and touch ---------- */
var PHONE=window.matchMedia?matchMedia('(max-width:760px)'):{matches:false};
/* a row of cards becomes a swipe deck on phones, with a place marker; desktop keeps its grid */
function deck(el,opts){
  if(!el||el.classList.contains('nx-deck')||el.children.length<2)return;
  opts=opts||{};
  var wrap=el.closest('.wrap,.iv-wrap')||el.parentNode, pad=wrap?parseFloat(getComputedStyle(wrap).paddingLeft)||20:20;
  el.classList.add('nx-deck'); el.style.setProperty('--nx-pad',pad+'px'); if(opts.card)el.style.setProperty('--nx-card',opts.card);
  el.setAttribute('data-nx-one','');
  var kids=$$(':scope>*',el), dots=doc.createElement('div'); dots.className='nx-dots'; dots.setAttribute('role','group'); dots.setAttribute('aria-label',opts.label||'Cards');
  dots.innerHTML=kids.map(function(_,i){return '<button type="button" aria-label="Card '+(i+1)+' of '+kids.length+'"'+(i?'':' aria-current="true"')+'></button>'}).join('')+
    '<span class="nx-count" aria-hidden="true">1 / '+kids.length+'</span>';
  var host=opts.after||el; host.parentNode.insertBefore(dots,host.nextSibling);
  var btns=$$('button',dots), count=$('.nx-count',dots), cur=0, t=0;
  function mark(i){if(i===cur)return;cur=i;btns.forEach(function(b,j){if(j===i)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')});count.textContent=(i+1)+' / '+kids.length}
  el.addEventListener('scroll',function(){
    if(t)return; t=requestAnimationFrame(function(){t=0;
      var x=el.scrollLeft+pad, best=0, d=1e9;
      kids.forEach(function(k,i){var dd=Math.abs(k.offsetLeft-x); if(dd<d){d=dd;best=i}});
      if(el.scrollLeft+el.clientWidth>=el.scrollWidth-4)best=kids.length-1;
      mark(best)})},{passive:true});
  btns.forEach(function(b,i){b.addEventListener('click',function(){el.scrollTo({left:kids[i].offsetLeft-pad,behavior:calm?'auto':'smooth'})})});
}
/* blocks that are alternatives to each other show one at a time on phones, behind a row of tabs */
function tabset(el,labelOf,name){
  if(!el||el.classList.contains('nx-tabbed'))return;
  var kids=$$(':scope>*',el); if(kids.length<2)return;
  var labs=kids.map(labelOf); if(labs.some(function(l){return !l}))return;
  var seg=doc.createElement('div'); seg.className='nx-seg'; seg.setAttribute('role','tablist'); seg.setAttribute('aria-label',name);
  seg.innerHTML=labs.map(function(l,i){return '<button type="button" role="tab" aria-selected="'+(i?'false':'true')+'">'+l+'</button>'}).join('');
  el.parentNode.insertBefore(seg,el); el.classList.add('nx-tabbed'); el.setAttribute('data-nx-one','');
  kids.forEach(function(k,i){k.setAttribute('data-nx-tab','');if(!i)k.classList.add('nx-on')});
  $$('button',seg).forEach(function(b,i){b.addEventListener('click',function(){
    $$('button',seg).forEach(function(x,j){x.setAttribute('aria-selected',j===i?'true':'false')});
    kids.forEach(function(k,j){k.classList.toggle('nx-on',j===i)});
    /* the bars in the newly shown card draw again */
    $$('.nx-draw',kids[i]).forEach(function(x){x.classList.remove('nx-draw');void x.offsetWidth;x.classList.add('nx-draw')});
    bars(kids[i]);
  })});
}
/* the long explanation waits behind one tap, so the chart and the action lead */
function tuck(card,label){
  if(card.querySelector(':scope>details.nx-more'))return;
  var ps=$$(':scope>p',card).filter(function(p){return !p.className&&(p.textContent||'').length>140}); if(!ps.length)return;
  var d=doc.createElement('details'); d.className='nx-more'; d.innerHTML='<summary>'+label+'</summary>';
  ps[0].parentNode.insertBefore(d,ps[0]); ps.forEach(function(p){d.appendChild(p)});
}
/* long paragraphs on chart pages show their first lines; the rest opens in place */
function fold(){
  var path=location.pathname.replace(/\.html$/,'');
  if(!(path==='/'||/^\/(analysis|trends|city|area|venue|quarterly)(\/|$)/.test(path)||/^\/(cities|eat|findings|forecasts|rankings|trends)$/.test(path)))return;
  var min=PHONE.matches?250:520, lines=PHONE.matches?3:4;
  $$('main p.iv-sub, main .card>p:not([class]), main .an-chap p:not([class]), main .ct-fact, main section>.wrap>p:not([class])').forEach(function(p){
    if(p.classList.contains('nx-clamp')||p._nxF||p.closest('details,figure,blockquote,.pg-hero,.iv-hero,.hf-card'))return;
    if((p.textContent||'').length<min)return; p._nxF=1;
    p.classList.add('nx-clamp'); p.style.setProperty('--nx-lines',lines);
    if(p.scrollHeight<=p.clientHeight+4){p.classList.remove('nx-clamp');return}       /* it already fits */
    var b=doc.createElement('button'); b.type='button'; b.className='nx-more-b'; b.setAttribute('aria-expanded','false'); b.textContent='Read more';
    b.addEventListener('click',function(){var open=p.classList.toggle('nx-clamp')===false; b.setAttribute('aria-expanded',open?'true':'false'); b.textContent=open?'Show less':'Read more'});
    p.parentNode.insertBefore(b,p.nextSibling);
  });
}
function infographics(){
  /* home page */
  $$('.hf-card').forEach(function(c){tuck(c,'The detail behind this')});
  $$('.hf-grid').forEach(function(g){deck(g,{label:'Findings this quarter',card:'88%'})});
  var qs=$('.an-qs'); if(qs)qs.classList.add('nx-tiles');
  var hw=$('.hw-steps'); if(hw){hw.classList.add('nx-flow'); deck(hw,{label:'How Dream Menu works',card:'82%'})}
  var hq=$('.hq-grid'); if(hq)deck(hq,{label:'What the answers sound like',card:'86%'});
  var cg=$('#courses .cgrid'); if(cg)tabset(cg,function(k){var e=k.querySelector('header .eyebrow');return e?e.textContent.trim():''},'Course');
  var hp=$('.hp-grid'); if(hp)tabset(hp,function(k){var e=k.querySelector('h3');return e?e.textContent.trim():''},'Two ways in');
  /* city and area pages: the guest menu cards and quotes move sideways on phones instead of stacking */
  $$('main .pg-quotes').forEach(function(q){if(q.children.length>=3)deck(q,{label:'What guests said',card:'84%'})});
  $$('main .hb-grid.hb-3').forEach(function(g){if(g.children.length>=3&&g.offsetHeight>700)deck(g,{label:'Ways in',card:'80%'})});
  /* city and area guides: case studies and lists of findings become cards to swipe through on phones */
  $$('main .r26-cases').forEach(function(c){deck(c,{label:'Case studies',card:'86%'})});
  $$('main .card>ul, main .card>ol').forEach(function(l){
    if(l.className&&!/r26-ol/.test(l.className))return;
    var li=$$(':scope>li',l); if(li.length<4||li.length>12||l.querySelector('ul,ol'))return;
    var len=li.reduce(function(a,x){return a+(x.textContent||'').length},0)/li.length; if(len<90)return;
    l.classList.add('nx-points'); deck(l,{label:'Findings',card:'84%'});
  });
  /* long reference tables in the guides are already cards on phones (dm-fresh.js stacks them): lay those cards side by side */
  window.addEventListener('load',function(){setTimeout(function(){
    if(!PHONE.matches)return;
    $$('main table.tstack.r26-t').forEach(function(t){var tb=t.tBodies[0]; if(tb&&tb.rows.length>=3&&!t.closest('details'))deck(tb,{label:'Rows',card:'84%',after:t.closest('.tablewrap')||t})});
  },500)});
  fold();
  /* the playbook note under a chart shows two lines; a tap opens it */
  doc.addEventListener('click',function(e){var p=e.target.closest&&e.target.closest('.dmv-lens'); if(p&&!e.target.closest('a'))p.classList.toggle('nx-open')});
  window.addEventListener('beforeprint',function(){$$('details.nx-more').forEach(function(d){d._nxO=d.open;d.open=true})});
  window.addEventListener('afterprint',function(){$$('details.nx-more').forEach(function(d){d.open=!!d._nxO})});
}

/* ---------- 9. scroll choreography that every phone can run (v133) ---------- */
/* Blocks below the fold wait, then arrive as they come into view; groups of cards arrive one after another.
   IntersectionObserver, not scroll-timeline CSS, so older iPhones get it too. Nothing above the fold is touched,
   zero-height blocks are never hidden (they would never report in), and print and reduced motion skip it all. */
var rio=null, rseen=(typeof WeakSet!=='undefined')?new WeakSet():null;
function rshow(el){
  if(!el.classList.contains('nx-pre'))return;
  el.classList.add('nx-in'); el.classList.remove('nx-pre');
  setTimeout(function(){el.classList.remove('nx-in','nx-side'); el.style.removeProperty('--d')},1500);
  $$('.nx-num',el).concat(el.classList.contains('nx-num')?[el]:[]).forEach(countUp);
}
function reveal(){
  if(calm||!rseen||!('IntersectionObserver' in window))return;
  if(!rio){
    rio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){rio.unobserve(e.target);rshow(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
    window.addEventListener('beforeprint',function(){$$('.nx-pre').forEach(function(x){x.classList.remove('nx-pre')})});
    doc.addEventListener('focusin',function(e){var p=e.target.closest&&e.target.closest('.nx-pre');if(p)rshow(p)});
    window.addEventListener('hashchange',function(){setTimeout(function(){$$('.nx-pre').forEach(function(x){var r=x.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0)rshow(x)})},60)});
    /* belt and braces: a block the observer cannot see (clipped by a scrolling parent, say) still appears once the
       page has scrolled to it or past it */
    var rt=0; window.addEventListener('scroll',function(){ if(rt)return; rt=setTimeout(function(){rt=0;
      $$('.nx-pre').forEach(function(x){if(x.getBoundingClientRect().top<window.innerHeight*0.9)rshow(x)})},350)},{passive:true});
  }
  var vh=window.innerHeight;
  function take(el,i,side){
    if(rseen.has(el))return; rseen.add(el);
    if(el.matches('script,style,template,[hidden],.dm-fresh,.nx-dots,.nx-seg,nav,.subnav'))return;
    var r=el.getBoundingClientRect(); if(r.height<8||r.width<8||r.top<vh*0.92)return;
    var pos=getComputedStyle(el).position; if(pos==='sticky'||pos==='fixed')return;
    if(i)el.style.setProperty('--d',Math.min(i,6)*0.07+'s');
    if(side)el.classList.add('nx-side');
    el.classList.add('nx-pre'); rio.observe(el);
  }
  $$('main section').forEach(function(sec){
    if(sec.matches('.pg-hero,.h-hero,.iv-hero,.navyband,.hero,.h-stats'))return;
    var box=$(':scope>.wrap, :scope>.iv-wrap',sec)||sec;
    $$(':scope>*',box).forEach(function(el){
      var kids=el.children, n=kids.length;
      var group=!el.hasAttribute('data-nx-one')&&n>=2&&n<=24&&/(^|[\s-])(grid|qs|steps|quotes|facts|areas|own|menu|lists|kpis|cards)(\s|$|-)/.test(el.className||'')&&el.offsetHeight>160;
      if(group){for(var i=0;i<n;i++)take(kids[i],i%4,false)}
      else take(el,0,false);
      if(/^H[23]$/.test(el.tagName))el.classList.add('nx-rule');
      else{var h=el.matches('.h-head')?$('h2',el):null; if(h)h.classList.add('nx-rule')}
    });
  });
}
/* a whole number or a percentage counts up to its figure once, then shows exactly what was written */
function countUp(el){
  if(el._nxC||calm)return; el._nxC=1;
  var txt=el.textContent, m=/^(\s*)(\d{1,3}(?:,\d{3})*|\d+)(\.\d+)?(%?)(\s*)$/.exec(txt); if(!m)return;      /* masked figures carry no number */
  var end=parseFloat((m[2]+(m[3]||'')).replace(/,/g,'')), dec=m[3]?m[3].length-1:0, t0=0, dur=600;       /* short, so a figure is never on screen half-counted for long */
  if(!(end>0))return; el.classList.add('nx-count-up');
  function fmt(v){var s=v.toFixed(dec); if(m[2].indexOf(',')>0)s=s.replace(/\B(?=(\d{3})+(?!\d))/g,','); return m[1]+s+m[4]+m[5]}
  function step(t){if(!t0)t0=t; var k=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-k,4); if(k<1){el.textContent=fmt(end*e);requestAnimationFrame(step)}else el.textContent=txt}
  requestAnimationFrame(step);
}
function counters(){
  if(calm||!('IntersectionObserver' in window))return;
  var els=$$('.h-stats b, .pg-facts b, .facts b, .cs-kpi b, .hv-row>b, .ivb-tile b, .ivb-col b').filter(function(b){return !b._nxC&&!b.children.length&&/^\s*[\d,]+(\.\d+)?%?\s*$/.test(b.textContent||'')});
  if(!els.length)return;
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);countUp(e.target)}})},{threshold:0.6});
  els.forEach(function(b){io.observe(b)});
}
/* heat maps: cells arrive as a wave from the top left corner, each time the chart is drawn */
function heat(){
  $$('.heat').forEach(function(h){
    var cells=$$('.hc',h); if(!cells.length||cells[0].style.getPropertyValue('--w'))return;
    var cols=0; cells.forEach(function(c){if(c.getAttribute('data-r')==='0')cols++}); cols=cols||1;
    cells.forEach(function(c,i){c.style.setProperty('--w',Math.min(40,(+c.getAttribute('data-r')||0)+(i%cols)))});
    if(h._nxH)return; h._nxH=1;
    if(!('IntersectionObserver' in window)){h.classList.add('nx-live');return}
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.disconnect();h.classList.add('nx-live')}})},{threshold:0.05});
    io.observe(h);
  });
}

/* ---------- 10. straight to the right part of a page (v133) ---------- */
/* The site's own "On this page" strip (nav.js) lists the main sections across the top. Its label becomes a button
   that opens the full list of the page: every section and chart, numbered, searchable past eight, with where you
   are marked. One control, in one place: v133 first shipped a floating pill and a rail of dots as well, which
   doubled the strip and sat on top of content, so both were removed the same evening. */
function jump(){
  var main=$('main'), strip=$('nav.jump.onpage'); if(!main||!strip||$('.nx-idx'))return;
  var items=[], used={};
  function add(h,target,lvl){
    if(!h||!target||target.offsetParent===null)return;
    var t=(h.getAttribute('data-short')||h.textContent||'').replace(/\s+/g,' ').trim(); if(!t||t.length<3)return;
    if(t.length>58)t=t.slice(0,56).replace(/\s+\S*$/,'')+'…';
    if(used[t])return; used[t]=1;
    if(!target.id)target.id='nx-s'+(items.length+1);
    target.setAttribute('data-nx-j','');
    items.push({t:t,el:target,l:lvl});
  }
  var firstIn=(typeof WeakSet!=='undefined')?new WeakSet():null, any1=false;
  $$('h2, .dmv-card .dmv-head h3, h3.iv-h3, h3.hb-h3',main).forEach(function(h){
    if(h.closest('.pg-hero,.h-hero,.iv-hero,.navyband,.hero,.h-stats,details,aside,.nx-sheet,[hidden]'))return;
    var sec=h.closest('section')||main, card=h.closest('.card,.dmv-card,article');
    if(h.tagName==='H2'){
      var target=card||h;
      if(!card&&firstIn&&sec!==main&&!firstIn.has(sec)){firstIn.add(sec);target=sec}
      add(h,target,1); any1=true;
    }else add(h,card||h,any1?2:1);
  });
  if(items.length<3||doc.documentElement.scrollHeight<window.innerHeight*2.2)return;
  var top=$('header.top'), sub=$('nav.subnav'), off=(top?top.offsetHeight:0)+((sub&&getComputedStyle(sub).position==='sticky')?sub.offsetHeight:0)+12;
  root.style.setProperty('--nx-top',off+'px');
  function goTo(i){var it=items[i]; if(!it)return; var p=it.el.closest('.nx-pre'); if(p)rshow(p); it.el.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'}); try{history.replaceState(null,'','#'+it.el.id)}catch(e){}}
  /* where am I */
  var cur=-1, sheetB=[];
  function mark(i){ if(i===cur)return; cur=i; sheetB.forEach(function(b,j){if(j===i)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')}) }
  var tick=0;
  function spy(){ if(tick)return; tick=requestAnimationFrame(function(){tick=0;
    var y=off+window.innerHeight*0.25, best=-1;
    var bt=-1e9;
    for(var i=0;i<items.length;i++){var r=items[i].el.getBoundingClientRect(); if(r.top<=y&&r.height>0&&r.top>bt+4){best=i;bt=r.top}}       /* cards side by side: the first one counts */
    mark(best) }) }
  /* the button lives in the "On this page" strip the site already has; it opens the full list */
  var pill=doc.createElement('button'); pill.type='button'; pill.className='nx-idx'; pill.setAttribute('aria-haspopup','dialog'); pill.setAttribute('aria-expanded','false');
  pill.innerHTML='<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h10M4 18h13"/></svg><span>On this page</span><i aria-hidden="true">'+items.length+'</i>';
  var sbg=getComputedStyle(strip).backgroundColor; if(sbg&&sbg!=='rgba(0, 0, 0, 0)'&&sbg!=='transparent')pill.style.setProperty('--nx-strip',sbg);
  var lab=$('.onpage-l',strip); if(lab){lab.parentNode.replaceChild(pill,lab)} else {var w=$('.wrap',strip)||strip; w.insertBefore(pill,w.firstChild)}
  var sheet=doc.createElement('div'); sheet.className='nx-sheet'; sheet.hidden=true; sheet.setAttribute('role','dialog'); sheet.setAttribute('aria-modal','true'); sheet.setAttribute('aria-label','Jump to a part of this page');
  sheet.innerHTML='<div class="nx-sheet-in"><div class="nx-sheet-h"><strong>On this page</strong><button type="button" class="nx-sheet-x" aria-label="Close">Close</button></div>'+
    (items.length>8?'<input class="nx-sheet-f" type="search" placeholder="Find a section" aria-label="Find a section" autocomplete="off">':'')+
    '<ol class="nx-sheet-l">'+items.map(function(it,i){return '<li class="l'+it.l+'"><button type="button" data-i="'+i+'"><i aria-hidden="true">'+(i+1)+'</i><span>'+it.t.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span></button></li>'}).join('')+'</ol>'+
    '<p class="nx-sheet-n"><a href="#top-of-page" data-top>Back to the top</a></p></div>';
  doc.body.appendChild(sheet);
  sheetB=$$('.nx-sheet-l button',sheet);
  var box=$('.nx-sheet-in',sheet);
  function open(){
    if(!PHONE.matches){var r=pill.getBoundingClientRect(); box.style.left=Math.max(12,Math.min(r.left,window.innerWidth-452))+'px'; box.style.top=(r.bottom+10)+'px'; box.style.maxHeight=Math.max(240,window.innerHeight-r.bottom-34)+'px'}
    else{box.style.left='';box.style.top='';box.style.maxHeight=''}
    sheet.hidden=false; pill.setAttribute('aria-expanded','true'); spy();
    requestAnimationFrame(function(){sheet.classList.add('in'); var c=sheetB[Math.max(0,cur)]; if(c){c.scrollIntoView({block:'center'}); if(!PHONE.matches)c.focus()}})}
  function close(back){sheet.classList.remove('in'); pill.setAttribute('aria-expanded','false'); setTimeout(function(){sheet.hidden=true},calm?0:260); if(back)pill.focus()}
  pill.addEventListener('click',function(){sheet.hidden?open():close(true)});
  sheet.addEventListener('click',function(e){
    var b=e.target.closest('button[data-i]');
    if(b){close(false); goTo(+b.getAttribute('data-i')); return}
    if(e.target.closest('[data-top]')){e.preventDefault(); close(false); window.scrollTo({top:0,behavior:calm?'auto':'smooth'}); return}
    if(e.target===sheet||e.target.closest('.nx-sheet-x'))close(true);
  });
  doc.addEventListener('keydown',function(e){if(e.key==='Escape'&&!sheet.hidden)close(true)});
  var f=$('.nx-sheet-f',sheet);
  if(f)f.addEventListener('input',function(){var q=f.value.trim().toLowerCase(); sheetB.forEach(function(b,i){b.parentNode.hidden=!!q&&items[i].t.toLowerCase().indexOf(q)<0})});
  window.addEventListener('scroll',spy,{passive:true}); spy();
}
/* long lists of links show their first rows; the rest opens in place, and a long list can be searched */
function tame(){
  $$('main ul, main ol').forEach(function(l){
    if(l._nxT||l.closest('nav,details,figure,.nx-sheet,.nx-deck,.hw-steps,.mnav,.leaflet-container,[data-nx-keep]')||l.classList.contains('nx-deck')||l.classList.contains('nx-points'))return;
    var li=$$(':scope>li',l), n=li.length; if(n<14)return;
    if(l.offsetParent===null||l.offsetHeight<520)return;                       /* already compact (chips, columns) */
    l._nxT=1;
    var keep=l.matches('.pg-bars,.hb,.rk')?10:8;
    l.classList.add('nx-cut'); li.forEach(function(x,i){if(i>=keep)x.classList.add('nx-over')});
    var bar=doc.createElement('div'); bar.className='nx-cut-bar';
    var b=doc.createElement('button'); b.type='button'; b.className='nx-more-b'; b.setAttribute('aria-expanded','false'); b.textContent='Show all '+n;
    b.addEventListener('click',function(){var open=l.classList.toggle('nx-cut')===false; b.setAttribute('aria-expanded',open?'true':'false'); b.textContent=open?'Show fewer':'Show all '+n; if(open)bars(l)});
    if(n>=24){
      var f=doc.createElement('input'); f.type='search'; f.className='nx-find'; f.placeholder='Find in these '+n; f.setAttribute('aria-label','Find in this list of '+n); f.autocomplete='off';
      f.addEventListener('input',function(){var q=f.value.trim().toLowerCase(); l.classList.toggle('nx-finding',!!q);
        li.forEach(function(x){x.classList.toggle('nx-miss',!!q&&(x.textContent||'').toLowerCase().indexOf(q)<0)}); if(q)bars(l)});
      bar.appendChild(f);
    }
    bar.appendChild(b); l.parentNode.insertBefore(bar,l.nextSibling);
  });
}

/* v135 State of the Menu as chapters: each chapter keeps its headline, its lede and its key chart; the rest opens in
   place. Collapsed parts keep their width (height 0, not display none) so charts drawn by script still measure right.
   A link or address that points inside a closed chapter opens it. Print opens everything. */
var chMade=[], chUI=0;
function chapters(){
  var main=$('main'); if(!main)return;
  var path=location.pathname.replace(/\.html$/,'').replace(/^\/open/,'');
  if(path!=='/quarterly'&&!main.hasAttribute('data-nx-chapters'))return;
  var SKIP={summary:1,next:1,signup:1,'partner-part':1,evidence:1,terms:1}, made=chMade, before=made.length;
  $$('section[id]',main).forEach(function(sec0){
    if(SKIP[sec0.id]||sec0._nxC)return;
    /* part one keeps its headings on the section; the partner part wraps them in one inner block */
    var sec=$(':scope>h2',sec0)?sec0:$(':scope>.wrap,:scope>.iv-wrap',sec0); if(!sec)return;
    var h=$(':scope>h2',sec); if(!h)return;
    var kids=$$(':scope>*',sec), fig=kids.filter(function(k){return k.matches('figure.ex')})[0];
    var rest=kids.filter(function(k){return k!==h&&k!==fig&&!k.matches('.cs-kicker,.cs-lede,.iv-eyebrow,.iv-sub,.dm-div')});
    var figs=rest.filter(function(k){return k.matches('figure.ex')}).length;
    var text=rest.reduce(function(n,k){return n+(k.textContent||'').length},0);
    if(!figs&&text<700)return;
    sec0._nxC=1;
    var box=doc.createElement('div'); box.className='nx-ch-more'; box.id='nx-ch-'+sec0.id;
    rest.forEach(function(k){box.appendChild(k)});
    var b=doc.createElement('button'); b.type='button'; b.className='nx-ch-b'; b.setAttribute('aria-controls',box.id);
    var note=figs?figs+' more chart'+(figs>1?'s':''):'the detail';
    function set(open){
      sec.classList.toggle('nx-ch-open',open); b.setAttribute('aria-expanded',open?'true':'false');
      b.innerHTML=open?'Close the chapter':'Read the chapter <small>'+note+'</small>';
      if(open){$$('.nx-pre',box).forEach(rshow); setTimeout(function(){bars(box);lines(box)},60)}
    }
    b.addEventListener('click',function(){
      var open=!sec.classList.contains('nx-ch-open'); set(open);
      if(!open){var r=sec.getBoundingClientRect(); if(r.top<0)window.scrollTo(0,window.pageYOffset+r.top-96)}
    });
    sec.appendChild(b); sec.appendChild(box); set(false); made.push({set:set,box:box,sec:sec});
  });
  if(!made.length||chUI){if(chUI&&made.length>before){var c=$('.nx-ch-all b');if(c)c.textContent=made.length+' chapters.'}return}
  chUI=1;
  function openFor(id){
    if(!id)return; var el; try{el=doc.getElementById(decodeURIComponent(id))}catch(e){}
    if(!el)return;
    made.forEach(function(m){if(m.box.contains(el)&&!m.sec.classList.contains('nx-ch-open')){m.set(true); setTimeout(function(){el.scrollIntoView()},90)}});
  }
  openFor(location.hash.slice(1));
  window.addEventListener('hashchange',function(){openFor(location.hash.slice(1))});
  doc.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="#"]'); if(a)openFor((a.getAttribute('href').split('#')[1]||''))},true);
  window.addEventListener('beforeprint',function(){made.forEach(function(m){m.set(true)})});
  var bar=doc.createElement('div'), all=doc.createElement('button'), st=false; bar.className='nx-ch-all'; all.type='button'; all.className='nx-ch-allb';
  function lab(){all.textContent=st?'Close every chapter':'Open every chapter'; all.setAttribute('aria-pressed',st?'true':'false')}
  all.addEventListener('click',function(){st=!st; made.forEach(function(m){m.set(st)}); lab()}); lab();
  bar.innerHTML='<span><b>'+made.length+' chapters.</b> Each shows its headline and its key chart. Open one for the detail.</span>'; bar.appendChild(all);
  made[0].sec.parentNode.insertBefore(bar,made[0].sec);
  var pr=doc.createElement('div'), pt=0; pr.className='nx-prog'; pr.setAttribute('aria-hidden','true'); pr.innerHTML='<i></i>'; doc.body.appendChild(pr);
  function upd(){pt=0; var hh=doc.documentElement.scrollHeight-window.innerHeight; pr.firstChild.style.transform='scaleX('+(hh>0?Math.min(1,window.pageYOffset/hh):0)+')'}
  window.addEventListener('scroll',function(){if(!pt)pt=requestAnimationFrame(upd)},{passive:true}); upd();
}

/* v138: on report pages the contents list marks the chapter being read */
/* v143: every ranked list on the trends hub draws its own bar. The width comes from the percentage printed in the row,
   so a signed-out page, where the figures are masked, simply shows no bars. */
  function idxBars() {
    document.querySelectorAll('ol.pg-idx').forEach(function (ol) {
      var rows = [], max = 0;
      [].forEach.call(ol.children, function (li) {
        var sp = li.querySelector(':scope > span, :scope > details > summary > span');
        var v = sp ? parseFloat(sp.textContent) : NaN;
        if (sp && /^\s*[\d.]+%\s*$/.test(sp.textContent) && v > 0) { rows.push([li, v]); if (v > max) max = v; }
      });
      if (!max) return;
      rows.forEach(function (r) { r[0].style.setProperty('--w', (r[1] / max * 100).toFixed(1) + '%'); r[0].classList.add('nx-bar'); });
    });
  }
  function tocSpy(){
  var toc=$('.cs-toc'); if(!toc||!('IntersectionObserver' in window))return;
  var links={}, cur=null;
  $$('a[href^="#"]',toc).forEach(function(a){var id=a.getAttribute('href').slice(1), s=doc.getElementById(id); if(s)links[id]={li:a.parentNode,sec:s}});
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){links[e.target.id].on=e.isIntersecting});
    var first=null; for(var id in links){if(links[id].on){first=id;break}}
    if(first&&first!==cur){if(cur)links[cur].li.classList.remove('nx-here'); links[first].li.classList.add('nx-here'); cur=first}
  },{rootMargin:'-18% 0px -62% 0px'});
  for(var id in links)io.observe(links[id].sec);
}

function go(){
  themeSwitch(); dishLinks(); mixes(); dials(); infographics(); bars(); speculate(); atlas(); localAtlas(); story(); spotlight();
  chapters(); tocSpy(); idxBars(); tame(); counters(); heat(); reveal();
  if(doc.readyState==='complete')setTimeout(jump,300); else window.addEventListener('load',function(){setTimeout(jump,700)});
  /* the partner part of State of the Menu is drawn after load: give its sections the same chapter treatment */
  window.addEventListener('load',function(){setTimeout(chapters,900);setTimeout(chapters,3200)});
  setTimeout(function(){lines()},60);
  /* charts and lists drawn after load (rankings, the generator, partner pages) get the same treatment */
  if(!calm&&'MutationObserver' in window){
    var main=$('main'), t=0;
    if(main)new MutationObserver(function(){clearTimeout(t);t=setTimeout(function(){bars();lines();heat()},180)}).observe(main,{childList:true,subtree:true});
  }
}
if(doc.readyState==='loading')doc.addEventListener('DOMContentLoaded',go); else go();
})();
