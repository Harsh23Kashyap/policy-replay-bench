from pathlib import Path

root = Path(__file__).resolve().parents[1]
page = (root / 'website/index.html').read_text().replace('<head>', '<head><base href="/">', 1)
audit = '''<script src="qa/axe.min.js"></script><script>
window.addEventListener('DOMContentLoaded',async()=>{
try {
const result=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','best-practice']}});
const output=document.createElement('pre');output.id='audit-output';output.textContent=JSON.stringify({version:axe.version,violations:result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),passes:result.passes.length,incomplete:result.incomplete.map(v=>({id:v.id,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary,checks:n.any.map(c=>c.message)}))}))},null,2);document.body.append(output);
}catch(e){const output=document.createElement('pre');output.id='audit-output';output.textContent=e.stack;document.body.append(output);}
});</script>'''
(root / 'website/qa/audit.html').write_text(page.rsplit('</body>', 1)[0] + audit + '</body></html>')
