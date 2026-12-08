/* Dream Menu visuals (28 Nov 2026): one set of line icons across the site, and figures that count up when they
   come into view. Decorates the pages after they load, so every generated page picks it up without a rebuild.
   Icons are drawn for Dream Menu (24px grid, 1.8 stroke, currentColor), so they follow light and dark mode. */
(function(){
'use strict';
var doc=document;
var P={
  talk:'<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
  pin:'<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>',
  shop:'<path d="M4 9h16l-1.5-5h-13z"/><path d="M5 9v11h14V9"/><path d="M10 20v-6h4v6"/><path d="M4 9c0 1.5 1.3 2.5 2.7 2.5S9.3 10.5 9.3 9c0 1.5 1.3 2.5 2.7 2.5s2.7-1 2.7-2.5c0 1.5 1.2 2.5 2.6 2.5S20 10.5 20 9"/>',
  city:'<path d="M3 21h18"/><path d="M5 21V8l5-3v16"/><path d="M10 21V10h9v11"/><path d="M13 13.5h3M13 17h3M7 10v.01M7 13v.01M7 16v.01"/>',
  globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.6 2.6 3.8 5.6 3.8 9S14.6 18.4 12 21c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3Z"/>',
  starter:'<path d="M3 12h18a9 9 0 0 1-18 0Z"/><path d="M9 4c-1 1 1 2 0 3.5M13 4c-1 1 1 2 0 3.5"/>',
  main:'<path d="M3 17h18"/><path d="M5 17a7 7 0 0 1 14 0"/><path d="M12 8V6.5M10.5 6.5h3M2 20h20"/>',
  side:'<path d="M6 10h12l-1.5 10h-9z"/><path d="M8 10 7 4M11 10V3.5M14 10l.5-6M16.5 10l1.5-5"/>',
  dessert:'<path d="M3 13 18 6l3 7z"/><path d="M3 13v6h18v-6"/><path d="M3 16h18"/><circle cx="17.5" cy="4" r="1.3"/>',
  drink:'<path d="M5 4h14l-7 8z"/><path d="M12 12v8M8 20h8"/><path d="M16 4l2-2"/>',
  list:'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>',
  people:'<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.3c3 .2 5.5 2.4 5.5 5.7"/>',
  scale:'<path d="M12 3v18M7 21h10M5 6h14"/><path d="M5 6 2 13a3 3 0 0 0 6 0Z"/><path d="M19 6l-3 7a3 3 0 0 0 6 0Z"/>',
  shield:'<path d="M12 3 4 6v6c0 4.5 3.4 8 8 9 4.6-1 8-4.5 8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
  bulb:'<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3Z"/>',
  target:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
  trend:'<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  map:'<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
  pie:'<path d="M12 3a9 9 0 1 0 9 9h-9z"/><path d="M15 2.5A8 8 0 0 1 21.5 9H15z"/>',
  trophy:'<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H4.5c0 3 1.5 4.5 3.7 4.8M16 6h3.5c0 3-1.5 4.5-3.7 4.8"/><path d="M12 13v4M8.5 21h7M9.5 17h5v4h-5z"/>',
  briefcase:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 12.5h18"/>',
  calendar:'<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  quote:'<path d="M6 17c-1.7 0-3-1.3-3-3V11c0-3 2-5 5-6l.6 1.3C6.8 7.2 6 8.4 6 10h3v7z"/><path d="M15 17c-1.7 0-3-1.3-3-3V11c0-3 2-5 5-6l.6 1.3c-1.8.9-2.6 2.1-2.6 3.7h3v7z"/>',
  check:'<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.7 2.7L16.5 9.5"/>',
  spark:'<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
  book:'<path d="M4 5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2z"/><path d="M4 20a2 2 0 0 0 2 1h13v-3"/><path d="M9 7h6"/>',
  compass:'<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
  coin:'<circle cx="12" cy="12" r="9"/><path d="M14.5 8.5c-.6-.9-1.6-1.3-2.7-1.3-1.6 0-2.8.9-2.8 2.2 0 3 5.6 1.8 5.6 4.9 0 1.4-1.3 2.4-3 2.4-1.2 0-2.3-.5-2.9-1.4M12 5.5v1.7M12 16.8v1.7"/>',
  eye:'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
  rocket:'<path d="M12 15c3.5-2.5 6-6.5 6-11-4.5 0-8.5 2.5-11 6l5 5Z"/><path d="M7 10 4 11l2 3M14 17l-1 3-3-2"/><circle cx="14" cy="8" r="1.3"/>',
  heart:'<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10Z"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  leaf:'<path d="M5 19c0-8 5-14 15-14 0 10-6 15-14 15"/><path d="M5 19 13 11"/>',
  fish:'<path d="M3 12c3-4 7-5.5 11-5 2 .3 4 1.8 5 5-1 3.2-3 4.7-5 5-4 .5-8-1-11-5Z"/><path d="M3 12 1 9v6z"/><circle cx="15.5" cy="11" r=".8"/>',
  chat:'<path d="M4 5h16v11H9l-5 4z"/>'
};
function svg(k,cls){return '<svg class="dmi '+(cls||'')+'" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+P[k]+'</svg>'}
window.DM_ICON=svg;
function $$(s,c){return Array.prototype.slice.call((c||doc).querySelectorAll(s))}
function pick(t,map){t=(t||'').toLowerCase();for(var i=0;i<map.length;i++)if(map[i][0].test(t))return map[i][1];return null}

var COURSE=[[/starter/,'starter'],[/main/,'main'],[/side/,'side'],[/dessert/,'dessert'],[/drink|cocktail|soft|alcohol/,'drink']];
var STAT=[[/interview|guest/,'talk'],[/mention/,'pin'],[/venue|place/,'shop'],[/cit/,'city'],[/countr/,'globe'],[/answer|share|%/,'pie'],[/#|rank|dish$/,'trophy'],[/quarter|updated|data to/,'calendar']];
var TAG=[[/outside|check|benchmark/,'shield'],[/starter/,'starter'],[/\bmains?\b/,'main'],[/\bsides?\b/,'side'],[/dessert/,'dessert'],[/christmas|festive|season/,'calendar'],[/drink/,'drink'],[/menu/,'list'],[/venue/,'shop'],[/who|orders/,'people'],[/debate/,'scale'],[/outside|check|benchmark/,'shield'],[/supplier|sponsor|business/,'briefcase'],[/foodie|eat/,'pin']];
var PAGE={'/analysis/demand':'target','/analysis/change':'trend','/analysis/cities':'map','/analysis/trust':'shield','/quarterly':'briefcase'};

function decorate(){
  // home: the figures band and the dream menu card
  $$('.h-stats .wrap>div').forEach(function(d){var k=pick(d.textContent,STAT);if(k&&!d.querySelector('.dmi'))d.insertAdjacentHTML('afterbegin',svg(k,'dmi-stat'))});
  $$('.h-menu li .c, .ccard header .eyebrow').forEach(function(c){var k=pick(c.textContent,COURSE);if(k&&!c.querySelector('.dmi'))c.insertAdjacentHTML('afterbegin',svg(k,'dmi-inline'))});
  // finding cards and "pick your way in"
  $$('.hf-card .hf-tag').forEach(function(t){var k=pick(t.textContent,TAG);if(k&&!t.parentNode.querySelector('.dmi-badge')){var n=t.parentNode.querySelector('.hf-n');(n||t).insertAdjacentHTML('beforebegin','<span class="dmi-badge">'+svg(k)+'</span>')}});
  // dish, city and venue pages: the fact tiles
  $$('.pg-facts>div').forEach(function(d){var k=pick((d.querySelector('span')||d).textContent+' '+((d.querySelector('b')||{}).textContent||''),STAT);if(k&&!d.querySelector('.dmi'))d.insertAdjacentHTML('afterbegin',svg(k,'dmi-fact'))});
  $$('.pg-hero .eyebrow').forEach(function(e){var k=pick(e.textContent,COURSE);if(k&&!e.querySelector('.dmi'))e.insertAdjacentHTML('afterbegin',svg(k,'dmi-inline'))});
  // findings pages: a mark on the page title and on every "Use it to"
  var path=location.pathname.replace(/\.html$/,''), pk=PAGE[path];
  if(pk)$$('.iv-hero .iv-kick').forEach(function(k){if(!k.querySelector('.dmi'))k.insertAdjacentHTML('afterbegin',svg(pk,'dmi-inline'))});
  $$('.iv-do').forEach(function(d){if(!d.querySelector('.dmi'))d.insertAdjacentHTML('afterbegin',svg('bulb','dmi-do'))});
  $$('.hf-do').forEach(function(d){var b=d.querySelector('b');if(b&&!b.querySelector('.dmi'))b.insertAdjacentHTML('afterbegin',svg('bulb','dmi-inline'))});
}

/* figures count up once, when they first come into view (not for people who ask for reduced motion) */
function countUp(){
  if(!('IntersectionObserver' in window)||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))return;
  var els=$$('.h-stats b, .pg-facts b, .kpis b');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(!e.isIntersecting)return; io.unobserve(e.target);
    var el=e.target, txt=el.textContent, m=txt.match(/^([^0-9]*)([0-9][0-9,]*\.?[0-9]*)(.*)$/);
    if(!m)return;
    var end=parseFloat(m[2].replace(/,/g,'')), dec=(m[2].split('.')[1]||'').length, comma=m[2].indexOf(',')>-1, t0=null, dur=900;
    if(!isFinite(end)||end===0)return;
    function f(v){var s=v.toFixed(dec);if(comma)s=s.replace(/\B(?=(\d{3})+(?!\d))/g,',');return m[1]+s+m[3]}
    function step(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/dur),q=1-Math.pow(1-p,3);el.textContent=f(end*q);if(p<1)requestAnimationFrame(step);else el.textContent=txt}
    requestAnimationFrame(step);
  })},{threshold:.6});
  els.forEach(function(e){io.observe(e)});
}

/* ---------- less text, more to look at (7 Dec 2026) ----------
   Section headings get an icon badge; figures in long paragraphs are picked out; long runs of paragraphs fold after
   the first two behind "Keep reading"; list bullets become ticks; quotes get a quote mark; long pages get a reading
   bar and an estimated reading time; the home, findings, where-to-eat and about pages get a "Did you know?" strip of
   public figures from the press kit (facts-public.js). Nothing here reads partner data. */
var HICON=[[/playbook|lesson|hospitality book/,'book'],[/recommend|what to do|action|next step|use it|how to|ideas?\b|tips?\b/,'bulb'],[/dessert|pudding|tiramisu|sweet/,'dessert'],
  [/drink|cocktail|wine|beer|whisky|soft|bar\b/,'drink'],[/starter/,'starter'],[/side|chips|fries/,'side'],[/\bmains?\b|steak|beef/,'main'],[/seafood|scallop|fish|oyster/,'fish'],
  [/veg|vegan|vegetarian|salad|green/,'leaf'],[/price|cost|£|spend|budget|money|value/,'coin'],[/city|cities|glasgow|edinburgh|neighbourhood|district|market/,'city'],
  [/map|where/,'map'],[/venue|place|restaurant|account|rep sheet/,'shop'],[/rising|falling|trend|move|change|forecast|future|2030|2031/,'trend'],
  [/guest|who|people|foodie|operator|trade|team/,'people'],[/quote|words|said|voice/,'quote'],[/method|source|how we|trust|benchmark|check/,'shield'],
  [/award|best|rank|top/,'trophy'],[/watch|risk|signal/,'eye'],[/new|opening|launch/,'rocket'],[/time|quarter|season|christmas|calendar|when/,'calendar'],
  [/summary|answer|finding|key|headline|in brief|at a glance/,'target'],[/love|favourite|dream/,'heart']];
var SKIPX='header.top,footer,nav,.pgate,.dmv-card,figure.ex,.ex-act,.dmv-act,.pb-lens,table,.cs-toc,.iv-toc,.extn,.mpanel,.h-stats,.pg-facts,.rc-card,.pg-hero,.iv-hero,.cs-cover,.hero,[class*="hero"],details summary';
function inSkip(el){return !!el.closest(SKIPX)}
function headings(){
  $$('main h2').forEach(function(h){
    if(h.querySelector('svg')||inSkip(h)||h.closest('.hf-card'))return;
    var k=pick(h.textContent,HICON); if(!k)return;
    // 8 Dec 2026: the heading is a flex row (icon, then text), so the text goes in one wrapper; otherwise each inline
    // figure or link in it became its own column ("Published research backs ... 23 of 37 topics; 11 ... more are")
    var t=doc.createElement('span'); t.className='dmx-ht'; while(h.firstChild)t.appendChild(h.firstChild); h.appendChild(t);
    h.classList.add('dmx-h'); h.insertAdjacentHTML('afterbegin','<span class="dmx-hi" aria-hidden="true">'+svg(k)+'</span>');
  });
}
var NUMRX=/(£\d[\d,]*(?:\.\d+)?|\b\d{1,3}(?:,\d{3})+\b|\b\d+(?:\.\d+)?%|\b\d+(?:\.\d+)?\s?(?:times|×|pts|points)\b)/g;
function figures(){
  $$('main p').forEach(function(p){
    if(p.getAttribute('data-dmx')||inSkip(p)||p.textContent.length<140||p.closest('.card h2'))return;
    p.setAttribute('data-dmx','1');
    var walker=doc.createTreeWalker(p,NodeFilter.SHOW_TEXT,null), nodes=[], n;
    while((n=walker.nextNode()))if(!n.parentNode.closest('a,b,strong,mark,code'))nodes.push(n);
    var done=0;
    nodes.forEach(function(t){
      if(done>=4)return; var v=t.nodeValue; NUMRX.lastIndex=0; if(!NUMRX.test(v))return; NUMRX.lastIndex=0;
      var f=doc.createDocumentFragment(), last=0, m;
      while((m=NUMRX.exec(v))&&done<4){f.appendChild(doc.createTextNode(v.slice(last,m.index)));var mk=doc.createElement('mark');mk.className='dmx-num';mk.textContent=m[0];f.appendChild(mk);last=m.index+m[0].length;done++}
      f.appendChild(doc.createTextNode(v.slice(last))); t.parentNode.replaceChild(f,t);
    });
  });
}
function fold(){
  var seen=[];
  $$('main p').forEach(function(p){var par=p.parentNode;if(seen.indexOf(par)<0)seen.push(par)});
  seen.forEach(function(box){
    if(inSkip(box)||box.getAttribute('data-fold'))return;
    var ps=[].slice.call(box.children).filter(function(x){return x.tagName==='P'&&!x.className});
    var len=ps.reduce(function(s,x){return s+x.textContent.length},0);
    if(ps.length<5||len<1500)return;
    box.setAttribute('data-fold','1');
    var hide=ps.slice(2); hide.forEach(function(x){x.classList.add('dmx-folded')});
    var b=doc.createElement('button'); b.type='button'; b.className='dmx-more';
    var mins=Math.max(1,Math.round(hide.reduce(function(s,x){return s+x.textContent.split(/\s+/).length},0)/220));
    b.innerHTML=svg('book','dmi-inline')+'Keep reading <span>'+hide.length+' more paragraphs · '+mins+' min</span>';
    b.onclick=function(){hide.forEach(function(x){x.classList.remove('dmx-folded')});b.remove()};
    hide[hide.length-1].insertAdjacentElement('afterend',b);
    if(location.hash){var tgt=doc.getElementById(location.hash.slice(1));if(tgt&&box.contains(tgt))b.onclick()}
  });
}
function lists(){
  $$('main ul').forEach(function(u){
    if(inSkip(u)||u.className||u.closest('.card,.dmx-facts,.ex-recs,.ex-reads,.qr-pb,.op-do,.iv-do,nav'))return;
    var li=[].slice.call(u.children); if(li.length<3||li.length>12)return;
    if(li.some(function(x){return x.textContent.length>260}))return;
    u.classList.add('dmx-ticks');
  });
  $$('main blockquote').forEach(function(q){if(!q.querySelector('.dmx-q')&&!inSkip(q))q.insertAdjacentHTML('afterbegin','<span class="dmx-q" aria-hidden="true">'+svg('quote')+'</span>')});
}
function progress(){
  var m=doc.querySelector('main'); if(!m)return;
  var words=m.textContent.split(/\s+/).length; if(words<1400)return;
  var bar=doc.createElement('div'); bar.className='dmx-prog'; bar.innerHTML='<i></i>'; doc.body.appendChild(bar);
  var i=bar.firstChild;
  function upd(){var h=doc.documentElement, max=h.scrollHeight-h.clientHeight; i.style.width=(max>0?Math.min(100,100*h.scrollTop/max):0)+'%'}
  window.addEventListener('scroll',upd,{passive:true}); upd();
  var h1=doc.querySelector('main h1');
  if(h1&&!/^\/(index)?$/.test(location.pathname.replace(/\.html$/,''))&&!doc.querySelector('.dmx-rt')){var mins=Math.max(1,Math.round(words/230));h1.insertAdjacentHTML('afterend','<p class="dmx-rt">'+svg('clock','dmi-inline')+mins+' min read</p>')}
}
var FACTPAGES=/^\/($|index$|findings$|eat$|about$|how-it-works$|for-business$|cities$|trends$)/;
function facts(){
  var path=location.pathname.replace(/\.html$/,'');
  if(!FACTPAGES.test(path)||doc.querySelector('.dmx-facts'))return;
  var go=function(){
    var F=window.DM_FACTS; if(!F||!F.length)return;
    var KI=[[/soup|starter/,'starter'],[/pasta|main|steak|turkey/,'main'],[/irn|coca|cola|coffee|tea|drink|cocktail/,'drink'],[/pineapple|pizza/,'pie'],[/dessert|pudding|tiramisu/,'dessert'],[/venue|places|hygiene/,'shop'],[/£|cost/,'coin'],[/interview|guest/,'talk']];
    var sec=doc.createElement('section'); sec.className='dmx-facts';
    var items=F.slice(0,12).map(function(f){var k=pick(f.t,KI)||'spark';return '<li><span class="dmx-fi">'+svg(k)+'</span><b>'+f.b+'</b><span>'+f.t+'</span></li>'}).join('');
    sec.innerHTML='<div class="wrap"><div class="dmx-fh"><h2>'+svg('spark','dmi-inline')+'Did you know?</h2><span><button type="button" data-d="-1" aria-label="Previous">&larr;</button><button type="button" data-d="1" aria-label="Next">&rarr;</button></span></div><ul class="dmx-strip">'+items+'</ul><p class="dmx-src">From the <a href="/press">press kit</a>: figures you can quote.</p></div>';
    var main=doc.querySelector('main'), first=main&&[].slice.call(main.children).filter(function(x){return x.tagName==='SECTION'})[0];
    if(!first)return; first.insertAdjacentElement('afterend',sec);
    var strip=sec.querySelector('.dmx-strip');
    sec.querySelectorAll('button[data-d]').forEach(function(b){b.onclick=function(){strip.scrollBy({left:+b.getAttribute('data-d')*strip.clientWidth*0.8,behavior:'smooth'})}});
  };
  if(window.DM_FACTS)go();else{var sc=doc.createElement('script');sc.src='/facts-public.js';sc.onload=go;doc.head.appendChild(sc)}
}
/* ---------- prose to cards (7 Dec 2026) ----------
   Any run of three or more plain paragraphs becomes an "At a glance" grid: one card per paragraph with an icon, the
   paragraph's lead (its bold opening or first sentence) and its first figure in large type. The full text stays one
   click away ("Read it in full"). Paragraphs carrying a button-style link stay visible under the cards. */
var NOCARD=/^\/(privacy|login|logout|take-part|badge|app)(\/|$)/;
function sentence(t){t=t.replace(/\s+/g,' ').trim();var re=/.*?[.!?](?=\s|$)/g,out='',m;while((m=re.exec(t))){out+=m[0];if(out.trim().length>=70)break}
  var x=(out||t).trim();if(x.length>190)x=x.slice(0,180).replace(/\s+\S*$/,'')+'…';return x}
function proseCards(){
  if(NOCARD.test(location.pathname.replace(/\.html$/,'')))return;
  var boxes=[];
  $$('main p').forEach(function(p){var b=p.parentNode;if(boxes.indexOf(b)<0)boxes.push(b)});
  boxes.forEach(function(box){
    if(box.getAttribute('data-cards')||inSkip(box)||box.closest('blockquote,.quote,.dmx-glance,form,.card,li'))return;
    var ps=[].slice.call(box.children).filter(function(x){return x.tagName==='P'&&!x.className&&x.textContent.trim().length>=60});
    if(ps.length<3)return;
    var tot=ps.reduce(function(s,x){return s+x.textContent.length},0); if(tot<600)return;
    var keep=ps.filter(function(x){return x.querySelector('a.cta,a.go,a.btn,button')});
    var use=ps.filter(function(x){return keep.indexOf(x)<0});
    if(use.length<3)return;
    box.setAttribute('data-cards','1');
    var grid=doc.createElement('div'); grid.className='dmx-glance';
    var cards=use.slice(0,6).map(function(p,i){
      var lead=p.querySelector('b,strong'), lt=lead&&p.textContent.trim().indexOf(lead.textContent.trim())===0?lead.textContent.trim().replace(/[.:]$/,''):'';
      var rest=p.textContent.trim(); if(lt)rest=rest.slice(lead.textContent.trim().length).trim();
      var body=sentence(rest);
      NUMRX.lastIndex=0; var num=(body.match(NUMRX)||[])[0], tm=body.match(/from [^;]*? to (£?\d[\d,]*(?:\.\d+)?%?)/); if(tm)num=tm[1].replace(/[.,]$/,'');
      var k=pick(lt+' '+body,HICON)||['spark','bulb','target','eye','trend','people'][i%6];
      var a=p.querySelector('a[href]');
      return '<li><span class="dmx-gi">'+svg(k)+'</span>'+(num?'<b class="dmx-gn">'+num+'</b>':'')+(lt?'<strong>'+lt.replace(/</g,'&lt;')+'</strong>':'')+
        '<span>'+body.replace(/</g,'&lt;')+'</span>'+(a?'<a class="dmx-ga" href="'+a.getAttribute('href')+'">'+a.textContent.replace(/</g,'&lt;').slice(0,40)+' &rarr;</a>':'')+'</li>';
    });
    grid.innerHTML='<p class="dmx-gh">'+svg('target','dmi-inline')+'At a glance</p><ol class="dmx-gl">'+cards.join('')+'</ol>';
    var full=doc.createElement('div'); full.className='dmx-full'; full.hidden=true;
    use[0].parentNode.insertBefore(grid,use[0]);
    grid.insertAdjacentElement('afterend',full);
    use.forEach(function(p){full.appendChild(p)});
    var words=use.reduce(function(s,x){return s+x.textContent.split(/\s+/).length},0);
    var b=doc.createElement('button'); b.type='button'; b.className='dmx-more';
    b.innerHTML=svg('book','dmi-inline')+'Read it in full <span>'+use.length+' paragraphs · '+Math.max(1,Math.round(words/220))+' min</span>';
    b.onclick=function(){var open=full.hidden;full.hidden=!open;b.firstChild.nextSibling.textContent=open?'Show less ':'Read it in full ';if(!open)grid.scrollIntoView({block:'nearest'})};
    full.insertAdjacentElement('afterend',b);
    if(location.hash){var t=doc.getElementById(location.hash.slice(1));if(t&&full.contains(t)){full.hidden=false}}
  });
}

/* single long paragraphs (320+ characters) outside cards: the first sentence becomes a bold takeaway line with an
   icon; the paragraph itself folds behind "Read more" */
function longParas(){
  if(NOCARD.test(location.pathname.replace(/\.html$/,'')))return;
  $$('main p').forEach(function(p){
    if(p.className||p.getAttribute('data-lp')||inSkip(p)||p.closest('.card,.hf-card,.fc-card,.ev-card,.sowhat,.pb-talk,.cs-answer,.vinfo,.rc-card,.dmx-glance,.dmx-full,blockquote,li,form,[class*="hero"],.pb-grid,.ex-act,.dmv-act,.rp-guide'))return;
    var t=p.textContent.replace(/\s+/g,' ').trim(); if(t.length<280)return;
    p.setAttribute('data-lp','1');
    var lead=p.querySelector('b,strong'), lt=lead&&t.indexOf(lead.textContent.trim())===0?lead.textContent.trim():'';
    var first=sentence(lt?t.slice(lt.length).trim():t);
    var k=pick((lt+' '+first),HICON)||'bulb';
    var tk=doc.createElement('div'); tk.className='dmx-take';
    tk.innerHTML='<span class="dmx-ti">'+svg(k)+'</span><p>'+(lt?'<strong>'+lt.replace(/</g,'&lt;')+'</strong> ':'')+first.replace(/</g,'&lt;')+' <button type="button" class="dmx-rm">Read more</button></p>';
    p.parentNode.insertBefore(tk,p); p.hidden=true; p.classList.add('dmx-lp');
    tk.querySelector('button').onclick=function(){var o=p.hidden;p.hidden=!o;this.textContent=o?'Show less':'Read more'};
    if(location.hash){var g=doc.getElementById(location.hash.slice(1));if(g&&p.contains(g))p.hidden=false}
  });
}

function boxes(){
  $$('.sowhat>b, .pb-lens>b, .op-do>b').forEach(function(b){if(!b.querySelector('.dmi'))b.insertAdjacentHTML('afterbegin',svg(b.parentNode.classList.contains('pb-lens')?'book':'bulb','dmi-inline'))});
}
function more(){try{boxes();proseCards();longParas();headings();figures();fold();lists();progress();facts()}catch(e){}}
function run(){decorate();countUp();more()}
if(doc.readyState==='loading')doc.addEventListener('DOMContentLoaded',run);else run();
})();
