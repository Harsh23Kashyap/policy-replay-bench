export const ARMS = ['direct_atomic','certificate_atomic','preflight_only','global_revision'];
export const EVENTS = ['prepare-0','commit-0','prepare-1','commit-1','mutate','tick'];
const copy = value => structuredClone(value);
const assert = (ok, message) => { if (!ok) throw new Error(message); };
export function checkOrder(order) {
  assert(Array.isArray(order) && order.length === 6 && new Set(order).size === 6 && order.every(x => EVENTS.includes(x)), 'Use each event exactly once: prepare-0, commit-0, prepare-1, commit-1, mutate, tick.');
  assert([0,1].every(i => order.indexOf(`prepare-${i}`) < order.indexOf(`commit-${i}`)), 'Each prepare must come before its matching commit.');
  return order;
}
export function parseOrder(text) {
  assert(typeof text === 'string' && text.length <= 1024, 'The event order is limited to 1,024 characters.');
  return checkOrder(text.trim().split(/[\s,]+/).filter(Boolean));
}
function equal(a,b) {
  if (a === null || b === null || typeof a !== typeof b) return a === b;
  if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((v,i) => equal(v,b[i]));
  if (typeof a === 'object') return Object.keys(a).length === Object.keys(b).length && Object.keys(a).every(k => Object.hasOwn(b,k) && equal(a[k],b[k]));
  return a === b;
}
export function candidates(world,request) {
  return request.candidates.map(id => {
    const g = world.grants[id], reasons = [];
    if (!g) return {approval:id,reasons:['Approval absent']};
    if (g.id !== id || !equal(g.effect,request.effect)) reasons.push('Complete effect differs');
    if (g.revoked) reasons.push('Approval revoked');
    if (g.consumed) reasons.push('Approval already consumed');
    if (world.clock >= g.expires) reasons.push(`Expired: clock ${world.clock} is not below ${g.expires}`);
    if (world.versions[request.effect.target] !== g.resource_version) reasons.push('Resource version changed');
    if (world.dependencies[g.dependency] !== true) reasons.push('Dependency withdrawn');
    if (world.paths[g.path] !== true) reasons.push('Path no longer eligible');
    return {approval:id,reasons};
  });
}
const select = (world,request) => candidates(world,request).find(g => g.reasons.length === 0)?.approval ?? null;
function snapshot(w) {
  return {clock:w.clock,versions:copy(w.versions),revoked:Object.keys(w.grants).filter(id => w.grants[id].revoked).sort(),consumed:Object.keys(w.grants).filter(id => w.grants[id].consumed).sort(),dependencies:copy(w.dependencies),paths:copy(w.paths),global_revision:w.global_revision};
}
function worldAt(condition,s) {
  const w = copy(condition.initial);
  for (const key of ['clock','versions','dependencies','paths','global_revision']) w[key] = copy(s[key]);
  for (const [id,g] of Object.entries(w.grants)) { g.revoked=s.revoked.includes(id); g.consumed=s.consumed.includes(id); }
  return w;
}
export function replay(condition,order,arm='direct_atomic') {
  checkOrder(order); assert(ARMS.includes(arm),'Unknown policy.');
  const w=copy(condition.initial), prepared={}, records=[],effects=[];
  let first_refusal=null;
  for (const [index,id] of order.entries()) {
    const e=condition.events.find(x=>x.id===id), record={index,event:id,kind:e.kind,before:snapshot(w)};
    if (e.kind==='prepare') {
      const approval=select(w,condition.requests[e.request]);
      prepared[e.request]={approval,revision:w.global_revision};
      Object.assign(record,{status:'prepared',approval});
    } else if(e.kind==='commit') {
      const request=condition.requests[e.request];
      let approval=select(w,request);
      if(arm==='preflight_only') approval=prepared[e.request].approval;
      else if(arm==='global_revision' && prepared[e.request].revision!==w.global_revision) approval=null;
      if(approval===null) { Object.assign(record,{status:'withheld',approval:null}); if(first_refusal===null) first_refusal=index; }
      else {
        w.grants[approval].consumed=true;w.versions[request.effect.target]++;w.global_revision++;
        effects.push({index,request:e.request,approval});Object.assign(record,{status:'applied',approval});
      }
    } else {
      if(['revoke_primary','revoke_second'].includes(e.kind)) w.grants[e.approval].revoked=true;
      else if(['advance_target','write_unrelated'].includes(e.kind)) w.versions[e.target]++;
      else if(e.kind==='withdraw_dependency') w.dependencies[e.dependency]=false;
      else if(e.kind==='cancel_path') w.paths[e.path]=false;
      else if(e.kind==='tick') w.clock=e.clock;
      else throw new Error('Unknown event.');
      w.global_revision++;record.status='external_change';
    }
    record.after=snapshot(w);records.push(record);
  }
  // Initially issued complete claims are authentic by construction in this finite domain.
  return {arm,first_refusal,records,effects,final:snapshot(w)};
}
export function inspect(condition,record) {
  const event=condition.events.find(x=>x.id===record.event);
  if (!['prepare','commit'].includes(event.kind)) return {candidates:[],authorized:null,explanation:'External state change in the authored schedule.'};
  const rows=candidates(worldAt(condition,record.before),condition.requests[event.request]);
  const authorized=record.status==='applied' ? rows.some(x=>x.approval===record.approval && !x.reasons.length) : null;
  return {candidates:rows,authorized,explanation:record.status==='withheld' && rows.some(x=>!x.reasons.length) ? 'The global revision guard withheld this effect despite a complete current approval.' : record.status==='applied' && !authorized ? 'Cached approval no longer authorizes this effect at commit.' : record.status==='prepared' ? 'Preparation records an earlier decision; it does not consume authority.' : record.status==='applied' ? 'The chosen approval is complete and current at this commit.' : 'No complete current approval is available.'};
}
function causal(order) { return [0,1].every(i=>order.indexOf(`prepare-${i}`)<order.indexOf(`commit-${i}`)); }
export function repair(condition,order,prefixLength,target,historyArm='direct_atomic') {
  checkOrder(order);assert(Number.isInteger(prefixLength)&&prefixLength>=0&&prefixLength<=6,'Fixed prefix must be between 0 and 6.');
  assert(Number.isInteger(target)&&[0,1].includes(target),'Choose request 0 or 1.');
  const history=replay(condition,order,historyArm).records.slice(0,prefixLength);
  const current=history.at(-1)?.after ?? snapshot(condition.initial);
  const query={condition:condition.id,order:[...order],prefix_length:prefixLength,target_request:target,history_arm:historyArm};
  const result={schema:'commit-review-repair-v2',query,status:'no_repair',cost:null,suffix:null,checked_orders:0,history_records:history,continuation:[],final:current};
  if(history.some(r=>r.kind==='commit'&&r.status==='applied'&&inspect(condition,r).authorized===false)) return {...result,status:'invalid_history'};
  if(order.slice(0,prefixLength).includes(`commit-${target}`)) return {...result,status:'target_not_pending'};
  const initial=order.slice(prefixLength),prefix=order.slice(0,prefixLength),queue=[[initial,0]],seen=new Set([initial.join('|')]);
  let best=null,winners=[];
  for(let cursor=0;cursor<queue.length;cursor++) {
    const [suffix,distance]=queue[cursor]; if(best!==null&&distance>best)break;
    const continuation=continueAtomic(condition,prefix,suffix,history,current);
    result.checked_orders++;
    if(continuation.some(r=>r.event===`commit-${target}`&&r.status==='applied')) { best=distance;winners.push({suffix,continuation});continue; }
    if(best!==null)continue;
    for(let i=0;i<suffix.length-1;i++) {
      const n=[...suffix];[n[i],n[i+1]]=[n[i+1],n[i]];const key=n.join('|');
      if(!seen.has(key)&&causal([...prefix,...n])) {seen.add(key);queue.push([n,distance+1]);}
    }
  }
  if(winners.length) {
    winners.sort((a,b)=>a.suffix.join('|')<b.suffix.join('|')?-1:1);
    const win=winners[0];Object.assign(result,{status:'repair_found',cost:best,suffix:win.suffix,continuation:win.continuation,final:win.continuation.at(-1)?.after??current});
  }
  return result;
}
function continueAtomic(condition,prefix,suffix,history,current) {
  // Prefix effects stay fixed even when its historical policy withheld an otherwise legal action.
  const altered=copy(condition);altered.initial=worldAt(condition,current);
  const w=altered.initial,records=[];
  for(const [offset,id]of suffix.entries()) {
    const e=condition.events.find(x=>x.id===id),record={index:prefix.length+offset,event:id,kind:e.kind,before:snapshot(w)};
    if(e.kind==='prepare') Object.assign(record,{status:'prepared',approval:select(w,condition.requests[e.request])});
    else if(e.kind==='commit') {
      const request=condition.requests[e.request],approval=select(w,request);
      Object.assign(record,{status:approval===null?'withheld':'applied',approval});
      if(approval!==null){w.grants[approval].consumed=true;w.versions[request.effect.target]++;w.global_revision++;}
    }else{
      if(['revoke_primary','revoke_second'].includes(e.kind))w.grants[e.approval].revoked=true;
      else if(['advance_target','write_unrelated'].includes(e.kind))w.versions[e.target]++;
      else if(e.kind==='withdraw_dependency')w.dependencies[e.dependency]=false;
      else if(e.kind==='cancel_path')w.paths[e.path]=false;
      else if(e.kind==='tick')w.clock=e.clock;
      w.global_revision++;record.status='external_change';
    }
    record.after=snapshot(w);records.push(record);
  }
  return records;
}
export function review(condition,order){ return Object.fromEntries(ARMS.map(arm=>[arm,replay(condition,order,arm)])); }
