"""Clock convention matters at a milliarcsecond lunar phase target."""
import pathlib,sys,unittest
from datetime import datetime,timedelta
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from engine import chart
from request import PrashnaRequest
AT=datetime.fromisoformat('2026-12-26T13:55:00+05:30')
ARGS=(117,AT,19.9975,73.7898)
class TestTimeScales(unittest.TestCase):
    def test_explicit_civil_utc_to_tt(self):
        d=chart(*ARGS,mode='kp-new',cusp_latitude_model='geocentric',time_scale_model='utc-tt')
        self.assertEqual(d['conventions']['time_scale_model'],'utc-tt')
        # 37 leap seconds + 32.184 s TT-TAI, independent of the native routine.
        self.assertAlmostEqual((d['julian_day_tt']-d['julian_day_utc'])*86400,69.184,delta=.0001)
        self.assertAlmostEqual(d['planets']['Moon']['longitude'],102.85515218310869,places=9)
        self.assertTrue(all(x['de_number']==441 for x in d['ephemeris_files']))
        self.assertAlmostEqual(d['julian_day_ut'],2461400.850698878,places=9)
    def test_time_scale_change_is_local_and_improves_this_fixture(self):
        old=chart(*ARGS)
        d=chart(*ARGS,mode='kp-new',cusp_latitude_model='geocentric',time_scale_model='utc-tt')
        end=AT+timedelta(days=d['vimshottari']['mahadasha']['end_jd']-d['julian_day_ut'])
        self.assertLess(abs((end-datetime.fromisoformat('2032-06-01T09:06:37+05:30')).total_seconds()),2000)
        self.assertEqual(chart(*ARGS),old)
    def test_unknown_time_scale_rejected(self):
        with self.assertRaises(ValueError):
            PrashnaRequest(*ARGS,time_scale_model='guess')
