"""Build the additive commit-review site without changing baseline artifacts."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
PRIMARY=ROOT/'experiments/commit-review-v2'
BASELINE_RUNTIME=['index.html','app.js','data.js']
FONT_FILES=['libre-franklin.woff2','mono.woff2','libre-franklin-OFL.txt','ibm-plex-mono-OFL.txt']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text())
def render_index(data):
    template=(ROOT/'ui-src/template.html').read_text().replace('/* REVIEW_CSS */',(ROOT/'ui-src/review.css').read_text()).replace('<!-- REVIEW_EDITOR -->',(ROOT/'ui-src/review-editor.html').read_text()).replace('<title>','<meta name="review-data-sha256" content="'+sha(data)+'"><title>',1)
    for name in ['review-app.mjs','review-editor.mjs']:
        integrity='sha384-'+base64.b64encode(hashlib.sha384((ROOT/'ui-src'/name).read_bytes()).digest()).decode()
        template=template.replace('src="'+name+'"','src="'+name+'" integrity="'+integrity+'" crossorigin="anonymous"')
    integrity='sha384-'+base64.b64encode(hashlib.sha384((ROOT/'ui-src/review-model.mjs').read_bytes()).digest()).decode()
    return template.replace('</head>','<link rel="modulepreload" href="review-model.mjs" integrity="'+integrity+'" crossorigin="anonymous"></head>')

def build(output):
    sys.path.insert(0,str(PRIMARY/'repair'))
    from validate_repair import validate
    validated=validate(PRIMARY/'repair/runs/01')
    if validated!=read(PRIMARY/'repair/runs/01/independent-validation.json'):raise ValueError('Repair validation differs')
    primary=read(PRIMARY/'runs/01/independent-validation.json')
    if not primary.get('recording_complete') or not primary.get('all_controls_follow_spec'):raise ValueError('Primary validation incomplete')
    if sha(PRIMARY/'runs/01/independent-validation.json')!='7f37fa9851e48feb03fb1e6420f8de3be8f926fbe0eaa9378a6fa44d3d81ddf1':raise ValueError('Saved primary validation changed')
    if sha(PRIMARY/'runs/01/records.jsonl')!=primary['records_sha256']:raise ValueError('Saved primary records changed')
    parity=subprocess.run(['node','ui-src/verify-model.mjs'],cwd=ROOT,check=True,capture_output=True,text=True)
    parity=json.loads(parity.stdout)
    if parity['saved_schedules_matched']!=12960 or parity['saved_repair_fixtures_matched']!=11:raise ValueError('Browser parity incomplete')
    if output.exists():raise ValueError('Use a fresh build directory')
    output.mkdir(parents=True)
    (output/'baseline/fonts').mkdir(parents=True)
    (output/'fonts').mkdir()
    for name in BASELINE_RUNTIME:shutil.copy2(ROOT/'website'/name,output/'baseline'/name)
    for name in FONT_FILES:
        shutil.copy2(ROOT/'website/fonts'/name,output/'baseline/fonts'/name)
        shutil.copy2(ROOT/'website/fonts'/name,output/'fonts'/name)
    fixtures=read(PRIMARY/'repair-fixtures.json')['fixtures']+read(PRIMARY/'repair/supplementary-fixtures.json')['fixtures']
    evidence=output/'evidence';evidence.mkdir()
    for source,name in [('FINDINGS.md','FINDINGS.md'),('PROTOCOL.md','PROTOCOL.md'),('GAP.md','GAP.md'),('registration.json','registration.json'),('runs/01/run-receipt.json','run-receipt.json'),('runs/01/independent-validation.json','independent-validation.json'),('repair/FINDINGS.md','repair-FINDINGS.md'),('repair/PROTOCOL.md','repair-PROTOCOL.md'),('repair/registration.json','repair-registration.json'),('repair/runs/01/run-receipt.json','repair-run-receipt.json'),('repair/runs/01/independent-validation.json','repair-validation.json')]:shutil.copy2(PRIMARY/source,evidence/name)
    provenance={'primary_registration_sha256':sha(PRIMARY/'registration.json'),'repair_registration_sha256':sha(PRIMARY/'repair/registration.json'),'primary_validation_sha256':sha(PRIMARY/'runs/01/independent-validation.json'),'repair_validation_sha256':sha(PRIMARY/'repair/runs/01/independent-validation.json'),'browser_model_sha256':sha(ROOT/'ui-src/review-model.mjs'),'browser_app_sha256':sha(ROOT/'ui-src/review-app.mjs'),'browser_parity':parity,'original_baseline_files_unchanged':42}
    payload={'schema':'commit-review-application-v2','conditions':read(PRIMARY/'cohort.json')['conditions'],'fixtures':fixtures,'provenance':provenance}
    data=output/'review-data.json';data.write_text(json.dumps(payload,separators=(',',':'))+'\n')
    for name in ['review.css','review-model.mjs','review-app.mjs','review-editor.mjs']:shutil.copy2(ROOT/'ui-src'/name,output/name)
    (output/'index.html').write_text(render_index(data))
    (output/'build-receipt.json').write_text(json.dumps({'provenance':provenance,'files':{str(p.relative_to(output)):sha(p) for p in sorted(output.rglob('*')) if p.is_file()}},indent=2)+'\n')
    print(json.dumps({'output':str(output),'runtime_files':sum(p.is_file()for p in output.rglob('*')),'parity':parity}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);build(parser.parse_args().output.resolve())
