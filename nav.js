/* Dream Menu site navigation: menus, "I'm a..." audience picker, search, on-page jump bars, Explore page.
   Menu content comes from nav-data.js, which tools/build_nav.py generates. */
(function(){
'use strict';
var D=window.DM_NAV||{aud:[],groups:[],items:[]};
var doc=document, root=doc.documentElement;
var desk={matches:true};   // dropdowns at every width (24 Nov 2026): the sections sit in the top bar on phones too
var hoverable=window.matchMedia('(hover: hover) and (pointer: fine)');
function $(s,c){return (c||doc).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||doc).querySelectorAll(s))}
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){return null}}
var AUD={};D.aud.forEach(function(a){AUD[a.k]=a});
var ITEM={};D.items.forEach(function(i){ITEM[i.id]=i});
var GROUP={};D.groups.forEach(function(g){GROUP[g.k]=g});
var LOCK='<svg class="lock" viewBox="0 0 16 16" width="12" height="12" aria-label="Sign in needed" role="img"><path fill="currentColor" d="M4 7V5a4 4 0 1 1 8 0v2h1v8H3V7h1Zm2 0h4V5a2 2 0 1 0-4 0v2Z"/></svg>';

/* ---------- header menus ---------- */
var nav=$('#mnav'), burger=$('.mburger'), items=$$('.mnav-item'), openItem=null, hoverT=null;
function setOpen(li,on){
  if(!li)return;
  var a=$('.mnav-top',li);
  li.classList.toggle('open',on); a.setAttribute('aria-expanded',on?'true':'false');
  if(on){ if(openItem&&openItem!==li&&desk.matches)setOpen(openItem,false); openItem=li; }
  else if(openItem===li){ openItem=null; }
  root.classList.toggle('menu-open',!!(openItem&&desk.matches));
}
function closeAll(){items.forEach(function(li){setOpen(li,false)})}
items.forEach(function(li){
  var a=$('.mnav-top',li);
  a.addEventListener('click',function(e){
    e.preventDefault();
    setOpen(li,!li.classList.contains('open'));
  });
  a.addEventListener('keydown',function(e){
    if(e.key==='ArrowDown'&&desk.matches){e.preventDefault();setOpen(li,true);var f=$('.mpanel a, .mpanel button[aria-selected="true"]',li);if(f)f.focus();}
  });
  li.addEventListener('mouseenter',function(){if(!desk.matches||!hoverable.matches)return;clearTimeout(hoverT);hoverT=setTimeout(function(){setOpen(li,true)},openItem?0:110)});
  li.addEventListener('mouseleave',function(){if(!desk.matches||!hoverable.matches)return;clearTimeout(hoverT);hoverT=setTimeout(function(){setOpen(li,false)},220)});
});
doc.addEventListener('click',function(e){if(desk.matches&&openItem&&!openItem.contains(e.target))closeAll()});
doc.addEventListener('keydown',function(e){
  if(e.key!=='Escape')return;
  if(openItem){var a=$('.mnav-top',openItem);setOpen(openItem,false);a.focus();}
  else if(nav&&nav.classList.contains('open')){toggleDrawer(false);burger.focus();}
});
doc.addEventListener('focusin',function(e){if(desk.matches&&openItem&&!openItem.contains(e.target))setOpen(openItem,false)});

/* mobile drawer */
function toggleDrawer(on){
  if(!nav)return;
  if(on&&!$('.mdrawer-head',nav)){
    var h=doc.createElement('div');h.className='mdrawer-head';
    h.innerHTML='<b>Menu</b><div><button type="button" class="md-search" aria-label="Search the site"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>Search</button><button type="button" class="md-close">Close <span aria-hidden="true">&times;</span></button></div>';
    nav.insertBefore(h,nav.firstChild);
    $('.md-close',h).addEventListener('click',function(){toggleDrawer(false);burger.focus()});
    $('.md-search',h).addEventListener('click',function(){openSearch()});
  }
  nav.classList.toggle('open',on); burger.setAttribute('aria-expanded',on?'true':'false');
  root.classList.toggle('drawer-open',on);
  if(!on)closeAll(); else {var c=$('.md-close',nav); if(c)c.focus();}
}
if(burger)burger.addEventListener('click',function(){toggleDrawer(!nav.classList.contains('open'))});
desk.addEventListener&&desk.addEventListener('change',function(){toggleDrawer(false);closeAll()});

/* audience tabs */
var tabs=$$('.aud-tabs [role="tab"]');
function pickAud(k,save){
  if(!AUD[k])return;
  tabs.forEach(function(t){var on=t.dataset.aud===k;t.setAttribute('aria-selected',on?'true':'false');t.tabIndex=on?0:-1;var p=doc.getElementById(t.getAttribute('aria-controls'));if(p)p.hidden=!on;});
  if(save){store('dm-aud',k);markAud(k);}
}
function markAud(k){
  var top=$('.mnav-aud .mnav-top span');
  if(top)top.innerHTML=k&&AUD[k]?'For <i>'+esc(AUD[k].sh)+'</i>':'I&rsquo;m a&hellip;';
  $$('.audtile').forEach(function(t){t.classList.toggle('mine',t.dataset.aud===k)});
}
tabs.forEach(function(t,n){
  t.addEventListener('click',function(){pickAud(t.dataset.aud,true)});
  t.addEventListener('mouseenter',function(){if(desk.matches&&hoverable.matches)pickAud(t.dataset.aud,false)});
  t.addEventListener('keydown',function(e){
    var d={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();
    var nx=tabs[(n+d+tabs.length)%tabs.length];nx.focus();pickAud(nx.dataset.aud,false);
  });
});
var saved=store('dm-aud');
if(saved&&AUD[saved]){pickAud(saved,false);markAud(saved);}
$$('.audtile').forEach(function(t){t.addEventListener('click',function(){store('dm-aud',t.dataset.aud)})});

/* ---------- search ---------- */
var dlg=null, results=[], sel=0;
/* dishes (24 Nov 2026): every dish page is searchable and ranks first when its name matches */
var ALIAS={'whisky':'dram scotch','sticky toffee':'stp pud','pudding':'pud','fries':'chips','chips':'fries','prawn':'shrimp prawn','langoustine':'prawn','coca':'coke','irn bru':'irn','champagne':'fizz bubbly','prosecco':'fizz bubbly','spritz':'aperol','ribeye':'steak','fillet':'steak','tartare':'steak','gin':'g&t','margarita':'marg','espresso martini':'pornstar','tiramisu':'tiramisu','ice cream':'gelato','gelato':'ice cream','mac and cheese':'macaroni','focaccia':'bread','burger':'burgers'};
var DISHES=(D.dishes||[]).map(function(x){
  var nt=norm(x.t),extra=[];for(var k in ALIAS)if(nt.indexOf(k)>=0)extra.push(ALIAS[k]);
  return {t:x.t,u:x.u,d:x.d,g:'dish',w:(x.c?x.c+' \u00b7 ':'')+'Dish page',k:(x.c||'')+' dish '+extra.join(' '),dish:true};
});
function itemAud(i){return i.a||[]}
function score(i,toks,aud){
  if(!toks.length)return 0;
  var t=norm(i.t), d=norm(i.d), kw=norm(i.k||''), par=i.p&&ITEM[i.p]?ITEM[i.p].t.toLowerCase():'', g=((GROUP[i.g]||{}).l||'').toLowerCase(), s=0;
  for(var n=0;n<toks.length;n++){
    var w=toks[n], hit=0;
    if(t.indexOf(w)===0)hit=6;else if(t.indexOf(w)>=0)hit=4;
    else if(kw.indexOf(w)>=0)hit=3;else if(d.indexOf(w)>=0)hit=2;else if(par.indexOf(w)>=0||g.indexOf(w)>=0)hit=1;
    if(!hit)return 0; s+=hit;
  }
  if(aud&&itemAud(i).indexOf(aud)>=0)s+=3;   /* who you are sorts results, it never hides them */
  if(i.dish&&norm(i.t).indexOf(toks[0])>=0)s+=4;   /* a dish named in the search comes first */
  return s+(i.s?1:0);
}
function norm(q){return q.toLowerCase().replace(/[\u2018\u2019']/g,'').replace(/-/g,' ')}
function rowHtml(i,n){
  var par=i.w||(i.p&&ITEM[i.p]?ITEM[i.p].t:(GROUP[i.g]||{}).l);
  return '<li role="option" id="sr-'+n+'" aria-selected="'+(n===sel)+'"><a href="'+i.u+'" tabindex="-1"><span class="sr-where">'+esc(par||'')+'</span><b>'+esc(i.t)+(i.lock?' '+LOCK:'')+'</b><span>'+esc(i.d)+'</span></a></li>';
}
function runSearch(){
  var q=norm($('#srQ').value.trim()), aud=$('#srAud').value, list=$('#srList'), head=$('#srHead');
  var toks=q.split(/\s+/).filter(Boolean);
  if(!toks.length){
    var ids=aud&&AUD[aud]?AUD[aud].picks:D.items.filter(function(i){return i.s}).slice(0,8).map(function(i){return i.id});
    results=ids.map(function(id){return ITEM[id]});
    head.textContent=aud&&AUD[aud]?'Start here for '+AUD[aud].p:'Popular on Dream Menu';
  }else{
    results=D.items.concat(DISHES).map(function(i){return [score(i,toks,aud),i]}).filter(function(x){return x[0]>0}).sort(function(a,b){return b[0]-a[0]}).slice(0,12).map(function(x){return x[1]});
    head.textContent=results.length?results.length+(results.length===1?' result':' results')+(aud&&AUD[aud]?', most useful for '+AUD[aud].p+' first':''):'No matches. Try another word, or browse everything below.';
  }
  sel=0; list.innerHTML=results.map(rowHtml).join('');
  $('#srQ').setAttribute('aria-activedescendant',results.length?'sr-0':'');
}
function moveSel(d){
  if(!results.length)return; sel=(sel+d+results.length)%results.length;
  $$('#srList li').forEach(function(li,n){li.setAttribute('aria-selected',n===sel?'true':'false')});
  var li=doc.getElementById('sr-'+sel); if(li){li.scrollIntoView({block:'nearest'});$('#srQ').setAttribute('aria-activedescendant','sr-'+sel);}
}
function buildDialog(){
  dlg=doc.createElement('dialog'); dlg.className='srdlg'; dlg.setAttribute('aria-label','Search Dream Menu');
  var opts='<option value="">Anyone</option>'+D.aud.map(function(a){return '<option value="'+a.k+'">'+esc(a.l)+'</option>'}).join('');
  dlg.innerHTML='<div class="sr-box"><div class="sr-top"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'+
    '<input id="srQ" type="search" placeholder="Search a dish, a tool or a report&hellip;" autocomplete="off" role="combobox" aria-expanded="true" aria-controls="srList" aria-label="Search Dream Menu">'+
    '<button type="button" class="sr-close" aria-label="Close search">Esc</button></div>'+
    '<div class="sr-filter"><label for="srAud">Sort for: I&rsquo;m a&hellip;</label><select id="srAud">'+opts+'</select></div>'+
    '<p class="sr-head" id="srHead" aria-live="polite"></p><ul class="sr-list" id="srList" role="listbox" aria-label="Results"></ul>'+
    '<p class="sr-foot"><a href="/trends">Every dish we track &rarr;</a><span><kbd>&uarr;</kbd><kbd>&darr;</kbd> to move, <kbd>Enter</kbd> to open</span></p></div>';
  doc.body.appendChild(dlg);
  $('#srQ').addEventListener('input',runSearch);
  $('#srAud').addEventListener('change',function(){store('dm-aud',this.value||null);markAud(this.value);if(this.value)pickAud(this.value,false);runSearch();$('#srQ').focus();});
  $('#srQ').addEventListener('keydown',function(e){
    if(e.key==='ArrowDown'){e.preventDefault();moveSel(1)}
    else if(e.key==='ArrowUp'){e.preventDefault();moveSel(-1)}
    else if(e.key==='Enter'&&results[sel]){e.preventDefault();go(results[sel].u)}
    else if(e.key==='Escape'){e.preventDefault();dlg.close()}
  });
  $('.sr-close',dlg).addEventListener('click',function(){dlg.close()});
  dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
  dlg.addEventListener('close',function(){root.classList.remove('search-open')});
  $('#srList').addEventListener('click',function(e){var a=e.target.closest('a');if(a){e.preventDefault();go(a.getAttribute('href'))}});
}
function go(u){if(dlg&&dlg.open)dlg.close();var here=location.pathname.replace(/\.html$/,'')||'/';var p=u.split('#');if((p[0]||'/')===here&&p[1]){location.hash=p[1];}else location.href=u;}
function openSearch(pre){
  if(!dlg)buildDialog();
  closeAll();toggleDrawer(false);
  var a=store('dm-aud');$('#srAud').value=a&&AUD[a]?a:'';
  if(typeof dlg.showModal==='function')dlg.showModal();else dlg.setAttribute('open','');
  root.classList.add('search-open');$('#srQ').value=typeof pre==='string'?pre:'';runSearch();$('#srQ').focus();
  var q=$('#srQ');if(q.value&&q.setSelectionRange)q.setSelectionRange(q.value.length,q.value.length);
}
/* a search box on the page (the home page hero) opens the same search with what was typed */
$$('[data-search-input]').forEach(function(inp){
  function open(){var v=inp.value;inp.value='';inp.blur();openSearch(v)}
  inp.addEventListener('focus',open);inp.addEventListener('input',open);
  var f=inp.closest('form');if(f)f.addEventListener('submit',function(e){e.preventDefault();open()});
});
$$('[data-search]').forEach(function(b){b.addEventListener('click',function(){openSearch('')})});
doc.addEventListener('keydown',function(e){
  var t=e.target, typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'||t.isContentEditable);
  if((e.key==='/'&&!typing)||((e.metaKey||e.ctrlKey)&&(e.key==='k'||e.key==='K'))){e.preventDefault();openSearch();}
});

/* ---------- "On this page" jump bars ---------- */
/* 8 Dec 2026 (Gordon: the scrolling contents is useful for navigation, put it on every desktop page): every page with
   three or more places to jump to gets the sticky bar. Headings without an id get one; chart cards count as places, so
   the analysis pages list their charts, and the bar is rebuilt once charts drawn after load have arrived.
   Pages with their own contents list (the Insight Series and the quarterly side contents) keep that instead. */
window.DM_ONPAGE=function(){
  var main=$('main'); if(!main||$('.cs-toc',main)||$('.anav',main)||$('#map',main)&&!$('h2',main))return;
  var own=$('.jump:not(.onpage)',main);   // a page with its own jump list keeps it, and it now follows the reader too
  if(own){own.classList.add('onpage');own.setAttribute('aria-label','On this page');if(window.DM_ONPAGE_BIND)window.DM_ONPAGE_BIND();return;}
  if($('.jump.onpage:not([data-auto])',main)&&!$('.jump.onpage[data-auto]',main)){if(window.DM_ONPAGE_BIND)window.DM_ONPAGE_BIND();return;}
  var old=$('.jump.onpage',main); if(old&&!old.hasAttribute('data-auto'))return;
  var used={};
  function slug(t){var b=t.toLowerCase().replace(/&[a-z]+;/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,40)||'part',k=b,n=2;while(used[k]||doc.getElementById(k)&&!used[k]&&doc.getElementById(k).getAttribute('data-op')!=='1')k=b+'-'+n++;used[k]=1;return k}
  function label(el){var k=el.querySelector&&el.querySelector('.dmv-kind');var c=el.cloneNode(true);if(c.querySelectorAll)[].forEach.call(c.querySelectorAll('.pv-tag,.ptag,.mv-badge,[class*="badge"],[class*="-tag"],.lock,svg'),function(x){x.remove()});var t=(k?k.textContent.split(':')[0]:(el.getAttribute('data-short')||c.textContent)).replace(/\s+/g,' ').trim();return t.length>44?t.slice(0,42).replace(/\s+\S*$/,'')+'…':t}
  function visible(el){var f=el.closest('[data-foldc]');if(f)return true;   /* a chart folded behind "Show more charts" is still listed; the link opens it */
    return !el.closest('[hidden],.dmv-tip,.mp,.mnav,footer,.jump,dialog,details:not([open])')&&el.getClientRects().length}
  var marks=[];
  $$('h2, h3.iv-h3, .dmv-card[id]',main).forEach(function(el){
    if(!visible(el))return;
    if(el.tagName==='H2'&&el.closest('.dmv-card'))return;
    var host=el;
    if(el.tagName==='H2'){var sec=el.closest('section');if(!el.id&&sec&&sec.id&&$('h2',sec)===el)host=sec;}
    var t=el.classList.contains('dmv-card')?label(el):label(el.tagName==='H2'?el:el);
    if(!t||t.length<2)return;
    if(!host.id){host.id=slug(t);host.setAttribute('data-op','1');}
    if(marks.some(function(m){return m[1]===t})){var kk=el.querySelector&&el.querySelector('.dmv-kind');var tail=kk&&kk.textContent.split(':')[1];if(tail)t=tail.trim().replace(/^./,function(x){return x.toUpperCase()});}
    marks.push([host.id,t,!!el.closest('.iv-pzone')]);
  });
  var seen={};marks=marks.filter(function(m){if(seen[m[0]])return false;seen[m[0]]=1;return true});
  if(marks.length<3){if(old)old.remove();return;}
  var links=marks.slice(0,24).map(function(m){return '<a href="#'+m[0]+'"'+(m[2]?' class="jp-p"':'')+'>'+esc(m[1])+'</a>'}).join('');
  var bar=old||doc.createElement('nav'); bar.className='jump onpage'; bar.setAttribute('aria-label','On this page'); bar.setAttribute('data-auto','1');
  bar.innerHTML='<div class="wrap"><span class="onpage-l">On this page</span>'+links+'</div>';
  if(!old){
    var sub=$('.subnav',main), first=main.firstElementChild;
    while(first&&first.classList.contains('secnav'))first=first.nextElementSibling;
    var after=sub||(first&&(first.tagName==='SECTION'||first.tagName==='HEADER')?first:null);
    if(!after&&first&&first.classList.contains('confidential')){var nx=first.nextElementSibling;after=nx&&nx.tagName==='SECTION'?nx:first;}
    if(after&&after.nextElementSibling&&after.nextElementSibling.classList.contains('h-stats'))after=after.nextElementSibling;
    if(after)after.insertAdjacentElement('afterend',bar);else main.insertAdjacentElement('afterbegin',bar);
  }
  if(window.DM_ONPAGE_BIND)window.DM_ONPAGE_BIND();
};
window.DM_ONPAGE();
window.addEventListener('load',function(){setTimeout(window.DM_ONPAGE,600)});   // charts drawn from data that loads late

/* ---------- Explore page ---------- */
(function(){
  var q=$('#exQ'); if(!q)return;
  var selA=$('#exAud'), cards=$$('.ex-card'), groups=$$('.ex-group'), chips=$('#exChips');
  D.aud.forEach(function(a){var o=doc.createElement('option');o.value=a.k;o.textContent=a.l;selA.appendChild(o)});
  chips.innerHTML=groups.map(function(g){var k=g.dataset.g;return '<a href="#g-'+k+'">'+esc(GROUP[k].l)+' <b data-c="'+k+'"></b></a>'}).join('');
  var prm=new URLSearchParams(location.search);
  var a0=prm.get('for')||store('dm-aud')||''; if(AUD[a0])selA.value=a0;
  q.value=prm.get('q')||'';
  function picks(a){
    var w=$('#exPicksWrap');
    if(!a||!AUD[a]){w.hidden=true;return}
    w.hidden=false; $('#exPicksH').textContent='Start here: the best for '+AUD[a].p;
    $('#exPicks').innerHTML=AUD[a].picks.map(function(id,n){var i=ITEM[id];return '<a class="ex-pick" href="'+i.u+'"><span class="n">'+(n+1)+'</span><b>'+esc(i.t)+(i.lock?' '+LOCK:'')+'</b><span>'+esc(i.d)+'</span><em>'+esc((GROUP[i.g]||{}).l||'')+'</em></a>'}).join('');
  }
  function apply(push){
    var a=selA.value, toks=norm(q.value.trim()).split(/\s+/).filter(Boolean), total=0;
    function ok(el,useSelf){var au=(useSelf?el.dataset.self:el.dataset.aud)||'';var txt=el.dataset.text||'';
      if(a&&(' '+au+' ').indexOf(' '+a+' ')<0)return false;
      for(var i=0;i<toks.length;i++)if(txt.indexOf(toks[i])<0)return false;return true;}
    var filtered=!!(a||toks.length);
    cards.forEach(function(c){
      var any=0;
      $$('.ex-sub li',c).forEach(function(li){var s=!filtered||ok(li,false);li.hidden=!s;if(s)any++;});
      var show=!filtered||ok(c,true)||any>0; c.hidden=!show; if(show)total++;
      $$('.ex-tags span',c).forEach(function(s){s.classList.toggle('on',s.dataset.a===a)});
    });
    groups.forEach(function(g){var n=$$('.ex-card',g).filter(function(c){return !c.hidden}).length;g.hidden=!n;var b=$('[data-c="'+g.dataset.g+'"]',chips);if(b)b.textContent=n;b&&b.parentNode.classList.toggle('none',!n)});
    var em=$('#exEmpty'); em.hidden=total>0;
    if(!total&&a){var other=cards.filter(function(c){var txt=norm(c.textContent);return toks.every(function(w){return txt.indexOf(w)>=0})}).length;
      em.innerHTML='Nothing for '+esc(AUD[a].p)+' matches that. '+(other?'<button type="button" class="linkbtn" id="exAny">Show '+other+' match'+(other>1?'es':'')+' for anyone</button>':'Try a broader word.');
      var b=$('#exAny');if(b)b.addEventListener('click',function(){selA.value='';store('dm-aud',null);markAud('');apply()});}
    else if(!total){em.innerHTML='Nothing matches that yet. Try a broader word, or <a href="mailto:contact.dreammenu@gmail.com">ask us</a>: the answer may be in the data.';}
    $('#exCount').textContent=(a||toks.length)?'Showing '+total+' of '+cards.length+' pages'+(a?' for '+AUD[a].p:'')+(toks.length?' matching “'+q.value.trim()+'”':'')+'.':'All '+cards.length+' pages and their sections.';
    picks(toks.length?'':a);
    if(push!==false){var u=new URLSearchParams();if(a)u.set('for',a);if(q.value.trim())u.set('q',q.value.trim());history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:'')+location.hash);}
  }
  selA.addEventListener('change',function(){store('dm-aud',selA.value||null);markAud(selA.value);if(selA.value)pickAud(selA.value,false);apply()});
  q.addEventListener('input',function(){apply()});
  apply(false);
})();
/* ---------- wayfinding: sticky header, section tracking, breadcrumbs, next step, back to top ---------- */
(function(){
  var path=location.pathname.replace(/\.html$/,'').replace(/\/index$/,'').replace(/\/$/,'')||'/', top=$('header.top'), main=$('main'), isMap=path==='/map';
  if(!top||!main)return;
  // 1. header stays within reach: slides away going down, returns on the way up
  if(!isMap){
    root.classList.add('nav-sticky');
    var setH=function(){root.style.setProperty('--hh',top.offsetHeight+'px')}; setH(); window.addEventListener('resize',setH);
    var ly=window.scrollY, tick=false;
    window.addEventListener('scroll',function(){
      if(tick)return; tick=true;
      requestAnimationFrame(function(){
        var y=window.scrollY, open=$('.mnav-top[aria-expanded="true"]')||root.classList.contains('mnav-open')||doc.body.classList.contains('mnav-open');
        if(y>ly+6&&y>320&&!open)root.classList.add('nav-away'); else if(y<ly-6||y<=320)root.classList.remove('nav-away');
        root.classList.toggle('nav-deep',y>1400);
        ly=y; tick=false;
      });
    },{passive:true});
  }
  // 2. "On this page" follows the reader and marks the current section (re-bound when the bar is rebuilt)
  var _io=null;
  window.DM_ONPAGE_BIND=function(){
    var bar=$('.jump.onpage'); if(!bar)return;
    // 8 Dec 2026: the current item is the last place whose top the reader has scrolled past (works for grids and charts)
    var items=$$('a[href^="#"]',bar).map(function(a){return [a,doc.getElementById(a.getAttribute('href').slice(1))]}).filter(function(x){return x[1]});
    var cur=null, tick=false;
    function pick(){tick=false;var line=innerHeight*0.28,best=null,bt=-1e9;
      items.forEach(function(x){var r=x[1].getBoundingClientRect();if(r.height===0&&r.width===0)return;if(r.top<=line&&r.top>bt){bt=r.top;best=x[0]}});
      if(!best&&items.length)best=null;
      if(best!==cur){if(cur)cur.removeAttribute('aria-current');cur=best;if(best){best.setAttribute('aria-current','true');var w=best.parentNode;if(w.scrollWidth>w.clientWidth)w.scrollTo({left:best.offsetLeft-w.clientWidth/2+best.offsetWidth/2,behavior:'smooth'});}}}
    if(bar._onScroll)removeEventListener('scroll',bar._onScroll);
    bar._onScroll=function(){if(!tick){tick=true;requestAnimationFrame(pick)}};
    addEventListener('scroll',bar._onScroll,{passive:true});pick();
  };
  window.DM_ONPAGE_BIND();
  // 3. breadcrumbs: where this page sits, taken from the menu itself
  var PARENT={area:['For foodies','/map','City guides','/cities'],city:['For foodies','/map','City guides','/cities'],venue:['For foodies','/map','Venue map','/map'],trends:['Analysis','/analysis','Dish trends','/trends'],'case-studies':['Reports','/report','Insight Series','/case-studies'],report:['Reports','/report','Reports and briefings','/report'],quarterly:['Reports','/report','State of the Menu','/quarterly']};
  var seg=path.split('/').filter(Boolean), trail=[], here=null, nextUp=null;
  var title=function(){var h=$('h1',main); return h?h.textContent.replace(/\s+/g,' ').trim():doc.title.split('|')[0].trim()};
  if(seg.length===2&&PARENT[seg[0]]){
    var P=PARENT[seg[0]]; trail=[[P[0],P[1]],[P[2],P[3]]]; here=title(); nextUp={k:'Back to',t:P[2],h:P[3],d:''};
  } else if(seg.length===1){
    var a=$('.mp-p[href="'+path+'"]',top);
    if(a){
      var item=a.closest('.mnav-item'), g=$('.mnav-top',item), all=$$('.mp-p',top), i=all.indexOf(a), n=all[i+1]||all[0];
      if(g.getAttribute('href')!==path)trail=[[g.textContent.trim(),g.getAttribute('href')]];
      else trail=[[g.textContent.trim(),null]];
      here=$('b',a).textContent;
      if(n&&n.getAttribute('href')!==path&&n.getAttribute('href')!=='/')nextUp={k:n.closest('.mnav-item')===item?'Next':'Next: '+$('.mnav-top',n.closest('.mnav-item')).textContent.trim(),t:$('b',n).textContent,h:n.getAttribute('href'),d:($('span',n)||{}).textContent||''};
    } else if($('.mnav-solo a[href="'+path+'"]',top)) here=$('.mnav-solo a[href="'+path+'"]',top).textContent.trim();
    else if(!/^\/(login|logout|404)$/.test(path)){ var it=D.items.filter(function(x){return x.u===path})[0], gr=it&&GROUP[it.g]; if(gr&&gr.u!==path&&gr.u!=='/')trail=[[gr.l,gr.u]]; here=it?it.t:title(); }
  }
  if(here&&seg.length>1&&!isMap&&!$('.crumbs')){   // breadcrumbs only on deep pages (venue, city, dish, report chapter); top pages have the header and one bar
    var c=doc.createElement('nav'); c.className='crumbs'; c.setAttribute('aria-label','Breadcrumb');
    c.innerHTML='<div class="wrap"><a href="/">Home</a>'+trail.map(function(t){return '<i aria-hidden="true">/</i>'+(t[1]?'<a href="'+t[1]+'">'+esc(t[0])+'</a>':'<span>'+esc(t[0])+'</span>')}).join('')+'<i aria-hidden="true">/</i><b aria-current="page">'+esc(here.length>48?here.slice(0,46)+'…':here)+'</b></div>';
    top.insertAdjacentElement('afterend',c);
  }
  // 4. one clear next step at the foot of the page
  var foot=$('footer.foot');
  if(nextUp&&foot&&path!=='/'&&!isMap&&!$('.nextup,.cs-next,.ph-next',main)){
    var nx=doc.createElement('a'); nx.className='nextstep'; nx.href=nextUp.h;
    nx.innerHTML='<div class="wrap"><span>'+esc(nextUp.k)+'</span><b>'+esc(nextUp.t)+'</b>'+(nextUp.d?'<em>'+esc(nextUp.d)+'</em>':'')+'<i aria-hidden="true">&rarr;</i></div>';
    foot.insertAdjacentElement('beforebegin',nx);
  }
  // 5. back to top on long pages
  if(!isMap){
    var up=doc.createElement('button'); up.type='button'; up.className='totop'; up.setAttribute('aria-label','Back to top');
    up.innerHTML='<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M8 13V3M3.5 7.5 8 3l4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    up.onclick=function(){window.scrollTo({top:0,behavior:'smooth'})}; doc.body.appendChild(up);
  }
})();
/* ---------- partner visits: one extra, labelled page view on partner pages, so usage can be reported per partner ---------- */
(function(){
  var m=doc.cookie.match(/(?:^|; )dm_who=([a-z0-9-]+)/); if(!m)return;
  var p=location.pathname.replace(/\.html$/,'');
  if(!/^\/(partner|generator|briefing|insights|analysis|operators|tested-ideas|menu-check|case-studies|quarterly|onepager)/.test(p))return;
  window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};
  try{window.va('pageview',{path:'/_partner/'+m[1]+p,route:'/_partner/'+m[1]})}catch(e){}
})();
/* ---------- partner-only charts on the analysis pages: the words stay open; every chart, its table and its controls
   are removed for signed-out visitors and a grey placeholder with a sign-in link takes their place.
   Signed in = the partner data file loaded (it returns 401 otherwise). Since 28 Nov 2026 there are no open samples:
   every chart is for partners. Charts drawn later (folded sections, filters) are caught by an observer. ---------- */
(function(){
  if(!/^\/analysis(\/|$)/.test(location.pathname.replace(/\.html$/,'')))return;
  var LOCK='<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M4 7V5a4 4 0 1 1 8 0v2h1v8H3V7h1Zm2 0h4V5a2 2 0 1 0-4 0v2Z"/></svg>';
  var CARDS='.dmv-card, .heat-scroll, .bm-card';
  var KEEP=/^(dmv-head|who-s|bm-read|vinfo|dmv-act)$/;
  function gateCard(c){
    if(c.getAttribute('data-gated')||c.closest('#partner')||c.closest('[data-gated]'))return;
    c.setAttribute('data-gated','1');
    var sec=c.closest('section[id]')||c.closest('details[id]'), back=location.pathname.replace(/\.html$/,'')+(sec?'#'+sec.id:'');
    var kept=[].slice.call(c.children).filter(function(x){
      var k=(x.className||'').toString().split(' ')[0];
      return KEEP.test(k)||/^H[2-4]$/.test(x.tagName)||x.tagName==='HEADER';
    });
    var title=c.querySelector('.dmv-head h3,.dmv-head h4,h3,h4,header'), name=title?title.textContent.trim():'Partner chart';
    c.innerHTML='';
    kept.forEach(function(x){
      [].slice.call(x.querySelectorAll('.dmv-tools,button:not(.vi-x),svg:not(.vi-i)')).forEach(function(n){if(!n.closest('summary')&&!n.closest('.pgate-bar'))n.remove()});
      c.appendChild(x);
    });
    var g=doc.createElement('div'); g.className='pgate pgate-chart';
    g.innerHTML='<a class="pgate-bar" href="/login?next='+encodeURIComponent(back)+'">'+LOCK+'<span>Partner chart</span><b>Sign in to see it</b></a><div class="pgate-ghost" aria-hidden="true"><i style="width:92%"></i><i style="width:74%"></i><i style="width:66%"></i><i style="width:51%"></i><i style="width:38%"></i></div>';
    g.querySelector('a').setAttribute('aria-label','Sign in to see the chart: '+name);
    c.appendChild(g);
  }
  function run(){
    if(window.DM_PARTNER)return;
    [].slice.call(doc.querySelectorAll('main '+CARDS.split(', ').join(', main '))).forEach(function(c){
      if(!c.isConnected||(c.parentElement&&c.parentElement.closest('.dmv-card')))return;   // inside a card that is gated whole   // inside a card that is gated whole
      gateCard(c);
    });
  }
  function watch(){
    if(window.DM_PARTNER||!window.MutationObserver)return;
    var t=null, m=doc.querySelector('main');
    if(m)new MutationObserver(function(){clearTimeout(t);t=setTimeout(run,30)}).observe(m,{childList:true,subtree:true});
  }
  // the partner briefing: its sections, words and structure show to everyone; each chart slot gets a greyed placeholder
  var SLOTS={'p-hub-top':'This quarter: clear movers and calls','th-cats':'Category scorecard','th-sell':'Venues to call, range by range','c-opp':'Dish and drink scores','c-matrix':'Momentum matrix','c-forest':'Confidence ranges','th-fan':'The next three quarters','c-seg':'Who wants what','c-ops':'Operator pulse','p-hub-bottom':'Your partnership this term','c-wall':'Trend wall','c-heat':'Dish heat','[data-card="tr-board"]':'Life-cycle board','[data-card="tr-slope"]':'Then and now'};
  var BARS='<i style="width:92%"></i><i style="width:74%"></i><i style="width:66%"></i><i style="width:51%"></i><i style="width:38%"></i>';
  function briefing(){
    if(window.DM_PARTNER)return;
    Object.keys(SLOTS).forEach(function(sel){
      var n=sel.charAt(0)==='['?doc.querySelector(sel):doc.getElementById(sel);
      if(!n||n.querySelector('.pgate'))return;
      var sec=n.closest('section[id]')||n.closest('details[id]'), back=location.pathname.replace(/\.html$/,'')+(sec?'#'+sec.id:'');
      n.innerHTML='<div class="pgate pgate-chart"><a class="pgate-bar" href="/login?next='+encodeURIComponent(back)+'">'+LOCK+'<span>'+esc(SLOTS[sel])+'</span><b>Sign in to see it</b></a><div class="pgate-ghost" aria-hidden="true">'+BARS+'</div></div>';
    });
    // headlines written from partner figures fall back to the section's plain name
    [].slice.call(doc.querySelectorAll('#partner h2.iv-title[data-short]')).forEach(function(h){if(/\d/.test(h.textContent))h.textContent=h.getAttribute('data-short')});
  }
  if(doc.readyState==='loading')doc.addEventListener('DOMContentLoaded',function(){run();briefing();watch()});else{run();briefing();watch()}
})();
/* ---------- sign-in returns you to the page you were on ---------- */
(function(){
  var here=location.pathname.replace(/\.html$/,'')+location.hash;
  if(/^\/(login|logout)/.test(here))return;
  [].slice.call(doc.querySelectorAll('a.signin, a.mnav-all')).forEach(function(a){if(/^\/login/.test(a.getAttribute('href')||''))a.href='/login?next='+encodeURIComponent(here)});
  // 8 Dec 2026: once signed in, the button says so (dm_who is the plain partner label the sign-in sets; never the password)
  var who=doc.cookie.match(/(?:^|; )dm_who=([a-z0-9-]+)/);
  if(who){[].slice.call(doc.querySelectorAll('a.signin, a.mnav-all')).forEach(function(a){if(!/^\/login/.test(a.getAttribute('href')||''))return;
    a.href='/logout';a.classList.add('is-in');a.title='Signed in'+(who[1]==='guest'?' as a guest':'')+'. Select to sign out.';
    a.innerHTML=(a.classList.contains('mnav-all')?'Signed in &middot; sign out':'<span aria-hidden="true">&#10003;</span> Signed in');});}
})();
})();
/* hand-drawn header doodles (tools/build_doodles.py), loaded after the page settles */
(function(){var go=function(){var sc=document.createElement('script');sc.src='/doodles.js?v=20261209';sc.async=true;document.head.appendChild(sc)};if('requestIdleCallback' in window)requestIdleCallback(go,{timeout:1500});else setTimeout(go,400)})();
/* heat maps, grading chips, alignment and sorting for every data table (9 Dec 2026, dm-heat.js) */
(function(){if(!document.querySelector('table'))return;var sc=document.createElement('script');sc.src='/dm-heat.js';sc.async=true;document.head.appendChild(sc)})();
