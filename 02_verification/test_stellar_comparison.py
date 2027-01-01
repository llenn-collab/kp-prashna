"""Acceptance tool reports reference residuals and never certifies a fitted chart."""
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'02_verification/fixtures/kp-stellar-117.json'
class TestComparison(unittest.TestCase):
    def run_comparison(self,*args):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'report.json'
            p=subprocess.run([sys.executable,str(ROOT/'_tools/compare_stellar.py'),
                '--fixture',str(FIXTURE),'--output',str(out),*args],capture_output=True,text=True)
            self.assertTrue(out.exists(),p.stderr)
            return p,json.loads(out.read_text())
    def test_strict_gate_does_not_accept_a_near_miss(self):
        p,r=self.run_comparison()
        self.assertEqual(p.returncode,1,p.stderr)
        self.assertFalse(r['strict_source_pass'])
        self.assertLessEqual(r['source']['max_planet_error_arcsec'],1)
        self.assertLessEqual(r['source']['max_cusp_display_error_arcsec'],1)
        self.assertGreater(r['source']['max_dasha_error_seconds'],60)
        self.assertGreater(r['source']['max_cusp_error_arcsec'],1)
    def test_calibrated_diagnostic_keeps_mahadasha_fit_separate(self):
        p,r=self.run_comparison('--no-gate')
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(r['calibrated']['fit_field'],'mahadasha.end')
        self.assertFalse(r['calibrated']['independent_confirmation'])
        self.assertLessEqual(r['calibrated']['max_heldout_dasha_error_seconds'],0.6)
        self.assertEqual(r['source']['lord_chain_matches'],84)
        self.assertEqual(r['source']['house_occupancy_matches'],9)
        self.assertEqual(r['source']['ruling_factor_matches'],5)
    def test_incomplete_fixture_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'bad.json'; f.write_text('{}')
            p=subprocess.run([sys.executable,str(ROOT/'_tools/compare_stellar.py'),'--fixture',str(f),'--output',str(Path(tmp)/'r.json')],capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
            self.assertFalse((Path(tmp)/'r.json').exists())
