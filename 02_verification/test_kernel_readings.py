"""Places where the playbook's words leave room and no vector decides. Each test fixes the reading this engine took; see playbook-conformance.md."""
import copy, json, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from kernel import DEFAULT_BOUNDARY_PARAMS, chart_state
VECTORS=json.loads((ROOT/'tests/golden_vectors.json').read_text())['vectors']

def full():
    """A printed chart with every port."""
    v=next(v for v in VECTORS if 'actual_ascendant_tropical_arcsec' in (v['inputs']['input_ports']['astronomical'] or {})
           and len(v['inputs']['input_ports']['astronomical'].get('grahas',{}))==8 and 'cusps_tropical_arcsec' in v['inputs']['input_ports']['astronomical'])
    return copy.deepcopy(v['inputs'])

class TestReadings(unittest.TestCase):
    def test_member_shows_the_role_that_does_not_count(self):
        """R-02. With four roles, R2.2 still lists every role a member holds."""
        seen=0
        for v in VECTORS:
            r=chart_state({**DEFAULT_BOUNDARY_PARAMS,'ruling_planet_roles':'four'},v['inputs']).get('ruling_planets',{})
            for m in r.get('members',()):
                self.assertEqual('ascendant_star_lord' in m['roles'],r['roles']['ascendant_star_lord']==m['graha'])
                seen+='ascendant_star_lord' in m['roles']
        self.assertGreater(seen,0)
    def test_shapes_without_an_error_code(self):
        """R-05. K0.5 has no code for these, so they are refused before there is a ChartState."""
        inputs=full()
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,inputs,'another_profile')
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,{})
        with self.assertRaises(ValueError): chart_state(DEFAULT_BOUNDARY_PARAMS,{**inputs,'stated_balance':{'lord':'ketu','years':20,'months':0,'days':0}})
    def test_plain_rules_that_no_vector_pins(self):
        """S3.2, K0.5 and B2.3 are clear as written, but a wrong reading of these points passes every vector."""
        params,inputs=DEFAULT_BOUNDARY_PARAMS,full()
        seen=0
        for v in VECTORS:
            s=chart_state(v['boundary_params'],v['inputs'])
            grahas=s.get('rasi_bhava_core',{}).get('grahas',{})
            at=lambda g: grahas[g]['longitude_arcsec']//108000
            casts={g:{7} for g in grahas if g not in ('rahu','ketu')}
            for g,more in (('saturn',{3,10}),('jupiter',{5,9}),('mars',{4,8})): casts.get(g,set()).update(more)
            for h in s.get('significators',{}).get('by_house',()):
                strong={*h['tier_a'],*h['tier_b'],*h['tier_c'],*h['tier_d']}
                weak=[g for g in grahas if g not in h['all'] and any(at(g)==at(t) or (at(g)-at(t))%12+1 in casts.get(t,()) for t in strong)]
                self.assertEqual(h['tier_e'],weak)
                seen+=bool(weak)
        self.assertGreater(seen,0)
        self.assertNotIn('error',chart_state(params,{**inputs,'judgment_houses':[1]}))
        self.assertEqual(chart_state(params,{**inputs,'judgment_houses':[0]})['error']['code'],'JUDGMENT_HOUSES_INVALID')
        port=inputs['input_ports']['astronomical']['cusps_tropical_arcsec']
        port['house_3']=port['house_2']                                                     # a house with no width
        self.assertEqual(chart_state(params,inputs)['error']['code'],'CUSP_ORDER_INVALID')
    def test_order_of_checks(self):
        bad={'input_ports':{'cast':{'horary_number':0},'astronomical':None,'calendrical':{'civil_date':{'year':1,'month':1,'day':1},'weekday':'sunday','before_sunrise':False}},
             'judgment_houses':[]}
        code=lambda p,i: chart_state(p,i)['error']['code']
        self.assertEqual(code({**DEFAULT_BOUNDARY_PARAMS,'node_model':'true'},bad),'UNSUPPORTED_BOUNDARY_PARAM')
        self.assertEqual(code({k:v for k,v in DEFAULT_BOUNDARY_PARAMS.items() if k!='rounding'},bad),'UNSUPPORTED_BOUNDARY_PARAM')
        steps=[('HORARY_NUMBER_OUT_OF_RANGE',lambda i:i['input_ports'].update(cast={'horary_number':1})),
               ('JUDGMENT_HOUSES_INVALID',lambda i:i.update(judgment_houses=[1])),
               ('AYANAMSA_OUT_OF_RANGE',lambda i:i['input_ports']['calendrical']['civil_date'].update(year=1840))]
        for expected,mend in steps:
            self.assertEqual(code(DEFAULT_BOUNDARY_PARAMS,bad),expected)
            mend(bad)
        self.assertNotIn('error',chart_state(DEFAULT_BOUNDARY_PARAMS,bad))

if __name__=='__main__': unittest.main()
