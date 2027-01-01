import json,pathlib,subprocess,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
class TestTiming(unittest.TestCase):
    def test_sunrise_weekday(self):
        for hour,expected in [('04:00','Sun'),('09:00','Moon')]:
            p=subprocess.run([sys.executable,str(ROOT/'kp.py'),'chart','--number','1','--at',f'2026-12-21T{hour}:00+05:30','--lat','18.52','--lon','73.86'],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)['ruling_factors'].get('sunrise_weekday_lord'),expected)
    def test_dasha_at_star_start(self):
        from timing import vimshottari
        d=vimshottari(0,2451545,365.25)
        self.assertEqual([d[k]['lord'] for k in ('mahadasha','antardasha','pratyantardasha')],['Ketu']*3)
        self.assertAlmostEqual(d['mahadasha']['end_jd']-2451545,7*365.25)
        self.assertAlmostEqual(d['antardasha']['end_jd']-2451545,7*7/120*365.25)
        self.assertAlmostEqual(d['pratyantardasha']['end_jd']-2451545,7*7*7/120**2*365.25)
        self.assertEqual(len(d['mahadashas']),9)
    def test_dasha_halfway(self):
        from timing import vimshottari
        d=vimshottari(6+2/3,2451545,365.25)
        self.assertEqual(d['mahadasha']['lord'],'Ketu')
        self.assertAlmostEqual(d['mahadasha']['end_jd']-2451545,3.5*365.25)
        for k in ('antardasha','pratyantardasha'):
            self.assertLessEqual(d[k]['start_jd'],2451545)
            self.assertGreater(d[k]['end_jd'],2451545)
