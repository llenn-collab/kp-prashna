import json, math, pathlib, subprocess, sys, unittest
from datetime import datetime
import swisseph as swe
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
class TestEngine(unittest.TestCase):
    def run_cli(self,*args):
        return subprocess.run([sys.executable,str(ROOT/'kp.py'),*args],capture_output=True,text=True)
    def test_table(self):
        p=self.run_cli('table')
        self.assertEqual(p.returncode,0,p.stderr)
        t=json.loads(p.stdout)
        self.assertEqual(len(t),249)
        self.assertEqual((t[0]['start_arcsec'],t[0]['end_arcsec'],t[0]['star_lord'],t[0]['sub_lord']),(0,2800,'Ketu','Ketu'))
        self.assertEqual(t[-1]['end_arcsec'],1296000)
        self.assertEqual(t[21]['end_arcsec'],108000)
        self.assertEqual(t[22]['start_arcsec'],108000)
        self.assertEqual(t[21]['sub_lord'],t[22]['sub_lord'])
        self.assertEqual(t[62]['start_arcsec'],324000)
        self.assertEqual(t[73]['start_arcsec'],377600)
        self.assertEqual(t[136]['start_arcsec'],713200)
        for a,b in zip(t,t[1:]):
            self.assertEqual(a['end_arcsec'],b['start_arcsec'])
    def test_all_numbered_cusps(self):
        from divisions import table, chain
        from engine import numbered_cusps
        for lat in (0,18.52,51.5,-33.86):
            for row in table():
                c,armc=numbered_cusps(row['start_arcsec']/3600,lat,23.3,23.44)
                self.assertAlmostEqual(c[0],row['start_arcsec']/3600,places=8)
                self.assertEqual(chain(c[0])['sub_lord'],row['sub_lord'])
                self.assertAlmostEqual((c[6]-c[0])%360,180,places=7)
    def test_actual_planets(self):
        args=('chart','--number','74','--at','2026-12-21T16:24:00+05:30','--lat','18.52','--lon','73.86')
        p=self.run_cli(*args)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads(p.stdout)
        self.assertAlmostEqual(d['cusps'][0]['longitude'],104+53/60+20/3600,places=8)
        self.assertEqual(d['cusps'][0]['sub_lord'],'Jupiter')
        jd=swe.julday(2026,12,21,10.9)
        swe.set_ephe_path(str(ROOT/'_shared/ephe'))
        swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
        moon=swe.calc_ut(jd,swe.MOON,swe.FLG_SWIEPH|swe.FLG_SIDEREAL|swe.FLG_SPEED)[0][0]
        self.assertAlmostEqual(d['planets']['Moon']['longitude'],moon,places=7)
        self.assertAlmostEqual((d['planets']['Ketu']['longitude']-d['planets']['Rahu']['longitude'])%360,180,places=8)
        self.assertEqual(len(d['cusps']),12)
        self.assertEqual(len(d['planets']),9)
        self.assertEqual(len(d['significators']),12)
        self.assertGreater(d['dasha_balance']['remaining_years'],0)
        p2=self.run_cli(*[('1' if a=='74' else a) for a in args])
        self.assertEqual(json.loads(p2.stdout)['planets']['Moon']['longitude'],d['planets']['Moon']['longitude'])
    def test_invalid(self):
        base=('chart','--number','1','--at','2026-12-21T16:24:00+05:30','--lat','18.52','--lon','73.86')
        for a,b in [('1','250'),('18.52','89'),('73.86','nan'),('2026-12-21T16:24:00+05:30','2026-12-21T16:24:00')]:
            p=self.run_cli(*[b if x==a else x for x in base])
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(p.stdout,'')
if __name__=='__main__': unittest.main()

