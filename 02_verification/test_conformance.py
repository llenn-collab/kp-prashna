"""The playbook's vectors and invariants, and checks on the runner itself: it has to notice a wrong engine."""
import copy, hashlib, json, pathlib, re, subprocess, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'01_calculation'),str(ROOT/'02_verification')]
import conformance
from kernel import chart_state, schema, tables

class TestConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite=json.loads(conformance.VECTORS.read_text())
        cls.report=conformance.run()
    def test_every_vector(self):
        v=self.report['vectors']
        self.assertEqual(v['failures'],[])
        self.assertEqual((v['vectors'],v['vectors_passing'],v['chart_ids_matching'],v['schemas_clean']),(1139,)*4)
        self.assertEqual(v['values_passing'],v['values'])
    def test_every_invariant(self):
        i=self.report['invariants']
        self.assertEqual(i['failures'],[])
        self.assertEqual((i['invariants'],i['invariants_passing']),(26,26))
        self.assertEqual(self.report['random_charts']['failures'],[])

class TestTheRunner(unittest.TestCase):
    """A green run means little if the runner cannot go red."""
    def test_a_changed_expectation_is_noticed(self):
        vectors=json.loads(conformance.VECTORS.read_text())['vectors']
        plain=lambda *a: (chart_state(*a),[])
        kinds={}
        for v in vectors:
            for p,e in v['expected'].items():
                kinds.setdefault(e.get('match'),(v,p))
        self.assertEqual(set(kinds),{None,'contains','excludes','contains_objects','excludes_objects','absent'})
        for how,(v,p) in kinds.items():
            bad=copy.deepcopy(v)
            bad['expected'][p]={'match':'absent'} if how!='absent' else {'value':0}
            self.assertEqual(conformance.run_vectors([v],plain)[0]['vectors_passing'],1,how)
            self.assertEqual(conformance.run_vectors([bad],plain)[0]['vectors_passing'],0,how)
    def test_match_rules(self):
        m=lambda got,how,want: conformance.matches(got,{'match':how,'value':want} if how else {'value':want})
        self.assertFalse(m(1,None,True))
        self.assertTrue(m([1,2],'contains',[2])); self.assertFalse(m([1],'contains',[1,2])); self.assertFalse(m([1],'excludes',[1]))
        self.assertTrue(m([{'a':1,'b':2}],'contains_objects',[{'a':1}])); self.assertFalse(m([{'a':1}],'excludes_objects',[{'a':1}]))
        self.assertFalse(m(conformance.MISSING,'excludes',[1]))
    def test_invariants_go_red(self):
        v=next(v for v in json.loads(conformance.VECTORS.read_text())['vectors'] if 'question' in v['inputs']
               and 'actual_ascendant_tropical_arcsec' in (v['inputs']['input_ports']['astronomical'] or {}))
        good=chart_state(v['boundary_params'],v['inputs'],v['lineage_profile'])
        def broken(name,change):
            s=copy.deepcopy(good); change(s)
            self.assertFalse(conformance.CHART_INVARIANTS[name](s,v['inputs'],v['boundary_params']),name)
        broken('INV-05',lambda s:s['rasi_bhava_core']['cusps'][7].update(longitude_arcsec=5))
        broken('INV-07',lambda s:s['rasi_bhava_core']['grahas']['ketu'].update(longitude_arcsec=5))
        broken('INV-10',lambda s:s['vimshottari_dasha']['dashas'][1]['bhuktis'][2]['antaras'][3].update(end={'year':1,'month':1,'day':1}))
        broken('INV-12',lambda s:s['significators']['by_graha'].update(sun=[]))
        broken('INV-13',lambda s:s['significators']['by_house'][0].update(tier_e=s['significators']['by_house'][0]['all']))
        broken('INV-15',lambda s:s['rasi_bhava_core']['grahas']['rahu'].update(retrograde=True))
        broken('INV-16',lambda s:s['ruling_planets'].update(fruitful=[]))
        broken('INV-18',lambda s:s.update(chart_id='sha256:'+'0'*64))
        broken('INV-19',lambda s:s.update(formula='x'))
        broken('INV-21',lambda s:s['badhaka_maraka'].update(maraka_houses=[1,2]))
        broken('INV-25',lambda s:s['topic_judgment'].update(outcome='DENIED',delayed=True))
    def test_schema_checker(self):
        s=schema.load(ROOT/'specs/schemas/chart_inputs.schema.json')
        good={'input_ports':{'cast':{'horary_number':5},'astronomical':None,'calendrical':None}}
        self.assertEqual(schema.errors(good,s),[])
        for bad in ({},{**good,'x':1},{'input_ports':{**good['input_ports'],'cast':{'horary_number':True}}},{**good,'question':{}},
                    {**good,'question':{'topic':'x','horizon':'soon'}}):
            self.assertTrue(schema.errors(bad,s),bad)
        with self.assertRaises(NotImplementedError):
            schema.errors(1,{'multipleOf':2})

class TestTables(unittest.TestCase):
    def test_json_was_made_from_these_yaml_files(self):
        for name,digest in tables.DATA['sources'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,f'{name} changed: run _tools/build_tables.py')
    def test_json_equals_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest('PyYAML is not installed')
        p=subprocess.run([sys.executable,str(ROOT/'_tools/build_tables.py'),'--check'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
    def test_every_rule_the_trace_cites_has_a_source(self):
        cited=set(re.findall(r"log\.add\('([A-Z]\d+\.\d+)'|self\.add\('([A-Z]\d+\.\d+)'",(ROOT/'01_calculation/kernel/trace.py').read_text()))
        self.assertTrue(cited)
        for a,b in cited:
            self.assertIn(a or b,tables.CLAUSE_SOURCES)

class TestKernelIsPure(unittest.TestCase):
    def test_no_float_clock_network_or_ephemeris(self):
        """K0.1 and the exact-arithmetic rule at the top of core_kernel.md."""
        for path in (ROOT/'01_calculation/kernel').glob('*.py'):
            text=path.read_text()
            self.assertIsNone(re.search(r'^\s*(import|from) (datetime|time|random|os|socket|urllib|math|swisseph|ephemeris)\b',text,re.M),path.name)
            self.assertIsNone(re.search(r'(?<![\w.\'"])\d+\.\d+(?![\w.\'"])|\bfloat\(',re.sub(r'""".*?"""|#.*|\'[^\'\n]*\'',' ',text,flags=re.S)),path.name)

if __name__=='__main__': unittest.main()
