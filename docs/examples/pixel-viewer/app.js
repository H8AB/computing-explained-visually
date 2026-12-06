import {original,moved,sampledCells,moveStage} from './model.mjs';
const $=id=>document.getElementById(id), svgNS='http://www.w3.org/2000/svg';
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let stage=0, timer=null, lang=new URLSearchParams(location.search).get('lang')==='zh'?'zh':'en';
const copy={
 en:{title:'A triangle becomes pixels',eyebrow:'Complete demonstration · Lesson 32',intro:'Four explicit states. No autoplay. Use Tab, then Enter or Space on a button.',back:'Back',next:'Next',reset:'Reset',play:'Play',pause:'Pause',text:'Complete text alternative',names:['Original','Translate','Sample centers','Raster result'],steps:['A(1,1), B(3,1), C(1,3). x increases rightwards; y increases downwards.','Add (+1,+1): A(2,2), B(4,2), C(2,4). The triangle changes position, not shape.','A cell at (column,row) has center (column+0.5,row+0.5). Include it when x≥2, y≥2 and x+y≤6, including the diagonal boundary.','Three filled cells, zero-based (column,row): (2,2), (3,2), (2,3). This is a coarse approximation, not the exact triangle.'],boundary:'Teaching model: a 6×6 grid with center sampling and an inclusive diagonal. Actual renderers use additional edge conventions, coverage and antialiasing rules.',motion:'Reduced motion is enabled: timed playback is off. Manual stepping remains available.',axis:'x rightwards; y downwards'},
 zh:{title:'三角形怎样变成像素',eyebrow:'完整示例 · 第 32 课',intro:'四个明确状态，不自动播放。用 Tab 定位按钮，再按 Enter 或空格操作。',back:'上一步',next:'下一步',reset:'重置',play:'播放',pause:'暂停',text:'完整文字替代',names:['原始图形','平移','采样中心','像素结果'],steps:['A(1,1)、B(3,1)、C(1,3)。x 向右增大，y 向下增大。','每个点加 (+1,+1)：A(2,2)、B(4,2)、C(2,4)。位置改变，形状不变。','格子（列,行）的中心为（列+0.5,行+0.5）。当 x≥2、y≥2 且 x+y≤6 时填充，包含落在对角边界上的中心。','三个填充格，以零为起点的（列,行）：(2,2)、(3,2)、(2,3)。这是粗略近似，并非精确的三角形。'],boundary:'教学模型采用 6×6 网格、中心采样和包含对角边界的规则。实际渲染器还有边界约定、覆盖率和抗锯齿等处理。',motion:'已启用减少动态效果：关闭定时播放，仍可逐步操作。',axis:'x 向右；y 向下'}
};
function element(tag,attributes={},text=''){
 const el=document.createElementNS(svgNS,tag);
 Object.entries(attributes).forEach(([key,value])=>el.setAttribute(key,value));
 if(text)el.textContent=text;
 return el;
}
function stop(){if(timer!==null)clearInterval(timer);timer=null;}
function draw(){
 const t=copy[lang];document.documentElement.lang=lang==='zh'?'zh-CN':'en';
 ['title','eyebrow','intro','back','next','reset','boundary'].forEach(id=>$(id).textContent=t[id]);
 $('play').textContent=timer===null?t.play:t.pause;
 $('play').disabled=reduced.matches;
 $('back').disabled=stage===0;$('next').disabled=stage===3;
 $('text-title').textContent=t.text;$('state-text').textContent=t.steps[stage];
 $('motion-note').textContent=reduced.matches?t.motion:'';
 $('status').textContent=`${stage+1} / 4 · ${t.names[stage]}`;
 $('text-alternative').replaceChildren(...t.steps.map(text=>{const li=document.createElement('li');li.textContent=text;return li;}));
 const scene=$('scene');scene.replaceChildren(
  element('title',{id:'scene-title'},t.names[stage]),
  element('desc',{id:'scene-description'},`${t.axis}. ${t.steps[stage]}`));
 for(let i=0;i<=6;i++){
  scene.append(element('path',{d:`M${i} 0V6M0 ${i}H6`,stroke:'#c1cce0','stroke-width':.018,fill:'none'}));
  scene.append(element('text',{x:i,y:-.18,'font-size':.22,'text-anchor':'middle',fill:'#243e6a'},String(i)));
  scene.append(element('text',{x:-.2,y:i+.07,'font-size':.22,'text-anchor':'end',fill:'#243e6a'},String(i)));
 }
 scene.append(element('text',{x:6.25,y:.07,'font-size':.25},'x'),element('text',{x:-.05,y:6.4,'font-size':.25},'y'));
 if(stage<3){
  const points=stage===0?original:moved;
  scene.append(element('polygon',{points:points.map(p=>p.join(',')).join(' '),fill:stage===0?'#2c57d7':'#08776d','fill-opacity':stage===2?.14:.65,stroke:'#153f90','stroke-width':.04}));
  points.forEach(([x,y],index)=>scene.append(element('text',{x:x-.10,y:y-.14,'font-size':.24,fill:'#11264d'},'ABC'[index])));
 }
 if(stage>=2) for(let row=0;row<6;row++)for(let col=0;col<6;col++){
  const inside=sampledCells().some(([x,y])=>x===col&&y===row);
  if(stage===3&&inside)scene.append(element('rect',{x:col+.025,y:row+.025,width:.95,height:.95,fill:'#176fbd'}));
  if(stage===2)scene.append(element('circle',{cx:col+.5,cy:row+.5,r:inside?.075:.035,fill:inside?'#aa3f00':'#53637c'}));
 }
}
function setStage(value){stop();stage=Math.max(0,Math.min(3,value));draw();}
$('back').addEventListener('click',()=>setStage(moveStage(stage,-1)));
$('next').addEventListener('click',()=>setStage(moveStage(stage,1)));
$('reset').addEventListener('click',()=>setStage(0));
$('play').addEventListener('click',()=>{
 if(timer!==null){stop();draw();return;}
 if(reduced.matches)return;
 if(stage===3)stage=0;
 timer=setInterval(()=>{stage=moveStage(stage,1);if(stage===3)stop();draw();},1600);
 draw();
});
$('language').value=lang;
$('language').addEventListener('change',()=>{stop();lang=$('language').value;draw();});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stop();draw();}});
reduced.addEventListener('change',()=>{stop();draw();});
$('controls').hidden=false;draw();
