"""Places where the playbook's words leave room and no vector decides. Each test fixes the reading this engine took; see playbook-conformance.md."""
import copy, json, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from kernel import DEFAULT_BOUNDARY_PARAMS, chart_state
VECTORS=json.loads((ROOT/'tests/golden_vectors.json').read_text())['vectors']

def full(**question):
    """A printed chart with every port, and another question."""
    v=next(v for v in VECTORS if 'actual_ascendant_tropical_arcsec' in (v['inputs']['input_ports']['astronomical'] or {})
           and len(v['inputs']['input_ports']['astronomical'].get('grahas',{}))==8 and 'cusps_tropical_arcsec' in v['inputs']['input_ports']['astronomical'])
    inputs=copy.deepcopy(v['inputs'])
    if question: inputs['question']=question
    return inputs

class TestReadings(unittest.TestCase):
    def test_motion_none_is_not_tested(self):
        """R-01. Q2.3 lists denied, delayed and clear; the schema and glossary also have not_tested."""
        d=chart_state(DEFAULT_BOUNDARY_PARAMS,full(topic='raid'))['topic_judgment']['deciders']
        self.assertIn('not_tested',[x['motion'] for x in d])
    def test_member_shows_the_role_that_does_not_count(self):
        """R-02. With four roles, R2.2 still lists every role a member holds."""
        seen=0
        for v in VECTORS:
            r=chart_state({**DEFAULT_BOUNDARY_PARAMS,'ruling_planet_roles':'four'},v['inputs']).get('ruling_planets',{})
            for m in r.get('members',()):
                self.assertEqual('ascendant_star_lord' in m['roles'],r['roles']['ascendant_star_lord']==m['graha'])
                seen+='ascendant_star_lord' in m['roles']
        self.assertGreater(seen,0)
    def test_event_date_outside_the_dashas(self):
        """R-04. Q2.8 says what follows without an event_date, not for one outside the 120 years."""
        q=chart_state(DEFAULT_BOUNDARY_PARAMS,full(topic='competitive_examination',event_date={'year':2500,'month':1,'day':1}))['topic_judgment']
        self.assertEqual(q['outcome'],'NOT_JUDGED')
        self.assertNotIn('lords_at_date',q)
    def test_shapes_without_an_error_code(self):
        """R-05. K0.5 has no code for these, so they are refused before there is a ChartState."""
        inputs=full()
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,inputs,'another_profile')
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,{})
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,{**inputs,'stated_balance':{'lord':'ketu','years':20,'months':0,'days':0}})
    def test_order_of_checks(self):
        bad={'input_ports':{'cast':{'horary_number':0},'astronomical':None,'calendrical':{'civil_date':{'year':1,'month':1,'day':1},'weekday':'sunday','before_sunrise':False}},
             'judgment_houses':[],'question':{'topic':'x','person':'x','base_house':0}}
        code=lambda p,i: chart_state(p,i)['error']['code']
        self.assertEqual(code({**DEFAULT_BOUNDARY_PARAMS,'node_model':'true'},bad),'UNSUPPORTED_BOUNDARY_PARAM')
        self.assertEqual(code({k:v for k,v in DEFAULT_BOUNDARY_PARAMS.items() if k!='rounding'},bad),'UNSUPPORTED_BOUNDARY_PARAM')
        steps=[('HORARY_NUMBER_OUT_OF_RANGE',lambda i:i['input_ports'].update(cast={'horary_number':1})),
               ('JUDGMENT_HOUSES_INVALID',lambda i:i.update(judgment_houses=[1])),
               ('TOPIC_UNKNOWN',lambda i:i['question'].update(topic='marriage')),
               ('PERSON_UNKNOWN',lambda i:i['question'].update(person='mother')),
               ('BASE_HOUSE_INVALID',lambda i:i['question'].update(base_house=4)),
               ('AYANAMSA_OUT_OF_RANGE',lambda i:i['input_ports']['calendrical']['civil_date'].update(year=1840))]
        for expected,mend in steps:
            self.assertEqual(code(DEFAULT_BOUNDARY_PARAMS,bad),expected)
            mend(bad)
        self.assertNotIn('error',chart_state(DEFAULT_BOUNDARY_PARAMS,bad))

if __name__=='__main__': unittest.main()
