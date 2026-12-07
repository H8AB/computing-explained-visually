// An in-memory document model with synthetic content, never a model or network call.
export function initialState() {
  return {phase:'idle',version:4,content:'original',job:0,expected:null,candidate:null,undo:null,error:null};
}
export function step(state, action) {
  const s={...state,error:null};
  if(action.type==='external')return {...s,version:s.version+1,content:'external'};
  if(action.type==='start'){
    if(['generating','applying'].includes(s.phase))return state;
    return {...s,phase:'generating',job:s.job+1,expected:s.version,candidate:null};
  }
  if(action.type==='cancel'&&s.phase==='generating')return {...s,phase:'cancelled',candidate:null};
  if(action.type==='preview'&&s.phase==='generating'&&action.job===s.job)return {...s,phase:'preview',candidate:'short'};
  if(action.type==='confirm'&&s.phase==='preview')return {...s,phase:'applying'};
  if(action.type==='commit'&&s.phase==='applying'&&action.job===s.job){
    if(s.version!==s.expected)return {...s,phase:'failed',error:'stale',candidate:null};
    return {...s,phase:'completed',version:s.version+1,content:s.candidate,candidate:null,
      undo:{content:s.content,appliedVersion:s.version+1}};
  }
  if(action.type==='undo'&&s.undo&&!['generating','applying'].includes(s.phase)){
    if(s.version!==s.undo.appliedVersion)return {...s,error:'staleUndo',undo:null};
    return {...s,phase:'undone',version:s.version+1,content:s.undo.content,undo:null,candidate:null,expected:null};
  }
  return state;
}
