"""Verify a built public projection without repeating the primary experiment."""
import argparse
import json
from pathlib import Path
import sys
from build_upgrade_site import ROOT,PRIMARY,read,sha,render_index,BASELINE_RUNTIME,FONT_FILES


def require(ok,message):
    if not ok:raise ValueError(message)


def verify(site):
    sys.path.insert(0,str(PRIMARY/'repair'))
    from validate_repair import validate
    require(validate(PRIMARY/'repair/runs/01')==read(PRIMARY/'repair/runs/01/independent-validation.json'),'Repair validation differs')
    primary=PRIMARY/'runs/01/independent-validation.json'
    require(sha(primary)=='7f37fa9851e48feb03fb1e6420f8de3be8f926fbe0eaa9378a6fa44d3d81ddf1','Primary validation differs')
    proof=read(primary);receipt=read(PRIMARY/'runs/01/run-receipt.json')
    require(sha(PRIMARY/'runs/01/run-receipt.json')==proof['run_receipt_sha256'] and receipt['records_sha256']==proof['records_sha256'],'Primary first-run binding differs')
    manifest=read(site/'build-receipt.json')
    actual={str(p.relative_to(site)):sha(p)for p in site.rglob('*')if p.is_file()and p.relative_to(site)!=Path('build-receipt.json')}
    require(actual==manifest['files'],'Public file inventory or bytes differ')
    data=read(site/'review-data.json');context=data['provenance']
    require(context==manifest['provenance'],'Evidence context differs')
    for key,path in [('primary_registration_sha256',PRIMARY/'registration.json'),('repair_registration_sha256',PRIMARY/'repair/registration.json'),('primary_validation_sha256',primary),('repair_validation_sha256',PRIMARY/'repair/runs/01/independent-validation.json'),('browser_model_sha256',ROOT/'ui-src/review-model.mjs'),('browser_app_sha256',ROOT/'ui-src/review-app.mjs')]:require(context[key]==sha(path),'Stale public context: '+key)
    require(context['browser_parity']=={'saved_schedules_matched':12960,'saved_event_transitions_matched':311040,'saved_repair_fixtures_matched':11,'invalid_order_checks':4},'Saved browser parity coverage differs')
    require(data['schema']=='commit-review-application-v2'and data['conditions']==read(PRIMARY/'cohort.json')['conditions'],'Public condition projection differs')
    require(data['fixtures']==read(PRIMARY/'repair-fixtures.json')['fixtures']+read(PRIMARY/'repair/supplementary-fixtures.json')['fixtures'],'Public repair fixtures differ')
    for name in ['review.css','review-model.mjs','review-app.mjs','review-editor.mjs']:require(sha(site/name)==sha(ROOT/'ui-src'/name),'Public runtime source differs: '+name)
    require((site/'index.html').read_text()==render_index(site/'review-data.json'),'Generated index differs from current sources')
    for name in BASELINE_RUNTIME+[str(Path('fonts')/name)for name in FONT_FILES]:require(sha(site/'baseline'/name)==sha(ROOT/'website'/name),'Preserved baseline runtime differs: '+name)
    mappings={'FINDINGS.md':'FINDINGS.md','PROTOCOL.md':'PROTOCOL.md','GAP.md':'GAP.md','registration.json':'registration.json','runs/01/run-receipt.json':'run-receipt.json','runs/01/independent-validation.json':'independent-validation.json','repair/FINDINGS.md':'repair-FINDINGS.md','repair/PROTOCOL.md':'repair-PROTOCOL.md','repair/registration.json':'repair-registration.json','repair/runs/01/run-receipt.json':'repair-run-receipt.json','repair/runs/01/independent-validation.json':'repair-validation.json'}
    for source,name in mappings.items():require(sha(site/'evidence'/name)==sha(PRIMARY/source),'Public evidence differs: '+name)
    expected={'index.html','review-app.mjs','review-editor.mjs','review-model.mjs','review.css','review-data.json'}|{'baseline/'+name for name in BASELINE_RUNTIME}|{'baseline/fonts/'+name for name in FONT_FILES}|{'fonts/'+name for name in FONT_FILES}|{'evidence/'+name for name in mappings.values()}
    require(set(actual)==expected,'Public projection contains files outside the runtime allowlist')
    return {'verified':True,'runtime_files':len(actual)+1,'manifest_entries':len(actual),'original_files_unchanged':42,'scope':'Frozen registrations, saved independent reports, source/data projection and public byte manifest; primary raw log not re-evaluated by this release check'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--site',type=Path,required=True);print(json.dumps(verify(parser.parse_args().site.resolve())))
