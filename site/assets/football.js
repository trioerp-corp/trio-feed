/* Trio football pages: shared data and drawing. Written by tools/fc_shared.py */
window.FC=function(C,LG){
var ar=LG==="ar",pre=(ar?"":"/"+LG)+"/football/",S=null;
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function base(){return window.TrioAcct&&window.TrioAcct.api?window.TrioAcct.api():Promise.resolve("https://trio.trioerp-corp.workers.dev")}
function get(k,opt){return base().then(function(b){return fetch(b+"/fc/"+k)}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).catch(function(e){if(opt)return null;throw e})}
function season(){return S?Promise.resolve(S):get("season").then(function(s){S=s;s.byId={};s.of={};s.games.forEach(function(g){s.byId[g.id]=g;[g.h,g.a].forEach(function(t){(s.of[t]=s.of[t]||[]).push(g)})});return s})}
function nm(t){var o=S&&S.teams[t];return ar&&o?o.ar:t}
function tid(t){var o=S&&S.teams[t];return o&&o.id}
function D(s){return new Date(s.length>10?s+(s.length===16?":00Z":"Z"):s+"T12:00:00Z")}
function fmt(s,o){o.timeZone="Africa/Cairo";try{return D(s).toLocaleString(ar?"ar-EG-u-nu-latn":LG==="fr"?"fr-FR":"en-GB",o)}catch(e){return s}}
function day(s){var k=function(d){return d.toLocaleDateString("en-CA",{timeZone:"Africa/Cairo"})},t=k(D(s));
 if(t===k(new Date()))return C.today;if(t===k(new Date(Date.now()+864e5)))return C.tomorrow;return fmt(s,{weekday:"long",day:"numeric",month:"long",year:"numeric"})}
function key(s){return D(s).toLocaleDateString("en-CA",{timeZone:"Africa/Cairo"})}
function time(s){return fmt(s,{hour:"2-digit",minute:"2-digit"})}
function pc(x){return ar?x+"%":LG==="fr"?x+" %":x+"%"}
function stage(g){var s=g.s||"",m=/^Group ([A-Z])$/.exec(s),a=[];
 if(m)a.push((C.stages.Group||"Group")+" "+(C.grp[m[1]]||m[1]));else if(s)a.push(C.stages[s]||s);if(g.r&&(g.c==="eg.1"||m||/^caf/.test(g.c)))a.push(C.round+" "+g.r);return a.join(" · ")}
function bar(p){return '<div class="bar" role="img" aria-label="'+esc(C.odds)+": "+p.join(" / ")+'"><i class="h" style="flex:'+p[0]+'"></i><i class="d" style="flex:'+p[1]+'"></i><i class="a" style="flex:'+p[2]+'"></i></div>'}
function done(g){return g.hg!=null}
function row(g,o){o=o||{};var me=o.me,c=done(g)?g.hg+" - "+g.ag:g.pp?C.pp:time(g.d),sub=[];
 if(!o.nocomp)sub.push(C.comps[g.c]||g.c);var st=stage(g);if(st)sub.push(st);
 return '<a class="mr" href="'+pre+"match/?id="+g.id+'"><span class="t'+(g.h===me?" me":"")+'">'+esc(nm(g.h))+'</span><span class="c'+(done(g)?"":" k")+'">'+c+"<small>"+esc(sub[0]||"")+'</small></span><span class="t'+(g.a===me?" me":"")+'">'+esc(nm(g.a))+"</span>"+
 (done(g)?'<span class="o'+(o.end?"":" x")+'">'+(o.end?o.end(g):esc(sub.slice(1).join(" · ")))+"</span>":g.p?'<span class="o">'+bar(g.p)+"<span><b>"+pc(g.p[0])+"</b><b>"+pc(g.p[1])+"</b><b>"+pc(g.p[2])+"</b></span></span>":'<span class="o x"></span>')+"</a>"}
function list(gs,o){var h="",k="";gs.forEach(function(g){var d=g.pp?"pp":key(g.d);if(d!==k){k=d;h+='<div class="mday">'+(g.pp?C.pp:day(g.d))+"</div>"}h+=row(g,o)});return h||'<p class="sk">'+C.none+"</p>"}
function form(t,n,f){return (S.of[t]||[]).filter(function(g){return done(g)&&(!f||f(g))}).slice(-n).map(function(g){var a=g.h===t?g.hg-g.ag:g.ag-g.hg;return a>0?"W":a<0?"L":"D"})}
function dots(a){return '<span class="frm">'+a.map(function(c){return '<i class="'+c+'">'+C.f[c]+"</i>"}).join("")+"</span>"}
/* "4(2Pk)" is four goals, two of them penalties: the total is enough */
function val(v){return String(v==null?"":v).replace(/\s*\(\d+\s*Pk\)/i,"")}
function tlink(t){var i=tid(t);return i?'<a href="'+pre+"team/?id="+i+'">'+esc(nm(t))+"</a>":esc(nm(t))}
function plink(id,team,name){return id>0&&team?'<a href="'+pre+"player/?t="+team+"&id="+id+'" style="color:inherit">'+esc(name)+"</a>":esc(name)}
function lum(h){var n=parseInt(h.slice(1),16);return (0.299*(n>>16)+0.587*(n>>8&255)+0.114*(n&255))/255}
function hex(c){return /^#[0-9a-f]{6}$/i.test(c||"")?c:"#17698f"}
/* a plain shirt in the club's colour: ours to use, no badge and no photograph */
function shirt(color,num,size){color=hex(color);var ink=lum(color)>.62?"#04203f":"#fff";
 return '<svg class="shirt" width="'+size+'" height="'+size+'" viewBox="0 0 100 100" aria-hidden="true"><path d="M32 12 L10 26 L18 46 L28 41 V90 H72 V41 L82 46 L90 26 L68 12 C64 22 36 22 32 12Z" fill="'+color+'" stroke="'+(lum(color)>.85?"#b9c7d6":"rgba(255,255,255,.35)")+'" stroke-width="2" stroke-linejoin="round"/><text x="50" y="67" text-anchor="middle" font-size="32" font-weight="700" fill="'+ink+'" style="font-family:inherit">'+esc(num==null?"":num)+"</text></svg>"}
function table(gs,only){var r={};Object.keys(S.teams).forEach(function(t){if(S.teams[t].id)r[t]={t:t,p:0,w:0,d:0,l:0,gf:0,ga:0,pts:0}});
 gs.forEach(function(g){[[g.h,g.hg,g.ag,"h"],[g.a,g.ag,g.hg,"a"]].forEach(function(x){var o=r[x[0]];if(!o||(only&&only!==x[3]))return;o.p++;o.gf+=x[1];o.ga+=x[2];if(x[1]>x[2]){o.w++;o.pts+=3}else if(x[1]===x[2]){o.d++;o.pts++}else o.l++})});
 return Object.keys(r).map(function(t){return r[t]}).sort(function(a,b){return b.pts-a.pts||(b.gf-b.ga)-(a.gf-a.ga)||b.gf-a.gf||a.t.localeCompare(b.t)})}
function ics(name,gs){var z=function(d){return d.toISOString().replace(/[-:]/g,"").slice(0,15)+"Z"},q=function(s){return String(s).replace(/([\\;,])/g,"\\$1")},l=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Trio//Football//AR","CALSCALE:GREGORIAN","X-WR-CALNAME:"+q(name)];
 gs.forEach(function(g){var d=D(g.d);l.push("BEGIN:VEVENT","UID:match-"+g.id+"@triocorp.net","DTSTAMP:"+z(new Date()),"DTSTART:"+z(d),"DTEND:"+z(new Date(+d+72e5)),"SUMMARY:"+q(nm(g.h)+" × "+nm(g.a)),"DESCRIPTION:"+q((C.comps[g.c]||"")+(stage(g)?" - "+stage(g):"")),"URL:https://triocorp.net"+pre+"match/?id="+g.id,"END:VEVENT")});
 l.push("END:VCALENDAR");var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([l.join("\r\n")],{type:"text/calendar;charset=utf-8"}));a.download="trio-matches.ics";document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},5000)}
function chips(el,items,cur,on){el.innerHTML=items.map(function(i){return '<button type="button" data-k="'+esc(i[0])+'" aria-pressed="'+(i[0]===cur)+'" class="'+(i[0]===cur?"on":"")+'">'+esc(i[1])+"</button>"}).join("");
 [].forEach.call(el.children,function(b){b.onclick=function(){[].forEach.call(el.children,function(x){var y=x===b;x.classList.toggle("on",y);x.setAttribute("aria-pressed",y)});on(b.dataset.k)}})}
function fav(v){try{if(v===undefined)return localStorage.getItem("fc-club");if(v)localStorage.setItem("fc-club",v);else localStorage.removeItem("fc-club")}catch(e){}return v||null}
function $(i){return document.getElementById(i)}
function ready(f){if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",f);else f()}
return{esc:esc,val:val,get:get,season:season,nm:nm,tid:tid,D:D,fmt:fmt,day:day,key:key,time:time,pc:pc,stage:stage,bar:bar,done:done,row:row,list:list,form:form,dots:dots,tlink:tlink,plink:plink,shirt:shirt,hex:hex,lum:lum,table:table,ics:ics,chips:chips,fav:fav,$:$,ready:ready,pre:pre,ar:ar}};
