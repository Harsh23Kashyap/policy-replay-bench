const $=id=>document.getElementById(id),root=$('ui-content'),bar=$('ui-edit-bar'),modal=$('ui-editor-modal');
let editing=false,snapshot='',styles='',values=[],disabled=[],contentCache='',styleCache='',tab='content';
function start(){if(editing){cancel();return;}document.dispatchEvent(new Event('ui-edit-start'));editing=true;snapshot=root.innerHTML;styles=$('ui-page-styles').textContent;values=[...root.querySelectorAll('input,textarea,select')].map(el=>({id:el.id,value:el.value}));disable();root.contentEditable='true';bar.hidden=false;root.style.outline='2px dashed var(--accent)';$('edit-btn').setAttribute('aria-pressed','true');}
function disable(){disabled=[...root.querySelectorAll('button,input,select,textarea')].map(el=>({el,value:el.dataset.reviewDisabled===undefined?el.disabled:el.dataset.reviewDisabled==='true'}));for(const {el,value}of disabled){el.dataset.reviewDisabled=String(value);el.disabled=true;}}
function restoreValues(){for(const {id,value}of values){const el=$(id);if(el)el.value=value;}}
function finish(){root.contentEditable='false';root.style.outline='';bar.hidden=true;editing=false;for(const {el,value}of disabled){el.disabled=value;delete el.dataset.reviewDisabled;}restoreValues();document.dispatchEvent(new Event('ui-content-restored'));$('edit-btn').setAttribute('aria-pressed','false');$('edit-btn').focus();}
function cancel(){root.innerHTML=snapshot;$('ui-page-styles').textContent=styles;finish();}
$('edit-btn').addEventListener('click',start);$('edit-save').addEventListener('click',finish);$('edit-cancel').addEventListener('click',cancel);
for(const button of bar.querySelectorAll('[data-command]'))button.addEventListener('click',()=>document.execCommand(button.dataset.command));
$('edit-source').addEventListener('click',()=>{contentCache=root.innerHTML;styleCache=$('ui-page-styles').textContent;tab='content';update();modal.showModal();$('source-area').focus();});
function remember(){if(tab==='content')contentCache=$('source-area').value;else styleCache=$('source-area').value;}
function update(){$('source-area').value=tab==='content'?contentCache:styleCache;$('source-content').setAttribute('aria-pressed',String(tab==='content'));$('source-css').setAttribute('aria-pressed',String(tab==='styles'));}
for(const [id,value]of[['source-content','content'],['source-css','styles']])$(id).addEventListener('click',()=>{remember();tab=value;update();});
$('source-apply').addEventListener('click',()=>{remember();root.innerHTML=contentCache;$('ui-page-styles').textContent=styleCache;restoreValues();disable();modal.close();});
$('edit-download').addEventListener('click',()=>{
  const clone=document.documentElement.cloneNode(true);
  clone.querySelector('#ui-content').contentEditable='false';
  for(const selector of ['script','#ui-toolbar','#ui-edit-bar','#ui-editor-modal'])for(const el of clone.querySelectorAll(selector))el.remove();
  const current=[...document.querySelectorAll('input,select,textarea')],copied=[...clone.querySelectorAll('input,select,textarea')];
  for(let i=0;i<copied.length;i++){const el=copied[i],value=current.find(x=>x.id===el.id)?.value??el.value;const p=document.createElement('pre');p.textContent=value;el.replaceWith(p);}
  for(const el of clone.querySelectorAll('button'))el.remove();
  for(const el of clone.querySelectorAll('[data-review-disabled]'))el.removeAttribute('data-review-disabled');
  const base=document.createElement('base');base.href=location.href;clone.querySelector('head').prepend(base);
  const note=document.createElement('p');note.className='section';note.textContent='Static edited snapshot. Open the original page to run a schedule review. Scientific source files remain unchanged.';clone.querySelector('body').prepend(note);
  const blob=new Blob(['<!doctype html>\n'+clone.outerHTML],{type:'text/html'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='policy-replay-edited.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});

document.addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='e'){event.preventDefault();start();}else if(event.key==='Escape'&&editing&&!modal.open){event.preventDefault();cancel();}});
root.addEventListener('click',event=>{if(editing&&event.target.closest('a'))event.preventDefault();},true);
const tools=$('ui-toolbar'),handle=$('drag-handle');let origin=null;
handle.addEventListener('pointerdown',event=>{origin={x:event.clientX,y:event.clientY,left:tools.offsetLeft,top:tools.offsetTop};handle.setPointerCapture(event.pointerId);});
function position(x,y){tools.style.left=Math.max(8,Math.min(innerWidth-tools.offsetWidth-8,x))+'px';tools.style.top=Math.max(8,Math.min(innerHeight-tools.offsetHeight-8,y))+'px';tools.style.bottom='auto';tools.style.right='auto';}
handle.addEventListener('pointermove',event=>{if(origin)position(origin.left+event.clientX-origin.x,origin.top+event.clientY-origin.y);});handle.addEventListener('pointerup',()=>origin=null);
handle.addEventListener('keydown',event=>{const delta={ArrowLeft:[-16,0],ArrowRight:[16,0],ArrowUp:[0,-16],ArrowDown:[0,16]}[event.key];if(delta){event.preventDefault();position(tools.offsetLeft+delta[0],tools.offsetTop+delta[1]);}});

$('tool-toggle').addEventListener('click',()=>{const closed=$('ui-toolbar').classList.toggle('tools-collapsed');$('tool-toggle').setAttribute('aria-expanded',String(!closed));$('tool-toggle').setAttribute('aria-label',closed?'Show page tools':'Hide page tools');$('tool-toggle').textContent=closed?'Tools':'Close tools';});

window.addEventListener('resize',()=>{if(tools.style.left)position(tools.offsetLeft,tools.offsetTop);});
