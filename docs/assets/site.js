"use strict";
(() => {
const $ = (s, el=document) => el.querySelector(s);
const all = (s, el=document) => [...el.querySelectorAll(s)];
const {lang,lesson:id,root,version} = document.body.dataset;
const tr=(zh,en)=>lang==='zh'?zh:en;
const params=new URLSearchParams(location.search);
const path=all('[data-path]').find(el=>el.dataset.path===params.get('path'));
if(path) path.hidden=false;
const mainLinks=all('.main-nav a');
function currentSection(){
  if(!$('.front')&&!path)return;
  const top=$('.site-header').offsetHeight+52;
  const atCatalog=$('#lessons')?.getBoundingClientRect().top<=top;
  const atPaths=$('#paths')?.getBoundingClientRect().top<=top;
  let index=path?0:atCatalog?1:atPaths?0:-1;
  mainLinks.forEach((a,i)=>{
    if(i===index)a.setAttribute('aria-current','location');
    else a.removeAttribute('aria-current');
  });
}
currentSection();
if($('.front'))addEventListener('scroll',currentSection,{passive:true});
const norm=value=>value.normalize('NFKC').toLowerCase().replace(/[\s·_-]+/g,'');
const input=$('#course-search');
if(input){
  const track=$('#track'), count=$('#search-count'), result=$('#matches');
  const cards=all('[data-course]').map(el=>({el,uid:el.dataset.courseId,preview:el.dataset.search}));
  let state='idle',index=[],aliases=[];
  function loadIndex(){
    if(state==='loading'||state==='ready')return;
    state='loading';
    const script=document.createElement('script');
    script.src=root+'assets/search.js?v='+version;
    script.onload=()=>{
      const data=window.courseData;
      for(const [key,[topic,season,title,body]] of Object.entries(data.entries)){
        index[key]={topic,season,title,body};
      }
      aliases=data.aliases.map(([words,ids])=>[words.split('|').map(norm),ids.split(' ')]);
      state='ready'; render();
      if(location.hash==='#lessons'&&(params.has('q')||params.has('track'))&&input!==document.activeElement){
        $('#lessons').scrollIntoView({behavior:'instant'});
      }
    };
    script.onerror=()=>{state='failed';render()};
    document.head.append(script);
  }
  function render(){
    const query=input.value.trim(),q=norm(query);
    const filtering=!!(query||track.value);
    $('#catalog').hidden=filtering;
    result.hidden=!filtering;
    result.replaceChildren();
    count.textContent='';
    $('#search-empty').hidden=true;
    if(!filtering)return;
    const season=query.match(/^(?:第|season\s*)([0-9]+|[一二三四五六七八九十]+)期?$/i);
    const number=season && (Number(season[1])||'零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七'.split(' ').indexOf(season[1]));
    const matches=[];
    const matcher=w=>{
      if(/^[a-z]{1,3}$/.test(w)){
        const word=new RegExp('(?:^|[^a-z])'+w+'(?![a-z])','i');
        return s=>word.test(s||'');
      }
      return s=>s && norm(s).includes(w);
    };
    const hit=matcher(q);
    const words=query.split(/\s+/).map(norm).filter(Boolean).map(matcher);
    const synonym=aliases.find(([names])=>names.includes(q))?.[1]||[];
    for(const {el,uid,preview} of cards){
      const record=index[uid];
      if(state==='ready' && track.value && record?.topic!==track.value) continue;
      let rank=0;
      if(season)rank=record?.season===number?1:0;
      else if(!q)rank=1;
      else if(uid.toLowerCase()===q||(/^\d+$/.test(q)&&Number(q)===Number(uid)))rank=1000;
      else if(/^m?\d{1,3}$/.test(q))continue;
      else if(hit(record?.title))rank=800;
      else if(synonym.includes(uid))rank=700-synonym.indexOf(uid);
      else if(hit(preview))rank=500;
      else if(hit(record?.body))rank=300;
      else if(words.length>1&&words.every(test=>test(record?.body)))rank=100;
      if(rank)matches.push({el,rank});
    }
    matches.sort((a,b)=>b.rank-a.rank);
    result.append(...matches.map(({el})=>el.cloneNode(true)));
    count.textContent=state==='ready'?tr('找到 '+matches.length+' 项',matches.length+' results'):
      state==='failed'?tr('全文索引暂不可用，仅搜索本页标题和简介。','Index unavailable. Searching local titles and summaries only.'):
      tr('正在搜索全文…','Searching the full text…');
    $('#search-empty').hidden=matches.length!==0||state==='loading';
  }
  function search(){
    const url=new URL(location.href);
    for(const [key,val] of [['q',input.value],['track',track.value]]){
      if(val)url.searchParams.set(key,val);else url.searchParams.delete(key);
    }
    try{history.replaceState(null,'',url)}catch{}
    loadIndex();render();
  }
  track.hidden=false;
  input.value=params.get('q')||'';
  track.value=params.get('track')||'';
  input.addEventListener('focus',loadIndex);
  input.addEventListener('input',search);
  track.onchange=search;
  if(input.value||track.value)search();
  $('.secondary')?.addEventListener('click',()=>{
    requestAnimationFrame(()=>input.focus({preventScroll:true}));
  });
}
const terms=$('#term-filter');
if(terms){
  const track=$('#track'),panel=$('.term-panel'),paging=$('.pagination');
  const letters=all('[data-letter-choice]');
  const list=all('[data-term]').map(el=>({
    el, text:norm(el.textContent), initial:el.dataset.letter,
    topics:el.dataset.topics.split(' ')
  }));
  const size=24;
  let page=Math.max(1,parseInt(params.get('page'),10)||1);
  let letter=letters.find(b=>b.dataset.letterChoice===params.get('letter'))?.dataset.letterChoice||'';
  terms.value=params.get('term')||'';
  track.value=params.get('track')||'';
  panel.hidden=track.hidden=false;
  function filter(resetPage=true){
    if(resetPage)page=1;
    const query=norm(terms.value);
    const topics=list.filter(row=>(!track.value||row.topics.includes(track.value))&&row.text.includes(query));
    const initials=new Set(topics.map(row=>row.initial));
    for(const b of letters){
      const ch=b.dataset.letterChoice;
      b.disabled=!!ch&&!initials.has(ch)&&ch!==letter;
      b.setAttribute('aria-pressed',String(ch===letter));
    }
    const hits=topics.filter(row=>!letter||row.initial===letter);
    const pages=Math.max(1,Math.ceil(hits.length/size));
    page=Math.min(page,pages);
    const visible=new Set(hits.slice((page-1)*size,page*size));
    for(const row of list)row.el.hidden=!visible.has(row);
    $('#term-count').textContent=tr('共 '+hits.length+' 条',hits.length+' entries');
    $('#no-terms').hidden=hits.length!==0;
    paging.hidden=pages<=1;
    $('#earlier').disabled=page===1;
    $('#later').disabled=page===pages;
    $('span',paging).textContent=page+' / '+pages;
    $('#reset-terms').hidden=!(query||letter||track.value);
    const url=new URL(location.href);
    for(const [key,val] of [['term',terms.value],['letter',letter],['track',track.value],['page',page>1?page:'']]){
      if(val)url.searchParams.set(key,val);else url.searchParams.delete(key);
    }
    try{history.replaceState(null,'',url)}catch{}
  }
  for(const b of letters)b.onclick=()=>{letter=b.dataset.letterChoice;filter()};
  terms.oninput=()=>{letter='';filter()};
  track.onchange=()=>{letter='';filter()};
  $('#reset-terms').onclick=()=>{terms.value=letter=track.value='';filter();terms.focus()};
  function turn(by){
    page+=by;
    filter(false);
    panel.scrollIntoView({behavior:'instant'});
    const link=$('[data-term]:not([hidden]) a');
    link?.focus({preventScroll:true});
  }
  $('#earlier').onclick=()=>turn(-1);
  $('#later').onclick=()=>turn(1);
  filter(false);
}
const notes=$('#notes'),guide=$('#guide');
function mode(name) {
  const active=name==='guide';
  guide.hidden=!active;
  $('#visual').hidden=active;
  all('[data-mode]').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.mode===name)));
}
if(guide){
  $('.reading-tools').hidden=false;
  // Each band is a window on the unmodified high-resolution poster.
  // Adjacent views overlap so that labels near either edge remain readable.
  const steps=all('li',guide);
  const original=$('#visual img');
  const n=steps.length;
  for(const [i,li] of steps.entries()){
    li.id='step-'+(i+1);
    const frame=document.createElement('div');
    frame.className='band';
    frame.tabIndex=0;
    frame.setAttribute('aria-label',tr('横向滑动查看图中细节','Scroll sideways for detail'));
    const img=original.cloneNode();
    img.removeAttribute('fetchpriority');
    img.alt='';
    img.style.top=(-100*i/(n+0.8)).toFixed(4)+'%';
    const inner=document.createElement('div');
    inner.style.aspectRatio='1 / '+(1.5*1.8/(n+0.8));
    inner.append(img);frame.append(inner);
    li.prepend(frame);
  }
  const tip=document.createElement('p');
  tip.className='metadata';
  tip.textContent=tr('上下滑动看图，左右滑动看细节。下方算例按步骤讲解，图中相邻区域有重叠。','Scroll down to follow the example. Pan sideways for detail. Poster views overlap.');
  const fit=document.createElement('button');
  fit.className='fit-band';
  fit.textContent=tr('完整显示每段的宽度','Fit each strip to width');
  fit.onclick=()=>{
    const fitted=guide.classList.toggle('fitted');
    fit.textContent=fitted?tr('放大图中细节','Enlarge details'):tr('完整显示每段的宽度','Fit each strip to width');
  };
  $('.guide-title',guide).after(tip,fit);
  all('[data-mode]').forEach(btn=>btn.onclick=()=>{
    mode(btn.dataset.mode);
    const url=new URL(location.href);
    url.hash=btn.dataset.mode==='guide'?'step-1':'visual';
    try{history.replaceState(null,'',url)}catch{}
  });
  if(location.hash.startsWith('#step-'))mode('guide');
}
function reveal(){
  if(!location.hash)return;
  let target;
  try{target=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch{return}
  if(!target)return;
  if(target.closest('.all-posters')){
    if(input.value||track.value){
      input.value=track.value='';
      input.dispatchEvent(new Event('input'));
    }
    target.closest('.all-posters').open=true;
    target.scrollIntoView({behavior:'instant'});
  }
  if(target.matches('#radar,#about'))$('details',target).open=true;
  if(notes?.contains(target))notes.open=true;
  if(guide?.contains(target))mode('guide');
  if(notes?.contains(target)||guide?.contains(target))target.scrollIntoView({behavior:'instant'});
}
reveal();
addEventListener('hashchange',reveal);
all('[data-open-notes]').forEach(a=>a.onclick=()=>{notes.open=true});
function section(){
  const line=$('.site-header').getBoundingClientRect().bottom+58;
  const elements=all('article section[id],article figure[id],#guide li');
  const visible=elements.filter(el=>el.getClientRects().length&&el.getBoundingClientRect().top<=line);
  return visible.at(-1)?.id||(guide&&!guide.hidden?'step-1':'');
}
all('[data-language]').forEach(link=>link.addEventListener('click',()=>{
  link.search=location.search;
  link.hash=id?section():location.hash;
}));

// Local reading state with support for the original one-item bookmark.
const key='cev-reading-v1',legacy='computing-visually-last-lesson';
const valid=s=>/^(?:M0[1-8]|\d{2,3})$/.test(s);
let data={history:[],saved:[],done:[],positions:{}},available=true;
try{
  const saved=JSON.parse(localStorage.getItem(key));
  if(saved&&['history','saved','done'].every(k=>Array.isArray(saved[k]))&&saved.positions)data=saved;
  else if(valid(localStorage.getItem(legacy)))data.history=[localStorage.getItem(legacy)];
  localStorage.setItem(key,JSON.stringify(data));
}catch{available=false}
function refresh(){
  try{
    const current=JSON.parse(localStorage.getItem(key));
    if(current?.positions&&['history','saved','done'].every(k=>Array.isArray(current[k])))data=current;
  }catch{}
}
function store(){
  try{localStorage.setItem(key,JSON.stringify(data))}catch{available=false}
}
function restore(a,uid){
  const pos=data.positions[uid];
  if(!pos)return;
  if(pos.path)a.search='?path='+encodeURIComponent(pos.path);
  if(pos.section)a.hash=pos.section;
}
const shelf=$('#shelves');
let active='history';
function updateRows(){
  const rows=all('[data-row]');
  const map=$('[data-map-progress]');
  if(map){
    const units=all('.curriculum-table [data-unit]');
    const read=el=>data.done.includes(el.dataset.unit);
    const total=units.filter(read).length;
    map.hidden=false;
    map.textContent=tr('已读基础单元 ','Core units read ')+total+' / '+units.length;
    const bar=document.createElement('progress');
    bar.max=units.length;bar.value=total;map.append(bar);
    for(const a of all('[data-unit]')){
      if(!read(a))continue;
      a.classList.add('is-read');
      const mark=document.createElement('span');
      mark.className='read-badge';mark.textContent=tr('✓ 已读','✓ Read');a.append(mark);
    }
    for(const label of all('[data-track-count]')){
      const group=all('[data-unit]',label.closest('details'));
      label.textContent=group.filter(read).length+' / '+group.length;
    }
  }
  const complete=rows.filter(el=>data.done.includes(el.dataset.row)).length;
  const meter=$('[data-progress]');
  if(meter){
    meter.hidden=false;
    meter.textContent=tr('已读 ','Read ')+complete+' / '+rows.length+' ';
    const bar=document.createElement('progress');
    bar.max=rows.length;bar.value=complete;meter.append(bar);
  }
  rows.forEach(el=>{
    const uid=el.dataset.row;
    $('[data-status]',el).textContent=[data.saved.includes(uid)?'★':'',data.done.includes(uid)?tr('✓ 已读','✓ Read'):''].join(' ');
    if(shelf){
      el.hidden=!data[active].includes(uid);
      restore($('a',el),uid);
    }
  });
  if(shelf){
    shelf.hidden=false;
    for(const btn of all('[data-shelf]')){
      btn.setAttribute('aria-pressed',String(btn.dataset.shelf===active));
      btn.onclick=()=>{active=btn.dataset.shelf;updateRows()};
    }
    const ul=$('#library');
    for(const uid of data[active]){
      const row=rows.find(el=>el.dataset.row===uid);
      if(row)ul.append(row);
    }
    const empty=$('#shelf-empty');
    empty.hidden=!!data[active].length;
    empty.textContent={
      history:tr('读过的图解会出现在这里。先选一条感兴趣的路线吧。','Open a lesson to start your reading history.'),
      saved:tr('在图解上方点“收藏”，以后就能从这里找到它。','Choose Save above a poster to keep it here.'),
      done:tr('读完一篇后，点图解下方的“标记已读”。','Choose Mark as read below a poster to add it here.')
    }[active];
  }
  const a=$('.resume-reading'), uid=data.history[0];
  if(a&&valid(uid)){
    const card=$('#catalog [data-course-id="'+uid+'"], #library [data-row="'+uid+'"] a');
    if(card){
      a.href=card.href;restore(a,uid);
      const label=document.createElement('span'),title=document.createElement('strong');
      label.textContent=a.dataset.resumeLabel;
      title.textContent=$('[data-course-title]',card).textContent;
      const img=$('img',card).cloneNode();
      img.alt='';img.loading='lazy';
      a.replaceChildren(img,label,title);
      a.hidden=false;
    }
  }
}
if(available){
  if(id){
    data.history=[id,...data.history.filter(x=>x!==id)];
    store();
    for(const [selector,name,on,off] of [
      ['[data-save]','saved',tr('★ 已收藏','★ Saved'),tr('☆ 收藏','☆ Save')],
      ['[data-done]','done',tr('✓ 已读','✓ Read'),tr('标记已读','Mark as read')]]){
      const btn=$(selector);
      btn.hidden=false;
      function sync(){
        const state=data[name].includes(id);
        btn.textContent=state?on:off;
        btn.setAttribute('aria-pressed',String(state));
      }
      btn.onclick=()=>{
        refresh();
        data[name]=data[name].includes(id)?data[name].filter(x=>x!==id):[id,...data[name]];
        store();sync();
      };
      sync();
    }
    function remember(){
      refresh();
      data.positions[id]={section:section(),path:path?.dataset.path};
      store();
    }
    let timer;
    addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(remember,260)},{passive:true});
    addEventListener('pagehide',remember);
  }
  updateRows();
  addEventListener('pageshow',ev=>{if(ev.persisted)location.reload()});
}else if(id){
  $('[data-save]').hidden=true;
  $('.reading-tools').insertAdjacentText('afterend',tr('本地存储不可用，无法保存进度。','Storage unavailable. Progress cannot be saved.'));
}
})();

// The browser still handles page zoom outside the image viewer.
(() => {
const dlg=document.querySelector('#poster-zoom');
if(!dlg)return;
const img=dlg.querySelector('img'),bar=dlg.querySelector('form');
const zh=document.body.dataset.lang==='zh';
const frame=document.createElement('div');
frame.className='zoom-frame';
frame.tabIndex=0;
dlg.append(frame);frame.append(img);
let scale=1;
function resize(next,x=frame.clientWidth/2,y=frame.clientHeight/2){
  const u=(x+frame.scrollLeft)/scale, v=(y+frame.scrollTop)/scale;
  scale=Math.min(5,Math.max(1,next));
  img.style.width=frame.clientWidth*scale+'px';
  frame.scrollLeft=u*scale-x;frame.scrollTop=v*scale-y;
}
for(const [label,fn] of [['−',()=>resize(scale/1.4)], [zh?'适宽':'Fit',()=>resize(1)], ['+',()=>resize(scale*1.4)]]){
  const btn=document.createElement('button');btn.type='button';btn.textContent=label;
  btn.onclick=fn;bar.append(btn);
}
document.querySelectorAll('[data-open-poster]').forEach(a=>a.onclick=ev=>{
  ev.preventDefault();
  dlg.showModal();
  const box=a.getBoundingClientRect();
  const picture=a.classList.contains('poster-open')&&ev.detail;
  const x=picture?(ev.clientX-box.left)/box.width:.5;
  const y=picture?(ev.clientY-box.top)/box.height:0;
  resize(Math.max(1.25,Math.min(2,1024/frame.clientWidth)));
  frame.scrollLeft=x*img.width-frame.clientWidth/2;
  frame.scrollTop=y*img.height-frame.clientHeight/2;
  frame.focus();
});
const contacts=new Map();
let last=null,gap=0;
const distance=()=>{
  const [a,b]=[...contacts.values()];
  return Math.hypot(b.x-a.x,b.y-a.y);
};
frame.onpointerdown=ev=>{
  ev.preventDefault();
  frame.setPointerCapture(ev.pointerId);
  contacts.set(ev.pointerId,{x:ev.clientX,y:ev.clientY,moved:false});
  if(contacts.size===2){gap=distance();last=null}
};
frame.onpointermove=ev=>{
  const pt=contacts.get(ev.pointerId);if(!pt)return;
  const dx=pt.x-ev.clientX,dy=pt.y-ev.clientY;
  pt.x=ev.clientX;pt.y=ev.clientY;
  if(contacts.size===2){
    const [a,b]=[...contacts.values()], rect=frame.getBoundingClientRect(), next=distance();
    a.moved=b.moved=true;
    if(gap>0)resize(scale*next/gap,(a.x+b.x)/2-rect.left,(a.y+b.y)/2-rect.top);
    gap=next;
  }else{
    if(dx||dy)pt.moved=true;
    frame.scrollBy(dx,dy);
  }
};
frame.onpointerup=ev=>{
  const p=contacts.get(ev.pointerId);contacts.delete(ev.pointerId);
  if(!p||p.moved)return;
  const now=performance.now(),rect=frame.getBoundingClientRect();
  if(last&&now-last.time<360&&Math.hypot(last.x-p.x,last.y-p.y)<35){
    resize(scale>2?1:scale*2,p.x-rect.left,p.y-rect.top);last=null;
  }else last={...p,time:now};
};
frame.onpointercancel=ev=>contacts.delete(ev.pointerId);
dlg.onclose=()=>{contacts.clear();last=null};
window.addEventListener('resize',()=>{if(dlg.open)resize(scale)});
})();
