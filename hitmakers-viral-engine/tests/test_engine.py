import sys, unittest, copy, tempfile, json, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import engine
class ContractTests(unittest.TestCase):
    def setUp(self):
        self.samples=[engine.read(p) for p in (engine.BASE/'examples').glob('*.json') if not p.name.endswith('-input.json') and p.name!='synthetic-memory-record.json']
    def test_five_generation_scenarios(self):
        self.assertEqual(len(self.samples),5)
        for sample in self.samples:
            with self.subTest(topic=sample['topic']):self.assertTrue(engine.validate_output(sample))
    def test_five_input_scenarios(self):
        files=list((engine.BASE/'examples').glob('*-input.json'));self.assertEqual(len(files),5)
        for p in files:engine.schema_check(engine.read(p),'content-input.schema.json')
    def test_empty_topic_rejected(self):
        with self.assertRaises(Exception):engine.schema_check({'topic':''},'content-input.schema.json')
    def test_bad_date_rejected(self):
        with self.assertRaises(Exception):engine.schema_check({'topic':'x','publishing_date':'2026-02-30'},'content-input.schema.json')
    def test_unknown_evidence(self):
        d=copy.deepcopy(self.samples[0]);d['ideas'][0]['evidence_ids']=['FAKE']
        with self.assertRaises(ValueError):engine.validate_output(d)
    def test_false_book_attribution(self):
        d=copy.deepcopy(self.samples[0]);d['ideas'][0]['origin']='book_verified';d['source_status']='secondary_only'
        with self.assertRaises(ValueError):engine.validate_output(d)
    def test_false_primary_status(self):
        d=copy.deepcopy(self.samples[0]);d['source_status']='full_primary_audited'
        with self.assertRaises(ValueError):engine.validate_output(d)
    def test_duplicate_and_missing_ids(self):
        for mode in ('duplicate','missing','short'):
            d=copy.deepcopy(self.samples[0])
            if mode=='duplicate':d['ideas'][1]['id']=d['ideas'][0]['id']
            elif mode=='missing':d['top_three'][0]['idea_id']='absent'
            else:d['ideas']=d['ideas'][:9]
            with self.assertRaises(Exception):engine.validate_output(d)
    def test_score_bounds_and_missing(self):
        keys=engine.read(engine.BASE/'references/weights.json')
        for rating,expected in [(0,0),(2,50),(4,100)]:self.assertEqual(engine.score(dict.fromkeys(keys,rating))['score'],expected)
        d=dict.fromkeys(keys,2);d[next(iter(d))]=None;self.assertIsNone(engine.score(d)['score'])
    def test_score_bad_values_and_weights(self):
        keys=engine.read(engine.BASE/'references/weights.json')
        for bad in [-1,5,True,float('nan'),float('inf')]:
            d=dict.fromkeys(keys,2);d[next(iter(d))]=bad
            with self.assertRaises(ValueError):engine.score(d)
        w=dict(keys);w[next(iter(w))]=0
        with self.assertRaises(ValueError):engine.score(dict.fromkeys(keys,2),w)
    def test_rates_missing_zero_and_known(self):
        self.assertIsNone(engine.rates({'shares':0,'reach':0})['share_per_reach'])
        self.assertIsNone(engine.rates({'reach':10})['share_per_reach'])
        self.assertEqual(engine.rates({'shares':5,'reach':100})['share_per_reach'],.05)
        with self.assertRaises(ValueError):engine.rates({'reach':-1})
    def test_rates_with_optional_retention_and_follower_decline(self):
        self.assertEqual(engine.rates({'shares':5,'reach':100,'retention':{'value':.5,'definition':'at 3 seconds','cohort':'starters'},'follower_growth':-2})['share_per_reach'],.05)
    def test_learning_idempotency_collision_and_separation(self):
        rec=engine.read(engine.BASE/'examples/synthetic-memory-record.json')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'memory.jsonl'
            self.assertEqual(engine.learn(rec,p)['status'],'appended')
            self.assertEqual(engine.learn(rec,p)['status'],'duplicate_ignored')
            self.assertEqual(len(p.read_text(encoding='utf-8').splitlines()),1)
            changed=copy.deepcopy(rec);changed['finding']='different'
            with self.assertRaises(ValueError):engine.learn(changed,p)
            changed=copy.deepcopy(rec);changed['run_id']='real';changed['synthetic']=False
            with self.assertRaises(ValueError):engine.learn(changed,p)
    def test_book_locator_required(self):
        from unittest.mock import patch
        d=copy.deepcopy(self.samples[0]);d['ideas'][0]['origin']='book_verified';d['ideas'][0]['evidence_ids']=['CH01']
        self.assertTrue(engine.validate_output(d))
        original=engine.read
        def missing_locator(path):
            value=original(path)
            if Path(path).name=='evidence-register.json':
                for row in value:row.pop('audited_pdf_pages',None)
            return value
        with patch.object(engine,'read',side_effect=missing_locator):
            with self.assertRaises(ValueError):engine.validate_output(d)
    def test_primary_inventory(self):
        rows=engine.read(engine.BASE/'references/page-inventory.json')
        self.assertEqual([r['pdf_page'] for r in rows],list(range(1,390)))
        self.assertTrue(all(r['rendered'] for r in rows))
        register=engine.read(engine.BASE/'references/evidence-register.json')
        for r in register:
            if r['origin']=='book_verified':
                self.assertEqual(r['source_id'],'S3')
                self.assertTrue(r['audited_pdf_pages'])
                self.assertTrue(all(1<=n<=389 for n in r['audited_pdf_pages']))
    def test_evidence_schema(self):
        rows=engine.read(engine.BASE/'references/evidence-register.json')
        engine.schema_check(rows,'evidence-register.schema.json')
        rows[0].pop('audited_pdf_pages')
        with self.assertRaises(Exception):engine.schema_check(rows,'evidence-register.schema.json')
    def test_schema_integrity(self):
        from jsonschema import Draft202012Validator
        for path in (engine.BASE/'schemas').glob('*.json'):Draft202012Validator.check_schema(engine.read(path))
if __name__=='__main__':unittest.main(verbosity=2)
