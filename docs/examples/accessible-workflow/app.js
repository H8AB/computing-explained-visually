import {initialState,step} from './model.mjs';
let state=initialState();
let lang=new URLSearchParams(location.search).get('lang')==='zh'?'zh':'en';
const $=id=>document.getElementById(id);
const copy={
  en:{heading:'Accessible action feedback',intro:'Follow a caption through preview, confirmation, completion and undo. This offline demonstration uses a fixed preview.',documentHeading:'Current document',instructionLabel:'Instruction',instruction:'Make the photo caption more concise.',generate:'Generate preview',cancel:'Cancel generation',confirm:'Confirm change',undo:'Undo change',previewHeading:'Proposed change',failureHeading:'Follow a stale-version failure',failureNote:'Create a preview, simulate another editor, then confirm. The older preview must not overwrite the newer document.',external:'Simulate another editor',boundary:'In-memory synthetic document; no AI call, image processing, account or server. Cancel stops pending generation; undo is a separate supported action.',original:'A tabby cat lying on the grass in the garden.',short:'Tabby cat on grass.',externalContent:'Another editor has updated the photo caption.',version:n=>`Version ${n}`,back:'Back to lesson 107',externalStatus:'Another editor changed the document. A previous preview may now be stale.',empty:'Enter an instruction before generating a preview.',busy:'An action is already in progress.',phase:{idle:'Ready. The document is unchanged.',generating:'Generating a fixed preview. The document is unchanged.',cancelled:'Generation cancelled. Late output will be ignored; the document is unchanged.',preview:'Preview ready. Review it and confirm before changing the document.',applying:'Applying the confirmed preview. The current document version will be checked.',completed:'Change completed.',undone:'Undo completed as a new version.',failed:'Change rejected: the document has changed. Generate a new preview.'},staleUndo:'Undo rejected: another edit followed the applied change.'},
  zh:{heading:'无障碍操作反馈',intro:'跟随照片说明，观察预览、确认、完成和撤销。这个离线演示使用固定预览。',documentHeading:'当前文档',instructionLabel:'修改要求',instruction:'精简这段照片说明。',generate:'生成预览',cancel:'取消生成',confirm:'确认修改',undo:'撤销修改',previewHeading:'待确认的修改',failureHeading:'查看旧版本冲突',failureNote:'先生成预览，再模拟另一位编辑者修改，然后确认。旧预览不能覆盖更新后的文档。',external:'模拟另一位编辑者修改',boundary:'文档和状态只保存在当前页面内存中；未调用AI、处理图片或连接账号与服务器。取消停止尚未完成的生成，撤销是另一项受支持的操作。',original:'一只躺在花园草地上的虎斑猫。',short:'草地上的虎斑猫。',externalContent:'另一位编辑者已经更新了照片说明。',version:n=>`版本 ${n}`,back:'返回第107课',externalStatus:'另一位编辑者已修改文档，先前的预览可能已过时。',empty:'请先填写修改要求，再生成预览。',busy:'当前操作正在进行。',phase:{idle:'已就绪，文档尚未修改。',generating:'正在生成固定预览，文档尚未修改。',cancelled:'生成已取消，迟到的输出会被忽略，文档尚未修改。',preview:'预览已就绪，请先查看，再确认是否修改文档。',applying:'正在应用已确认的预览，将核对当前文档版本。',completed:'修改已完成。',undone:'撤销已完成，并保存为新版本。',failed:'修改被拒绝：文档已发生变化，请重新生成预览。'},staleUndo:'撤销被拒绝：这次修改后又发生了其他编辑。'}
};
function render(){
  const t=copy[lang];document.documentElement.lang=lang==='zh'?'zh-CN':'en';document.title=t.heading;
  for(const [id,key] of [['heading','heading'],['intro','intro'],['document-heading','documentHeading'],['instruction-label','instructionLabel'],['generate','generate'],['cancel','cancel'],['confirm','confirm'],['undo','undo'],['preview-heading','previewHeading'],['failure-heading','failureHeading'],['failure-note','failureNote'],['external','external'],['boundary','boundary']])$(id).textContent=t[key];
  $('back').textContent=t.back;$('back').href=`../../${lang}/lessons/107-accessible-interfaces-ai-feedback/`;
  $('version').textContent=t.version(state.version);$('document').textContent=t[state.content==='external'?'externalContent':state.content];
  const busy=['generating','applying'].includes(state.phase);
  $('generate').disabled=false;$('generate').setAttribute('aria-disabled',String(busy));$('instruction').readOnly=busy;
  $('cancel').disabled=state.phase!=='generating';$('confirm').disabled=state.phase!=='preview';$('undo').disabled=!state.undo||busy;$('external').disabled=false;
  $('preview-section').hidden=!state.candidate;$('preview').textContent=state.candidate?t[state.candidate]:'';
  $('status').textContent=(state.error==='staleUndo'?t.staleUndo:t.phase[state.phase])+' '+t.version(state.version);
  document.querySelectorAll('[data-lang]').forEach(a=>{if(a.dataset.lang===lang)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
}
function dispatch(action){state=step(state,action);render();}
$('controls').addEventListener('submit',event=>{
  event.preventDefault();
  if(['generating','applying'].includes(state.phase)){$('status').textContent=copy[lang].busy;return;}
  if(!$('instruction').value.trim()){$('status').textContent=copy[lang].empty;return;}
  dispatch({type:'start'});const job=state.job;setTimeout(()=>dispatch({type:'preview',job}),800);
});
$('cancel').addEventListener('click',()=>dispatch({type:'cancel'}));
$('confirm').addEventListener('click',()=>{dispatch({type:'confirm'});const job=state.job;setTimeout(()=>dispatch({type:'commit',job}),300);});
$('undo').addEventListener('click',()=>dispatch({type:'undo'}));
$('external').addEventListener('click',()=>{dispatch({type:'external'});$('status').textContent=copy[lang].externalStatus+' '+copy[lang].version(state.version);});
document.querySelectorAll('[data-lang]').forEach(a=>a.addEventListener('click',event=>{
  event.preventDefault();const old=lang;lang=a.dataset.lang;
  if($('instruction').value===copy[old].instruction)$('instruction').value=copy[lang].instruction;
  const url=new URL(location.href);url.searchParams.set('lang',lang);history.replaceState(null,'',url);render();
}));
$('instruction').value=copy[lang].instruction;render();
