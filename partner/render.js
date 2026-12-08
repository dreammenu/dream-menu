/* render.js: fills the partner pages from partner-data.js (24 Oct 2026) */
(function(){
var P=window.DM_PARTNER;if(!P||!P.trends)return;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function $(id){return document.getElementById(id)}
function f1(v){return (Math.round(v*10)/10).toFixed(1)}
function sg(v){return (v>0?'+':'')+f1(v)}
function pct(v){return f1(v)+'%'}
function bars(items,fmt){var top=items.length?items[0][1]:1;return '<ul class="bars">'+items.map(function(x){return '<li><span class="bl">'+esc(x[0])+'</span><span class="bt"><i style="width:'+f1(100*x[1]/top)+'%"></i></span><span class="bv">'+fmt(x[1])+'</span></li>'}).join('')+'</ul>'}
var ORDER=P.order||Object.keys(P.trends),QS=P.trends[ORDER[0]].q,MIN=P.min_n||100;
function spark(share,low){
  var vals=share.filter(function(v){return v!=null}),mx=Math.max.apply(null,vals.concat([0]))||1,d='',pen=false,dots='';
  share.forEach(function(v,i){if(v==null){pen=false;return}var x=f1(4+30.4*i),y=f1(36-32*v/mx);d+=(pen?' L':' M')+x+' '+y;pen=true;
    dots+=low[i]?'<circle cx="'+x+'" cy="'+y+'" r="2.6" fill="none" stroke="currentColor" stroke-width="1.4" opacity=".55"/>':'<circle cx="'+x+'" cy="'+y+'" r="2.6" fill="currentColor"/>'});
  var lab='Share by quarter '+share.map(function(v,i){return QS[i]+' '+(v==null?'no comparable answers':pct(v)+(low[i]?' (few answers)':''))}).join(', ');
  return '<svg class="spark" viewBox="0 0 160 40" role="img" aria-label="'+esc(lab)+'"><path d="'+d.trim()+'" fill="none" stroke="currentColor" stroke-width="2" opacity=".85"/>'+dots+'</svg>'}
function row(x,name,sub,low){return '<tr><td>'+esc(name)+(sub?'<small>'+esc(sub)+'</small>':'')+'</td><td class="sp">'+spark(x.share,low)+'</td><td class="num">'+pct(x.early)+'</td><td class="num">'+pct(x.late)+'</td><td class="num '+(x.sig?(x.move>0?'up':'down'):'')+'">'+sg(x.move)+'</td><td class="num">'+(x.sig?'yes':'no')+'</td></tr>'}
// sub layer (26 Nov 2026): a family dish (steak, chips and fries, curry...) opens into the kinds inside it, each with its own trend
function kinds(T,x){var p=(T.parts||{})[x.c];if(!p||p.length<2)return '';
  return '<tr class="bf-kinds"><td colspan="6"><details><summary>Open: '+p.length+' kinds inside '+esc(x.l.toLowerCase())+'</summary><table><tbody>'+
    p.map(function(y){return row(y,y.l,'',T.low)}).join('')+'</tbody></table></details></td></tr>'}
var HEAD='<thead><tr><th>%s</th><th>By quarter</th><th class="num">Earlier</th><th class="num">Recent</th><th class="num">Move (pts)</th><th class="num">Clear?</th></tr></thead>';
function note(T){var lows=QS.filter(function(q,i){return T.low[i]});
  return '<p class="note">'+T.n.toLocaleString('en-GB')+' answers. Answers per quarter in the trend line: '+QS.map(function(q,i){return q+' '+T.n_q[i]}).join(', ')+'.'+(lows.length?' Hollow points mark quarters with fewer than '+MIN+' answers: read them with care.':'')+(T.note?' '+esc(T.note):'')+'</p>'}
function thin(course){for(var k in P.trends){var T=P.trends[k];if(T.label===course)return T.n_q[0]+T.n_q[1]<MIN||T.n_q[3]+T.n_q[4]+T.n_q[5]<MIN}return false}

// briefing
if($('bf-movers')){
  $('bf-movers').innerHTML='<div class="tablewrap"><table><thead><tr><th>Level</th><th>Course</th><th>Category</th><th class="num">Move (pts)</th><th class="num">p</th></tr></thead><tbody>'+
    P.movers.map(function(m){return '<tr><td>'+esc(m.level)+'</td><td>'+esc(m.course)+(thin(m.course)?'<small>few answers</small>':'')+'</td><td>'+esc(m.l)+'</td><td class="num '+(m.move>0?'up':'down')+'">'+sg(m.move)+'</td><td class="num">'+m.p.toFixed(3)+'</td></tr>'}).join('')+'</tbody></table></div>';
}
if($('bf-courses')){
  $('bf-courses').innerHTML='<div class="grid wide">'+ORDER.map(function(k){var T=P.trends[k];
    return '<div class="card"><h3>'+esc(T.label)+'</h3><div class="tablewrap" style="border:0"><table>'+HEAD.replace('%s','Group')+'<tbody>'+
      T.groups.slice(0,6).map(function(x){return row(x,x.c,'',T.low)}).join('')+'</tbody></table></div>'+
      '<div class="tablewrap" style="border:0;margin-top:10px"><table>'+HEAD.replace('%s','Dish')+'<tbody>'+
      T.cats.slice(0,10).map(function(x){return row(x,x.l,x.g,T.low)+kinds(T,x)}).join('')+'</tbody></table></div>'+note(T)+'</div>'}).join('')+'</div>';
}
if($('bf-groups')){
  $('bf-groups').innerHTML='<div class="grid">'+P.groups.map(function(G){return '<div class="card"><div class="eyebrow">'+esc(G.g)+' · '+G.n+' guests</div><h3 style="margin-top:6px">Top groups</h3>'+bars(G.top_groups,pct)+'<h3 style="margin-top:12px">Top dishes</h3>'+bars(G.top,pct)+'</div>'}).join('')+'</div>';
}
// insights
if($('in-courses')){
  $('in-courses').innerHTML='<div class="grid">'+ORDER.map(function(k){var T=P.trends[k];
    return '<div class="card"><div class="eyebrow">'+esc(T.label)+' · '+T.n.toLocaleString('en-GB')+' answers</div><h3 style="margin-top:6px">By group</h3>'+
      bars(T.groups.slice(0,5).map(function(x){return [x.c,x.pct]}),pct)+'<h3 style="margin-top:12px">Top dishes</h3>'+
      bars(T.cats.slice(0,6).map(function(x){return [x.l,x.pct]}),pct)+'</div>'}).join('')+'</div>';
}
if($('in-guilty'))$('in-guilty').innerHTML=bars(P.extra.guilty,String);
if($('in-bin'))$('in-bin').innerHTML=bars(P.extra.bin,String);
// one-pager
function mv(list){return '<ul class="plain">'+list.map(function(m){return '<li>'+esc(m.l)+' ('+esc(m.course.toLowerCase())+(m.level==='Group'?', group':'')+') <b>'+sg(m.move)+' pts</b></li>'}).join('')+'</ul>'}
if($('op-rising'))$('op-rising').innerHTML=mv(P.movers.filter(function(m){return m.move>0}).slice(0,5));
if($('op-falling'))$('op-falling').innerHTML=mv(P.movers.filter(function(m){return m.move<0}).sort(function(a,b){return a.move-b.move}).slice(0,5));
if($('op-scot'))$('op-scot').innerHTML=bars(P.scotland,pct);
})();

/* briefing additions (30 Oct 2026): changes since the last briefing, trend scorecard, by supplier range. Data: partner/briefing-extra.js */
(function(){
var X=window.DM_BRIEF_X;if(!X)return;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function $(id){return document.getElementById(id)}
function sg(v){return (v>0?'+':'')+(Math.round(v*10)/10).toFixed(1)}
function dmy(d){return new Date(d+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})}
var C=X.changes;
if($('bf-changes')){
  if(!C){$('bf-changes').innerHTML='<p class="note">This is the first briefing with a saved snapshot. The next one will list what changed.</p>'}
  else{
    var li=function(r,v){return '<li><b>'+esc(r.l)+'</b> <span class="bf-c">'+esc(r.course.toLowerCase())+(r.level==='Group'?', group':'')+'</span> '+v+'</li>'};
    var col=function(t,cls,items,f,empty){return '<div class="card bf-ch '+cls+'"><h3>'+t+' <span class="bf-n">'+items.length+'</span></h3>'+(items.length?'<ul class="plain">'+items.map(f).join('')+'</ul>':'<p>'+empty+'</p>')+'</div>'};
    $('bf-changes').innerHTML='<p class="lede" style="margin-bottom:14px">Against the last briefing (data to '+dmy(C.since)+', '+C.n_then.toLocaleString('en-GB')+' interviews with dish answers; now '+C.n_now.toLocaleString('en-GB')+').</p><div class="grid">'+
      col('Newly clear','new',C['new'],function(r){return li(r,'<b class="'+(r.move>0?'up':'down')+'">'+sg(r.move)+' pts</b>')},'No new clear movers.')+
      col('No longer clear','gone',C.gone,function(r){return li(r,'<span class="bf-c">was '+sg(r.was)+' pts</span>')},'Every earlier mover is still clear.')+
      col('Still clear','kept',C.kept,function(r){var d=r.move-r.was;return li(r,'<b class="'+(r.move>0?'up':'down')+'">'+sg(r.move)+'</b>'+(Math.abs(d)>=0.05?' <span class="bf-c">('+sg(d)+' since)</span>':''))},'None.')+'</div>';
  }
}
if($('bf-score')){
  var filt='all',all=false;
  var draw=function(){var F=X.score.filter(function(o){return filt==='all'||o.tier===filt}),R=all?F:F.slice(0,20);
    $('bf-score').innerHTML='<div class="tablewrap"><table class="bf-score"><thead><tr><th>Dish or drink</th><th class="num">Score</th><th>Verdict</th><th>Signal</th><th class="num">Share</th><th class="num">Change (pts)</th><th>Where guests go for it</th></tr></thead><tbody>'+
      R.map(function(o){return '<tr><td><b>'+esc(o.l)+'</b><small>'+esc(o.cl)+(o.bin?' · also in Bin it':'')+'</small></td><td class="num"><span class="s10" style="--w:'+(o.s10*10)+'%">'+o.s10.toFixed(1)+'</span></td><td><span class="tier t-'+o.tier.toLowerCase()+'">'+esc(o.tier)+'</span></td><td>'+esc(o.sig)+'</td><td class="num">'+o.pct.toFixed(1)+'%</td><td class="num '+(/clear/.test(o.sig)?(o.move>0?'up':'down'):'')+'">'+sg(o.move)+'</td><td>'+esc(o.where)+'</td></tr>'}).join('')+'</tbody></table></div>'+
      (F.length>R.length?'<p><button type="button" class="pr-copy" id="bf-all">Show all '+F.length+'</button></p>':'')+'<p class="note">'+R.length+' of '+X.score.length+' scored shown. Share = share of that course&rsquo;s answers; change compares '+X.late.join(', ')+' with '+X.early.join(', ')+'. Soft drinks are left out (too few answers per quarter). Weights are Dream Menu&rsquo;s and open to agreement with each partner.</p>';
    var b=$('bf-all');if(b)b.onclick=function(){all=true;draw()}};
  document.querySelectorAll('.bf-filter button').forEach(function(b){b.onclick=function(){filt=b.dataset.t;all=false;document.querySelectorAll('.bf-filter button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});draw()}});
  draw();
}
if($('bf-ranges')){
  $('bf-ranges').innerHTML='<div class="tablewrap"><table><thead><tr><th>Range</th><th>Course</th><th class="num">Recent share</th><th class="num">Change (pts)</th><th>Clear movers inside</th></tr></thead><tbody>'+
    X.ranges.map(function(r){return r.cells.map(function(c,i){return '<tr'+(i===0?' class="bf-rfirst"':'')+'>'+(i===0?'<td rowspan="'+r.cells.length+'"><b>'+esc(r.r)+'</b></td>':'')+'<td>'+esc(c.course)+'<small>'+esc(c.groups.join(', '))+'</small>'+(function(){var S=window.DMSub&&c.groups.length===1&&DMSub.get(c.groups[0],c.course);return S?'<small class="bf-sub">'+DMSub.line(S,3)+'</small>':''})()+'</td><td class="num">'+c.late.toFixed(1)+'%</td><td class="num">'+sg(c.move)+'</td><td>'+(c.clear.length?esc(c.clear.join('; ')):'<span class="bf-c">none</span>')+'</td></tr>'}).join('')}).join('')+'</tbody></table></div>'+
    '<p class="note">A range&rsquo;s change is the sum of its groups&rsquo; changes on that course; only the groups listed under Clear movers inside passed the test on their own.</p>';
}
})();
