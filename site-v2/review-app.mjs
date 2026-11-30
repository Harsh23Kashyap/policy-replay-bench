import {ARMS,parseOrder,replay,review,repair,inspect} from './review-model.mjs';
const $=id=>document.getElementById(id), names={direct_atomic:'Direct atomic',certificate_atomic:'Certificate atomic',preflight_only:'Cached preflight only',global_revision:'Global revision + atomic'};
const labels={'prepare-0':'Prepare request 0','commit-0':'Commit request 0','prepare-1':'Prepare request 1','commit-1':'Commit request 1',mutate:'External mutation',tick:'Clock advances to 2'};
let data,query,result,planned=null,step=0,timer=null,loading=false,loaded=false,scale=1,motion=!matchMedia('(prefers-reduced-motion: reduce)').matches,undo=null;
const storageKey='policy-replay-review-v2', digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
const bound=[];
function on(el,type,handler){el.addEventListener(type,handler);bound.push({el,id:el.id,type,handler});}
const text=(tag,value,className)=>{const el=document.createElement(tag);el.textContent=value;if(className)el.className=className;return el;};
function stop(){clearInterval(timer);timer=null;if($('play'))$('play').textContent=!motion?(step===6?'Restart at event 1':'Show next event'):step===6?'Replay six events':step>0?'Resume events':'Play six events';}
function fail(message){$('load-status').textContent=message;$('retry').hidden=false;}
async function load(){
  if(loaded||loading)return;loading=true;$('retry').hidden=true;$('load-status').textContent='Loading and checking the registered cohort…';
  try{
    const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),15000);let response;
    try{response=await fetch('review-data.json',{signal:controller.signal,cache:'no-cache'});if(!response.ok)throw new Error(`Cohort request returned ${response.status}.`);const buffer=await response.arrayBuffer();if(buffer.byteLength>3000000)throw new Error('Cohort exceeds the 3 MB limit.');const expected=document.querySelector('meta[name="review-data-sha256"]')?.content;if(!expected||await digest(buffer)!==expected)throw new Error('Cohort digest mismatch.');data=JSON.parse(new TextDecoder().decode(buffer));}finally{clearTimeout(timeout);}
    if(data.schema!=='commit-review-application-v2'||data.conditions.length!==72||data.fixtures.length!==11)throw new Error('Incomplete registered cohort.');
    for(const f of data.fixtures){const option=text('option',f.id.replaceAll('_',' '));option.value=f.id;$('fixture').append(option);}
    for(const c of data.conditions){const option=text('option',c.id.replaceAll('_',' ').replaceAll('--',' / '));option.value=c.id;$('condition').append(option);}
    $('provenance').textContent=JSON.stringify(data.provenance,null,2);$('desk').hidden=false;$('load-status').textContent='Registered cohort verified. Edits and notes remain in this browser.';loaded=true;
    $('fixture').value='move_commit_before_expiry';applyFixture();loadNote();
  }catch(error){fail(`Could not load the workbench: ${error.message} Try again; saved notes have not been changed.`);}finally{loading=false;}
}
function openReview(){ $('workbench').open=true;load(); }
on($('skip-review'),'click',event=>{event.preventDefault();openReview();$('workbench').scrollIntoView();$('workbench').querySelector('summary').focus();});
window.addEventListener('hashchange',()=>{if(location.hash==='#workbench')openReview();});
on($('hero-review'),'click',openReview);on($('open-review'),'click',openReview);on($('workbench'),'toggle',()=>{if($('workbench').open)load();else stop();});on($('retry'),'click',load);
if(location.hash==='#workbench')openReview();
function fixture(){return data.fixtures.find(f=>f.id===$('fixture').value);}
function applyFixture(){const f=fixture();$('condition').value=f.condition;$('order-input').value=f.order.join('\n');$('history').value=f.history_arm;$('prefix').value=f.prefix_length;$('target').value=f.target_request;$('view-arm').value=f.history_arm;evaluate();}
on($('fixture'),'change',applyFixture);on($('reset-query'),'click',applyFixture);
function dirty(){stop();planned=null;$('repair-result').hidden=true;$('outcomes').hidden=true;$('dirty').hidden=false;$('query-error').hidden=true;try{renderOrder(parseOrder($('order-input').value));}catch{$('events').replaceChildren(text('li','Review the event order to see validation errors.'));}}
for(const id of ['condition','order-input','history','prefix','target'])on($(id),'input',dirty);
on($('query'),'submit',event=>{event.preventDefault();evaluate();});
function evaluate(){
  stop();planned=null;step=0;$('repair-result').hidden=true;
  try{
    const order=parseOrder($('order-input').value),condition=data.conditions.find(c=>c.id===$('condition').value);
    if(!condition)throw new Error('Choose a registered condition.');
    query={condition:condition.id,order,prefix_length:Number($('prefix').value),target_request:Number($('target').value),history_arm:$('history').value};
    result=review(condition,order);$('condition-description').textContent=condition.id.replaceAll('_',' ').replaceAll('--',' / ');$('query-error').hidden=true;$('dirty').hidden=true;$('outcomes').hidden=false;renderOrder(order);renderComparison(condition);renderStep();
  }catch(error){$('query-error').textContent=error.message;$('query-error').hidden=false;$('outcomes').hidden=true;$('dirty').hidden=true;}
}
function renderOrder(order){
  $('events').replaceChildren();const boundary=Number($('prefix').value);
  order.forEach((id,index)=>{
    const li=document.createElement('li');if(index<boundary)li.classList.add('fixed');if(index===boundary-1)li.classList.add('boundary');
    li.append(text('span',String(index+1),'small'));const label=text('span',id,'event-name');label.append(text('small',index<boundary?'Fixed past':labels[id]));li.append(label);
    for(const [offset,symbol]of[[-1,'↑'],[1,'↓']]){const b=text('button',symbol);b.type='button';b.setAttribute('aria-label',`Move ${id} ${offset<0?'earlier':'later'}`);b.disabled=index<boundary||index+offset<boundary||index+offset>=6;b.addEventListener('click',()=>{const n=[...order];[n[index],n[index+offset]]=[n[index+offset],n[index]];$('order-input').value=n.join('\n');dirty();});li.append(b);}
    $('events').append(li);
  });
}
function condition(){return data.conditions.find(c=>c.id===query.condition);}
function renderComparison(c){$('comparison').replaceChildren();for(const arm of ARMS){const tr=document.createElement('tr');const th=text('th',names[arm]);th.scope='row';tr.append(th);for(const i of[0,1]){const r=result[arm].records.find(x=>x.event===`commit-${i}`),info=inspect(c,r);tr.append(text('td',`${r.status}${info.authorized===false?' · lacks current authority':''}${r.status==='withheld'&&info.candidates.some(x=>!x.reasons.length)?' · current authority exists':''}`));}$('comparison').append(tr);}}
function renderStep(){
  const arm=$('view-arm').value,records=result[arm].records;
  $('previous').disabled=step===0;$('next').disabled=step===6;$('step-count').textContent=`Event ${step} of 6 · ${names[arm]}`;
  $('direct-steps').replaceChildren();for(let i=1;i<=6;i++){const b=text('button',String(i));b.setAttribute('aria-label',`Show event ${i}: ${query.order[i-1]}`);b.setAttribute('aria-pressed',String(step===i));b.addEventListener('click',()=>{stop();step=i;renderStep();});$('direct-steps').append(b);}
  renderDiagram();
  if(step===0){$('state-title').textContent='Before the first event';$('state-explanation').textContent=`The first ${query.prefix_length} events form the fixed past for repair. Step through this policy, then ask about request ${query.target_request}.`;$('candidate-reasons').replaceChildren();$('state-json').textContent=JSON.stringify(condition().initial,null,2);}
  else{const record=records[step-1],info=inspect(condition(),record);$('state-title').textContent=`${record.event} · ${record.status.replaceAll('_',' ')}`;$('state-explanation').textContent=info.explanation;$('state-explanation').className=info.authorized===false?'bad':'';$('candidate-reasons').replaceChildren(...info.candidates.map(c=>text('p',`${c.approval}: ${c.reasons.length?c.reasons.join('; '):'complete current authority'}`,c.reasons.length?'small':'good')));$('state-json').textContent=JSON.stringify(record,null,2);}
  if(step===6)stop();else if(!motion)$('play').textContent='Show next event';else if(!timer&&$('play').textContent!=='Pause events')$('play').textContent=step>0?'Resume events':'Play six events';
}
function renderDiagram(){
  const svg=$('diagram'),ns='http://www.w3.org/2000/svg';svg.replaceChildren();const add=(tag,attrs,value)=>{const e=document.createElementNS(ns,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);if(value)e.textContent=value;svg.append(e);return e;};
  add('title',{id:'diagram-title'},`Six events; first ${query.prefix_length} fixed. Event ${step} selected. The ordered list provides full names and move controls.`);
  add('path',{d:'M56 52H660',class:'wire',fill:'none'});
  query.order.forEach((id,i)=>{const x=12+i*116;add('rect',{x,y:28,width:108,height:48,rx:3,class:`node${i<query.prefix_length?' past':''}${step===i+1?' active':''}`});add('text',{x:x+54,y:58,'text-anchor':'middle','font-size':17,class:i<query.prefix_length&&step!==i+1?'past-label':''},id.replace('prepare','prep').replace('commit','commit'));add('text',{x:x+54,y:104,'text-anchor':'middle','font-size':15},i<query.prefix_length?'fixed':'future');});
}
on($('view-arm'),'change',()=>{stop();renderStep();});on($('previous'),'click',()=>{stop();step=Math.max(0,step-1);renderStep();});on($('next'),'click',()=>{stop();step=Math.min(6,step+1);renderStep();});on($('restart'),'click',()=>{stop();step=0;renderStep();});
on($('play'),'click',()=>{if(timer){stop();return;}if(!motion){step=step===6?1:Math.min(6,step+1);renderStep();return;}if(step===6)step=0;$('play').textContent='Pause events';step++;renderStep();if(step<6)timer=setInterval(()=>{step++;renderStep();},800);});
function motionState(){stop();$('motion').setAttribute('aria-pressed',String(motion));$('motion').textContent=motion?'Motion on':'Motion off';}motionState();on($('motion'),'click',()=>{motion=!motion;motionState();});matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',event=>{if(event.matches){motion=false;motionState();}});document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});const playbackObserver=new IntersectionObserver(entries=>{if(entries.some(entry=>!entry.isIntersecting))stop();},{threshold:0});playbackObserver.observe($('workbench'));
on($('find-repair'),'click',()=>{stop();planned=repair(condition(),query.order,query.prefix_length,query.target_request,query.history_arm);const box=$('repair-result');box.hidden=false;box.replaceChildren();const messages={repair_found:`Safe continuation found · ${planned.cost} adjacent ${planned.cost===1?'swap':'swaps'}`,no_repair:'No safe continuation in this bounded search',invalid_history:'The fixed past contains an unauthorized effect',target_not_pending:'The selected target already committed in the fixed past'};box.append(text('h3',messages[planned.status]));if(planned.suffix)box.append(text('p',`Keep fixed: ${query.order.slice(0,query.prefix_length).join(' → ')||'(empty prefix)'}`),text('p',`Then: ${planned.suffix.join(' → ')}`));box.append(text('p',`Checked ${planned.checked_orders} causal suffix orders. No authority, payload, expiry, event or past decision was changed.`,'small'));const detail=document.createElement('details');detail.append(text('summary','Exact repair receipt'),text('pre',JSON.stringify(planned,null,2)));box.append(detail);installCopyButtons();});
let notes={},storageProblem=false;
function loadNote(){try{const raw=localStorage.getItem(storageKey);if(raw){const n=JSON.parse(raw);if(n.schema!=='commit-review-notes-v2'||typeof n.note!=='string'||n.note.length>4000)throw new Error('Malformed saved note');notes=n;$('note').value=n.note;}}catch{storageProblem=true;$('note-status').textContent='Saved note is unreadable. Its bytes are retained; saving is disabled. You can still export a new note.';}}
on($('save-note'),'click',()=>{if(storageProblem){$('note-status').textContent='Unreadable saved bytes were retained. Export this note instead.';return;}try{notes={schema:'commit-review-notes-v2',note:$('note').value,updated_utc:new Date().toISOString()};localStorage.setItem(storageKey,JSON.stringify(notes));$('note-status').textContent='Note saved in this browser.';}catch{$('note-status').textContent='Storage is unavailable. Export to keep this note.';}});
on($('remove-note'),'click',()=>{if(storageProblem){$('note-status').textContent='Unreadable saved bytes were retained.';return;}try{undo=localStorage.getItem(storageKey);localStorage.removeItem(storageKey);$('note').value='';$('undo-note').hidden=undo===null;$('note-status').textContent='Saved note removed. Undo is available until this page closes.';}catch{$('note-status').textContent='Could not access browser storage.';}});
on($('undo-note'),'click',()=>{try{if(undo!==null){localStorage.setItem(storageKey,undo);$('note').value=JSON.parse(undo).note;undo=null;$('undo-note').hidden=true;$('note-status').textContent='Saved note restored.';}}catch{$('note-status').textContent='Could not restore the saved note.';}});
function exportReview(kind){const report={schema:'commit-review-export-v2',scope:'Local finite simulation; no real action or deployment safety claim',created_utc:new Date().toISOString(),query,provenance:data.provenance,results:result,repair:planned,note:$('note').value};const value=kind==='json'?JSON.stringify(report,null,2):`# Policy Replay Bench review\n\n${report.scope}\n\n## Query and evidence\n\n\`\`\`json\n${JSON.stringify({query,provenance:report.provenance},null,2)}\n\`\`\`\n\n## Note\n\n${report.note}\n\n## Recorded simulation and current repair\n\n\`\`\`json\n${JSON.stringify({results:result,repair:planned},null,2)}\n\`\`\`\n`;const url=URL.createObjectURL(new Blob([value+'\n'],{type:kind==='json'?'application/json':'text/markdown'}));const a=document.createElement('a');a.href=url;a.download=`policy-review.${kind==='json'?'json':'md'}`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('note-status').textContent=`${kind==='json'?'JSON':'Markdown'} review exported.`;}
on($('export-json'),'click',()=>exportReview('json'));on($('export-md'),'click',()=>exportReview('md'));
on($('theme'),'click',()=>{const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';$('theme').setAttribute('aria-pressed',String(dark));$('theme').textContent=dark?'Light theme':'Dark theme';});
function font(delta){scale=Math.max(1,Math.min(2,Math.round((scale+delta)*10)/10));document.documentElement.style.setProperty('--font-scale',scale);document.documentElement.classList.toggle('large-type',scale>=1.5);$('text-size').textContent=`${Math.round(scale*100)}%`;$('text-down').disabled=scale===1;$('text-up').disabled=scale===2;}
on($('text-down'),'click',()=>font(-.1));on($('text-up'),'click',()=>font(.1));font(0);

document.addEventListener('ui-edit-start',stop);
document.addEventListener('ui-content-restored',()=>{
  stop();
  try{
    for(const b of bound){b.el.removeEventListener(b.type,b.handler);const el=$(b.id);if(el){el.addEventListener(b.type,b.handler);b.el=el;}}
    playbackObserver.disconnect();if($('workbench'))playbackObserver.observe($('workbench'));
    if(loaded)evaluate();
  }catch(error){const status=$('load-status');if(status)status.textContent='The edited page is missing a required control. Reload to restore the original application.';}
});
const copyObserver=new MutationObserver(()=>installCopyButtons());
function installCopyButtons(){for(const pre of document.querySelectorAll('main pre')){if(pre.previousElementSibling?.dataset.copyFor===pre.id&&pre.id)continue;if(!pre.id)pre.id=`receipt-${Math.random().toString(36).slice(2)}`;const b=text('button','Copy receipt');b.type='button';b.dataset.copyFor=pre.id;pre.tabIndex=0;pre.before(b);}}
copyObserver.observe(document.querySelector('main'),{childList:true,subtree:true});installCopyButtons();

document.querySelector('main').addEventListener('click',async event=>{const b=event.target.closest('[data-copy-for]');if(!b||document.querySelector('main').isContentEditable)return;const pre=$(b.dataset.copyFor);if(!pre)return;try{await navigator.clipboard.writeText(pre.textContent);b.textContent='Copied';}catch{b.textContent='Select and copy the receipt below';pre.focus();}});
