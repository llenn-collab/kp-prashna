"""New date-selection and geometry contracts using the actual file-backed engine."""
from datetime import datetime,timedelta
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from engine import chart
from request import PrashnaRequest
from vimshottari import vimshottari
class RevisedEngine(unittest.TestCase):
    def test_query_does_not_change_birth_anchor(self):
        at=datetime.fromisoformat('1980-04-15T05:30:00+05:30')
        query=datetime.fromisoformat('2026-12-26T15:00:00+05:30')
        opts=dict(mode='kp-new',cusp_latitude_model='geocentric',time_scale_model='utc-tt')
        before=chart(74,at,19.9975,73.7898,**opts)
        after=chart(74,at,19.9975,73.7898,dasha_at=query,**opts)
        for k in ('planets','cusps','dasha_balance','julian_day_ut','actual_ascendant','ephemeris_files'):
            self.assertEqual(before[k],after[k])
        self.assertEqual(before['vimshottari']['mahadasha']['lord'],'Mercury')
        self.assertEqual([after['vimshottari'][k]['lord'] for k in ('mahadasha','antardasha','pratyantardasha','sookshma','prana')],['Mars','Saturn','Sun','Mercury','Ketu'])
        self.assertEqual(after['dasha_query_local'],query.isoformat())
    def test_cycle_repeats_at_120_years(self):
        jd=2451545.; y=365.25
        a=vimshottari(0,jd,y,query_jd=jd)
        b=vimshottari(0,jd,y,query_jd=jd+120*y)
        for k in ('mahadasha','antardasha','pratyantardasha','sookshma','prana'):
            self.assertEqual(a[k]['lord'],b[k]['lord'])
            self.assertAlmostEqual(b[k]['end_jd']-a[k]['end_jd'],120*y,places=8)
    def test_query_before_chart_no_active_period(self):
        d=vimshottari(0,2451545.,query_jd=2451544.)
        self.assertEqual(d['query_status'],'before_chart')
        self.assertIsNone(d['mahadasha'])
        self.assertIsNone(d['prana'])
    def test_query_requires_offset(self):
        with self.assertRaises(ValueError):
            PrashnaRequest(117,datetime.fromisoformat('2026-12-26T13:55:00+05:30'),19.9975,73.7898,dasha_at=datetime(2026,12,26))
    def test_london_apparent_civil_geometry(self):
        at=datetime.fromisoformat('2026-12-26T08:25:00+00:00')
        d=chart(117,at,51.50853,-.12574,mode='kp-new',cusp_latitude_model='geocentric',time_scale_model='utc-tt',house_frame_model='apparent-civil')
        ref=[167+46/60+40/3600,193+3/60+27/3600,224+29/60+52/3600,261+24/60+32/3600,296+38/60+58/3600,325+21/60+14/3600]
        for c,r in zip(d['cusps'],ref):
            self.assertLessEqual(abs(c['longitude']-r)*3600,1)
        self.assertLessEqual(abs(d['actual_ascendant']['longitude']-(253+45/60+38/3600))*3600,1)
        self.assertEqual(d['conventions']['house_frame_model'],'apparent-civil')
        self.assertGreater(d['conventions']['cusp_ayanamsa_deg'],d['ayanamsa_deg'])
        self.assertEqual(d['conventions']['house_julian_day_ut'],d['julian_day_utc'])
    def test_outer_planets_are_auxiliary_not_significators(self):
        at=datetime.fromisoformat('2026-12-26T08:25:00+00:00')
        args=(117,at,51.50853,-.12574)
        opts=dict(mode='kp-new',cusp_latitude_model='geocentric',time_scale_model='utc-tt',house_frame_model='apparent-civil')
        a=chart(*args,**opts)
        b=chart(*args,include_auxiliary=True,**opts)
        self.assertEqual(a['planets'],b['planets'])
        self.assertEqual(a['significators'],b['significators'])
        self.assertEqual(set(b['auxiliary_points']),{'Uranus','Neptune','Pluto','Fortune'})
        u=b['auxiliary_points']['Uranus']['longitude']
        self.assertLessEqual(abs(u-(38+20/60+13/3600))*3600,1)
        f=b['auxiliary_points']['Fortune']['longitude']
        self.assertAlmostEqual(f,(b['actual_ascendant']['longitude']+b['planets']['Moon']['longitude']-b['planets']['Sun']['longitude'])%360,places=12)
