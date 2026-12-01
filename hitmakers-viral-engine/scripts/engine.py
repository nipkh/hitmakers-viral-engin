"""Deterministic contract checks, heuristic score and append-only learning log.
No model calls, publishing or prediction. Paths are local and user-controlled.
"""
import argparse, json, math, hashlib
from pathlib import Path
from datetime import date
from jsonschema import Draft202012Validator, FormatChecker
BASE=Path(__file__).resolve().parents[1]
def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def finite(value):
    if isinstance(value,float) and not math.isfinite(value): raise ValueError('Non-finite numbers are invalid')
    if isinstance(value,dict):
        for v in value.values(): finite(v)
    if isinstance(value,list):
        for v in value: finite(v)
def schema_check(data,name):
    finite(data)
    schema=read(BASE/'schemas'/name)
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(data)
def validate_output(data):
    schema_check(data,'content-output.schema.json')
    reg={x['concept_id']:x for x in read(BASE/'references/evidence-register.json')}
    idea_ids=[x['id'] for x in data['ideas']]
    if len(idea_ids)!=len(set(idea_ids)): raise ValueError('Duplicate idea IDs')
    if len({x['angle'].strip().casefold() for x in data['ideas']})!=len(idea_ids): raise ValueError('Duplicate angles')
    chosen=[x['idea_id'] for x in data['top_three']]
    if len(set(chosen))!=3 or not set(chosen)<=set(idea_ids): raise ValueError('Invalid top-three references')
    if data['selected_idea_id'] not in chosen: raise ValueError('Selected idea must be in top three')
    for idea in data['ideas']:
        for ref in idea['evidence_ids']:
            if ref not in reg: raise ValueError('Unknown evidence ID: '+ref)
        if idea['origin']=='book_verified':
            if not idea['evidence_ids'] or data['source_status']=='secondary_only' or any(reg[r].get('origin')!='book_verified' or not reg[r].get('audited_pdf_pages') for r in idea['evidence_ids']):
                raise ValueError('Unverified book attribution')
        elif idea['origin']!='design_hypothesis':
            if any(reg[r]['origin']!=idea['origin'] for r in idea['evidence_ids']): raise ValueError('Origin/evidence mismatch')
    if data['source_status']=='full_primary_audited':
        audit=read(BASE/'references/primary-audit.json')
        if not (audit.get('close_read_every_sentence') and audit.get('external_edition_collation')):
            raise ValueError('Full primary audit exceeds recorded scope')
    if data['source_status']!='secondary_only':
        if not any(r.get('origin')=='book_verified' for r in reg.values()): raise ValueError('Primary-source status not supported by register')
    return True
def score(ratings,weights=None):
    expected=read(BASE/'references/weights.json')
    weights=expected if weights is None else weights
    if set(ratings)!=set(expected) or set(weights)!=set(expected): raise ValueError('All nine dimensions required')
    for k,w in weights.items():
        if isinstance(w,bool) or not isinstance(w,(int,float)) or not math.isfinite(w) or w<=0: raise ValueError('Weights must be finite positive numbers')
        v=ratings[k]
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=4): raise ValueError('Ratings must be 0..4 or null')
    value=None if any(v is None for v in ratings.values()) else round(25*sum(ratings[k]*weights[k] for k in expected)/sum(weights.values()),2)
    return {'score':value,'status':'Unvalidated','meaning':'Heuristic comparison, not probability of virality','missing':[k for k,v in ratings.items() if v is None]}
def rates(metrics):
    finite(metrics)
    counters=['reach','impressions','shares','clicks','conversions']
    for k in counters:
        v=metrics.get(k)
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0): raise ValueError('Metrics must be finite nonnegative numbers')
    def div(a,b):
        x,y=metrics.get(a),metrics.get(b)
        return None if x is None or y is None or y==0 else x/y
    return {'share_per_reach':div('shares','reach'),'click_per_impression':div('clicks','impressions'),'conversion_per_click':div('conversions','clicks')}
def learn(record,memory):
    schema_check(record,'memory-record.schema.json')
    memory=Path(memory)
    rows=[] if not memory.exists() else [json.loads(x) for x in memory.read_text(encoding='utf-8').splitlines() if x.strip()]
    for row in rows:
        if row['synthetic']!=record['synthetic']: raise ValueError('Separate synthetic and real memory logs')
        if row['run_id']==record['run_id']:
            if row==record:return {'status':'duplicate_ignored','run_id':record['run_id']}
            raise ValueError('Run ID collision with changed data')
    memory.parent.mkdir(parents=True,exist_ok=True)
    with memory.open('a',encoding='utf-8') as f: f.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n')
    return {'status':'appended','run_id':record['run_id']}
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    v=sub.add_parser('validate');v.add_argument('file');v.add_argument('--input',action='store_true')
    s=sub.add_parser('score');s.add_argument('file');s.add_argument('--weights')
    r=sub.add_parser('rates');r.add_argument('file')
    l=sub.add_parser('learn');l.add_argument('file');l.add_argument('--memory',required=True)
    args=p.parse_args();d=read(args.file)
    try:
        if args.command=='validate':
            schema_check(d,'content-input.schema.json') if args.input else validate_output(d)
            result={'valid':True}
        elif args.command=='score':result=score(d.get('ratings',d),read(args.weights) if args.weights else None)
        elif args.command=='rates':result=rates(d.get('metrics',d))
        else:result=learn(d,args.memory)
        print(json.dumps(result,ensure_ascii=False,allow_nan=False))
    except Exception as exc:
        p.exit(2,str(exc)+'\n')
if __name__=='__main__':main()
