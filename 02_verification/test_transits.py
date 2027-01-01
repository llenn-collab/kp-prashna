"""E3.3: the port's transits against plain sampling of the sky, and the horizons."""
import pathlib, sys, unittest
from datetime import datetime, timedelta
import swisseph as swe
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
import ephemeris
from engine import calculate_chart
from kernel.positions import ayanamsa
from kernel.tables import HORARY
from request import PrashnaRequest

AT=datetime.fromisoformat('2026-12-21T16:24:00+05:30')
ROWS=list(HORARY.values())

def request(**k):
    return PrashnaRequest(74,AT,18.52,73.86,**k)

class TestTransits(unittest.TestCase):
    def sampled(self,body,when):
        jd=swe.julday(2026,12,21,10.9)+(when-AT).total_seconds()/86400
        x=(swe.houses_ex(jd,18.52,73.86,b'P')[1][0] if body=='ascendant' else
           swe.calc_ut(jd,{'sun':swe.SUN,'moon':swe.MOON,'jupiter':swe.JUPITER}[body],swe.FLG_SWIEPH)[0][0])
        x=(x*3600-ayanamsa(when.year))%1296000
        return next(r['number'] for r in ROWS if r['start_arcsec']<=x<r['end_arcsec'])
    def test_against_samples(self):
        """Every sampled moment lies inside exactly the passage that names its row. Jupiter's span holds two stations."""
        for body,days,step in (('ascendant',1,1/300),('moon',35,1/24),('sun',400,1/3),('jupiter',500,1/2)):
            until=AT+timedelta(days=days)
            found=ephemeris.transits(request(),body,set(range(1,250)),ROWS,ayanamsa,until)
            swe.set_ephe_path(str(ROOT/'_shared/ephe'))
            i=0
            for k in range(1,int(days/step)):
                when=AT+timedelta(days=k*step)
                while found[i].end<=when: i+=1
                self.assertLessEqual(found[i].start,when)
                self.assertEqual(found[i].number,self.sampled(body,when),(body,when))
            self.assertTrue(all(a.end==b.start for a,b in zip(found,found[1:])),body)
            self.assertLessEqual(found[0].start,AT)                         # the real entry, before the judgment
    def test_jupiter_turns_back(self):
        found=ephemeris.transits(request(),'jupiter',set(range(1,250)),ROWS,ayanamsa,AT+timedelta(days=500))
        numbers=[t.number for t in found]
        self.assertTrue(any(b<a for a,b in zip(numbers,numbers[1:])) and any(b>a for a,b in zip(numbers,numbers[1:])))
    def test_only_wanted_rows(self):
        found=ephemeris.transits(request(),'sun',{150},ROWS,ayanamsa,AT+timedelta(days=800))
        self.assertEqual([t.number for t in found],[150,150])
    def test_horizons(self):
        ends={'same_day':1,'within_month':32,'within_year':370}
        for horizon,days in ends.items():
            c=calculate_chart(request(topic='parcel',horizon=horizon))
            e=c.chart_state['event_timing']
            self.assertIn('date_windows',e)
            self.assertEqual('joint_periods' in e,horizon=='within_year')
            for t in c.provenance.get('transits',()):
                self.assertLess(datetime.fromisoformat(t['enters']),AT+timedelta(days=days))
                self.assertGreaterEqual(datetime.fromisoformat(t['leaves']),AT)
    def test_years_reach_the_last_joint_period(self):
        c=calculate_chart(request(topic='marriage',horizon='years'))
        e=c.chart_state['event_timing']
        self.assertEqual(e['transit_body'],'jupiter')
        self.assertTrue(e['date_windows'])
        for w in e['date_windows']:
            self.assertTrue(any((p['start']['year'],p['start']['month'],p['start']['day'])<=(w['start']['year'],w['start']['month'],w['start']['day'])
                                <=(p['end']['year'],p['end']['month'],p['end']['day']) for p in e['joint_periods']))

if __name__=='__main__': unittest.main()
