"""The command line from end to end, and the numbered cusps. Changed clauses are cited where an older expectation was replaced."""
import json, pathlib, subprocess, sys, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
BASE=('--number','74','--at','2026-12-21T16:24:00+05:30','--lat','18.52','--lon','73.86')

def cli(*args):
    return subprocess.run([sys.executable,str(ROOT/'kp.py'),*args],capture_output=True,text=True)

class TestTable(unittest.TestCase):
    def test_table(self):
        p=cli('table')
        self.assertEqual(p.returncode,0,p.stderr)
        t=json.loads(p.stdout)
        self.assertEqual(len(t),249)
        self.assertEqual((t[0]['start_arcsec'],t[0]['end_arcsec'],t[0]['star_lord'],t[0]['sub_lord']),(0,2800,'Ketu','Ketu'))
        self.assertEqual(t[-1]['end_arcsec'],1296000)
        self.assertEqual(t[21]['end_arcsec'],108000)
        self.assertEqual(t[21]['sub_lord'],t[22]['sub_lord'])
        self.assertEqual((t[62]['start_arcsec'],t[73]['start_arcsec'],t[136]['start_arcsec']),(324000,377600,713200))
        for a,b in zip(t,t[1:]):
            self.assertEqual(a['end_arcsec'],b['start_arcsec'])
    def test_table_agrees_with_the_kernel(self):
        from divisions import table
        from kernel.tables import HORARY
        for r in table():
            k=HORARY[r['number']]
            self.assertEqual([r['start_arcsec'],r['end_arcsec'],*(r[x].lower() for x in ('sign','sign_lord','star_lord','sub_lord'))],
                             [k[x] for x in ('start_arcsec','end_arcsec','sign','sign_lord','star_lord','sub_lord')])

class TestChart(unittest.TestCase):
    def test_all_numbered_cusps(self):
        from divisions import table
        from geometry import numbered_cusps
        for lat in (0,18.52,51.5,-33.86):
            for row in table():
                asc=row['start_arcsec']/3600+23.3
                c,_=numbered_cusps(asc,lat,23.44)
                self.assertAlmostEqual((c[0]-asc+180)%360-180,0,places=7)
                self.assertAlmostEqual((c[6]-c[0])%360,180,places=7)
    def test_chart_state_from_the_sky(self):
        """The Moon and the cusps against Swiss Ephemeris called directly. B3.1, B1.2, K0.8 replace the sidereal mode of the library."""
        import swisseph as swe
        p=cli('chart',*BASE)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads(p.stdout)
        core=d['rasi_bhava_core']
        self.assertEqual(core['ayanamsa_arcsec'],85620+1256)                 # 25 x 50.2388475 = 1255.97
        self.assertEqual(core['cusps'][0]['longitude_arcsec'],377600)
        swe.set_ephe_path(str(ROOT/'_shared/ephe'))
        jd=swe.julday(2026,12,21,10.9)
        for name,body in (('moon',swe.MOON),('sun',swe.SUN),('rahu',swe.MEAN_NODE)):
            x=swe.calc_ut(jd,body,swe.FLG_SWIEPH)[0][0]*3600-core['ayanamsa_arcsec']
            self.assertLessEqual(abs(core['grahas'][name]['longitude_arcsec']-x%1296000),0.51,name)
        self.assertEqual((core['grahas']['ketu']['longitude_arcsec']-core['grahas']['rahu']['longitude_arcsec'])%1296000,648000)
        self.assertFalse(core['grahas']['rahu']['retrograde'])               # K5.1; the old engine said true
        q=cli('chart',*('1' if a=='74' else a for a in BASE))
        self.assertEqual(json.loads(q.stdout)['rasi_bhava_core']['grahas']['moon']['longitude_arcsec'],core['grahas']['moon']['longitude_arcsec'])
    def test_day_lord_changes_at_sunrise(self):
        for hour,expected in (('04:00','sun'),('09:00','moon')):             # R1.1, a Monday
            p=cli('chart','--number','1','--at',f'2026-12-21T{hour}:00+05:30','--lat','18.52','--lon','73.86')
            self.assertEqual(json.loads(p.stdout)['ruling_planets']['roles']['day_lord'],expected)
    def test_record_and_replay(self):
        from kernel import schema
        with tempfile.TemporaryDirectory() as tmp:
            p=cli('chart',*BASE,'--record',tmp,'--include-auxiliary','--dasha-at','2030-01-01T00:00:00+05:30')
            self.assertEqual(p.returncode,0,p.stderr)
            read=lambda n: json.loads((pathlib.Path(tmp)/f'{n}.json').read_text())
            state,facts=read('chart_state'),read('provenance')
            self.assertEqual(json.loads(p.stdout),state)
            for name,value in (('chart_state',state),('derivation_trace',read('derivation_trace')),('chart_inputs',read('inputs')['inputs'])):
                self.assertEqual(schema.errors(value,schema.load(ROOT/f'specs/schemas/{name}.schema.json')),[])
            self.assertEqual(json.loads(cli('replay',str(pathlib.Path(tmp)/'inputs.json')).stdout),state)
            self.assertEqual(json.loads(cli('replay','--trace',str(pathlib.Path(tmp)/'inputs.json')).stdout),read('derivation_trace'))
            self.assertEqual(set(facts['auxiliary_points']),{'Uranus','Neptune','Pluto','Fortune'})
            self.assertEqual({f['de_number'] for f in facts['ephemeris_files']},{441})
            self.assertEqual(facts['lords_on_day']['date'],{'year':2030,'month':1,'day':1})
    def test_chart_as_text(self):
        p=cli('chart','--text','--houses','2,7,11',*BASE)
        self.assertEqual(p.returncode,0,p.stderr)
        for part in ('Number 74: Cancer','Significators of each house','Houses 2, 7, 11: signified by','Ruling planets: ','Badhaka house 11, maraka houses 2, 7','Running: Sun dasha'):
            self.assertIn(part,p.stdout)
    def test_coordinates_take_any_number_of_decimals(self):
        exact=[a+{'18.52':'49999999999999','73.86':'00000000000001'}.get(a,'') for a in BASE]
        a,b=(json.loads(cli('chart',*x).stdout) for x in (BASE,exact))
        self.assertEqual(a['rasi_bhava_core']['grahas'],b['rasi_bhava_core']['grahas'])
        self.assertNotEqual(a['rasi_bhava_core']['cusps'],b['rasi_bhava_core']['cusps'])    # 18 arcseconds of latitude
    def test_nothing_is_judged(self):
        """ADR-0012. No verdict, no chosen date, and no option that asks for one."""
        with tempfile.TemporaryDirectory() as tmp:
            p=cli('chart',*BASE,'--houses','2,7,11','--record',tmp)
            out=p.stdout+cli('chart','--text',*BASE).stdout+''.join(f.read_text() for f in pathlib.Path(tmp).iterdir())
        for word in ('topic','outcome','verdict','promis','denied','conflict','undecided','unobstructed','delayed','event_timing','joint_period','transit','selected','favourable','adverse'):
            self.assertNotIn(word,out.lower())
        for gone in (['ask','--topic','marriage',*BASE],['topics'],['chart',*BASE,'--topic','marriage'],['chart',*BASE,'--horizon','years'],['chart',*BASE,'--person','mother']):
            p=cli(*gone)
            self.assertEqual((p.returncode,p.stdout),(2,''),gone)

class TestRefusals(unittest.TestCase):
    def refused(self,code,*args):
        p=cli('chart',*args)
        self.assertEqual(p.returncode,2)
        state=json.loads(p.stdout)
        self.assertEqual(state['error']['code'],code)
        self.assertEqual(set(state),{'chart_id','lineage_profile','boundary_params','error'})   # K0.5
        self.assertIn(code,p.stderr)
    def test_playbook_errors(self):
        self.refused('HORARY_NUMBER_OUT_OF_RANGE',*('250' if a=='74' else a for a in BASE))
        self.refused('JUDGMENT_HOUSES_INVALID',*BASE,'--houses','2,2')
        self.refused('AYANAMSA_OUT_OF_RANGE',*(a.replace('2026','1839') for a in BASE))
    def test_options_without_a_witness(self):
        """K0.4. Before, each of these chose another astronomical or calendar model."""
        for option in (('--ayanamsa','kp'),('--ayanamsa','vp291'),('--ayanamsa','kp-new'),('--ayanamsa','stellar-fit-v1'),('--ayanamsa-deg','24.1'),
                       ('--cusp-latitude','geocentric'),('--house-frame','apparent-civil'),('--node','true'),('--dasha-year-days','365.25')):
            with self.subTest(option=option):
                self.refused('UNSUPPORTED_BOUNDARY_PARAM',*BASE,*option)
    def test_old_options_that_agree_still_work(self):
        plain=cli('chart',*BASE).stdout
        same=cli('chart',*BASE,'--node','mean','--cusp-latitude','geographic','--house-frame','native')
        self.assertEqual(same.stdout,plain,same.stderr)
    def test_requests_that_are_not_a_chart(self):
        for a,b in (('18.52','89'),('73.86','nan'),('2026-12-21T16:24:00+05:30','2026-12-21T16:24:00')):
            p=cli('chart',*(b if x==a else x for x in BASE))
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(p.stdout,'')

if __name__=='__main__': unittest.main()
