"""Check the actual supplied references without pretending their query time is known."""
from datetime import datetime,timezone
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'01_calculation'),str(ROOT/'_tools')]
from compare_holdouts import load,query_window,inferred_moon
from vimshottari import vimshottari
class HoldoutEvidence(unittest.TestCase):
    def test_correct_london_coordinates_and_historical_current_lords(self):
        a,b,c,d=load()
        self.assertEqual((a['lat'],a['lon']),(51.50853,-.12574))
        self.assertEqual(b['dasha']['mahadasha']['lord'],'Mars')
        self.assertEqual(inferred_moon(b)['first_md_lord'],'Mercury')
        self.assertEqual(c['dasha']['antardasha']['lord'],'Mercury')
        self.assertIsNone(query_window(d))
        windows=[query_window(f) for f in (a,b,c)]
        self.assertEqual(max(w[0] for w in windows).astimezone(timezone.utc).isoformat(),'2026-12-26T08:25:00+00:00')
        self.assertEqual(min(w[1] for w in windows).astimezone(timezone.utc).isoformat(),'2026-12-26T09:42:16+00:00')
    def test_reference_gate_reports_missing_and_near_miss(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'report.json'
            p=subprocess.run([sys.executable,str(ROOT/'_tools/compare_holdouts.py'),'--output',str(out),'--chart-dir',str(Path(tmp)/'charts')],capture_output=True,text=True)
            self.assertEqual(p.returncode,1,p.stderr)
            r=json.loads(out.read_text())
            self.assertFalse(r['strict_full_pass'])
            self.assertFalse(r['reference_captures_known'])
            for f in r['cases']:
                self.assertEqual(f['classical_lord_chain_matches'],84)
                self.assertEqual(f['significator_groups_match'],48)
                self.assertEqual(f['ruling_factors_match'],5)
                self.assertLessEqual(f['maximum_planet_arcsec'],1)
                self.assertTrue(f['display_angular_pass'])
            for f in r['cases'][:3]:
                self.assertEqual(f['dasha_lords_match'],5)
                self.assertGreater(f['maximum_dasha_error_seconds'],60)
                self.assertLess(f['md_anchor_diagnostic']['maximum_heldout_dasha_error_seconds'],1)
                self.assertFalse(f['md_anchor_diagnostic']['independent_confirmation'])
            h4=r['cases'][3]
            self.assertIsNone(h4['dasha_pass'])
            self.assertEqual(h4['dasha_status'],'before_chart')
    def test_cli_dasha_now_is_clock_snapshot(self):
        before=datetime.now(timezone.utc)
        cmd=[sys.executable,str(ROOT/'kp.py'),'chart','--number','196','--at','2045-04-15T05:30:00+05:30','--lat','19.9975','--lon','73.7898','--dasha-now']
        p=subprocess.run(cmd,capture_output=True,text=True)
        after=datetime.now(timezone.utc)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads(p.stdout)
        query=datetime.fromisoformat(d['dasha_query_utc'])
        self.assertLessEqual(before,query);self.assertLessEqual(query,after)
        # No assumption about host date: if before the chart, periods are absent.
        if query<datetime.fromisoformat(d['judgment_utc']):
            self.assertIsNone(d['vimshottari']['mahadasha'])
        q=subprocess.run(cmd+['--dasha-at','2026-12-26T15:00:00+05:30'],capture_output=True,text=True)
        self.assertNotEqual(q.returncode,0)
    def test_query_at_representable_boundary(self):
        from math import nextafter,inf
        jd=2451545.
        a=vimshottari(0,jd)
        edge=a['prana']['end_jd']
        for query in (nextafter(edge,-inf),edge,nextafter(edge,inf)):
            b=vimshottari(0,jd,query_jd=query)
            for k in ('mahadasha','antardasha','pratyantardasha','sookshma','prana'):
                self.assertLessEqual(b[k]['start_jd'],query)
                self.assertGreater(b[k]['end_jd'],query)
