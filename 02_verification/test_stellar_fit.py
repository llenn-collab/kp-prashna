"""Frozen two-epoch experimental linear model; never an independent conformance claim."""
from datetime import datetime
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'01_calculation'),str(ROOT/'_tools')]
from engine import chart
from request import PrashnaRequest
from compare_holdouts import load,query_window,evaluate,dt
class StellarFit(unittest.TestCase):
    def test_frozen_model_observed_targets(self):
        cases=load(); windows=[query_window(f) for f in cases if f['dasha']]
        lo=max(w[0] for w in windows);hi=min(w[1] for w in windows);q=lo+(hi-lo)/2
        for f in cases:
            with self.subTest(chart=f['id']):
                d=chart(f['number'],dt(f['at']),f['lat'],f['lon'],mode='stellar-fit-v1',
                    cusp_latitude_model='geocentric',house_frame_model='apparent-civil',dasha_at=q,include_auxiliary=True)
                r=evaluate(f,d)
                self.assertEqual(d['conventions']['calibration_status'],'experimental-two-epoch-fit')
                self.assertEqual(d['conventions']['calibration_training'],['H01','H02'])
                self.assertFalse(d['conventions']['independent_conformance'])
                self.assertLessEqual(r['maximum_planet_arcsec'],1)
                self.assertLessEqual(r['maximum_cusp_arcsec'],1)
                self.assertEqual(r['all_lord_chain_matches'],104)
                if f['dasha']:
                    self.assertLessEqual(r['maximum_dasha_error_seconds'],60)
                    self.assertEqual(r['dasha_lords_match'],5)
                else:self.assertIsNone(r['dasha_pass'])
    def test_fit_rejects_incompatible_clock_and_unobserved_range(self):
        at=datetime.fromisoformat('2026-12-26T13:55:00+05:30')
        with self.assertRaises(ValueError):
            PrashnaRequest(117,at,19.9975,73.7898,mode='stellar-fit-v1',time_scale_model='utc-tt')
        with self.assertRaises(ValueError):
            PrashnaRequest(117,datetime.fromisoformat('1970-01-01T00:00:00+00:00'),19.9975,73.7898,mode='stellar-fit-v1')
    def test_fit_is_not_new_kp_default(self):
        at=datetime.fromisoformat('2026-12-26T13:55:00+05:30')
        a=chart(117,at,19.9975,73.7898,mode='kp-new')
        b=chart(117,at,19.9975,73.7898,mode='stellar-fit-v1')
        self.assertNotEqual(a['ayanamsa_deg'],b['ayanamsa_deg'])
        self.assertEqual(chart(117,at,19.9975,73.7898,mode='kp-new'),a)
