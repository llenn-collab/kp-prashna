"""Regression coverage for the four deepened modules."""
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
import swisseph as swe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
sys.path.insert(0,str(ROOT/'_tools'))
from corpus import Corpus, manifest_object, write_json, source_url, activate
from divisions import chain
from engine import chart, calculate_chart
from ephemeris import judgment_sky, audit_corpus
from request import PrashnaRequest
from vimshottari import dasha_balance, vimshottari, STAR_STARTS
from fetch_ephe import stage_revision

AT=datetime.fromisoformat('2026-12-21T16:24:00+05:30')
ARGS=(74,AT,18.52,73.86)
PIN='7311318f62f59e7b91d2021415d80cbcd86579e0'
PAIR=('sepl_18.se1','semo_18.se1')

class TestRequestAndSky(unittest.TestCase):
    def test_invalid_direct_configuration(self):
        for kw in ({'mode':'typo'},{'node':'typo'},{'ephemeris':'moshier'},
                   {'override':float('nan')},{'year_days':float('inf')},{'year_days':299}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                chart(*ARGS,**kw)

    def test_validated_request_and_legacy_entry_agree(self):
        a=calculate_chart(PrashnaRequest(*ARGS))
        self.assertEqual(a,chart(*ARGS))
        self.assertEqual(a['schema_version'],1)
        self.assertEqual(a['ephemeris_revision'],PIN)
        self.assertEqual(len(a['cusps']),12)
        self.assertEqual(len(a['planets']),9)

    def test_sky_owns_sidereal_state_and_is_number_independent(self):
        req=PrashnaRequest(*ARGS)
        a=judgment_sky(req)
        swe.set_sid_mode(swe.SIDM_KRISHNAMURTI_VP291)
        b=judgment_sky(PrashnaRequest(1,AT,18.52,73.86))
        c=judgment_sky(PrashnaRequest(*ARGS,mode='vp291'))
        d=judgment_sky(req)
        self.assertEqual(a,b)
        self.assertEqual(a,d)
        self.assertNotAlmostEqual(a.ayanamsa_deg,c.ayanamsa_deg,places=5)
        self.assertEqual({f['de_number'] for f in a.files},{441})

    def test_custom_path_does_not_leak(self):
        default=chart(*ARGS)
        prior=os.environ.get('SE_EPHE_PATH')
        with tempfile.TemporaryDirectory() as tmp:
            for name in PAIR:
                shutil.copyfile(ROOT/'_shared/ephe'/name,Path(tmp)/name)
            alternate=chart(*ARGS,mode='vp291',node='true',ephe_path=tmp)
            self.assertTrue(all(Path(f['path']).parent==Path(tmp).resolve()
                                for f in alternate['ephemeris_files']))
            self.assertEqual(alternate['planets']['Rahu']['ephemeris_source'],'swiss')
        self.assertEqual(os.environ.get('SE_EPHE_PATH'),prior)
        self.assertEqual(chart(*ARGS),default)

    def test_explicit_ayanamsa_uses_same_tropical_sky(self):
        a=chart(*ARGS,override=23.0,node='true')
        b=chart(*ARGS,override=24.0,node='true')
        self.assertEqual(a['ayanamsa_mode'],'override')
        self.assertEqual(b['ayanamsa_deg'],24)
        for planet in a['planets']:
            self.assertAlmostEqual((a['planets'][planet]['longitude']-b['planets'][planet]['longitude'])%360,1,places=8)
        self.assertEqual(a['cusps'][0]['longitude'],b['cusps'][0]['longitude'])

    def test_file_transition_sunrise_and_provenance(self):
        # Swiss files overlap, and planetary/lunar transitions are staggered.
        # Exercise both sides and actual multi-file transitions; do not assume
        # that the nominal 600-year filename dictates the native switch date.
        for year in (1800,2400):
            with self.subTest(year=year):
                dates=(f'{year-1}-12-25',f'{year}-01-01',f'{year}-01-08',
                       f'{year}-01-16',f'{year}-01-31')
                encountered=set()
                for date in dates:
                    at=datetime.fromisoformat(date+'T04:00:00+05:30')
                    d=chart(74,at,18.52,73.86,node='true')
                    jd=d['julian_day_ut']
                    rise=d['ruling_factors']['preceding_sunrise_jd']
                    self.assertLessEqual(rise,jd)
                    self.assertEqual({f['de_number'] for f in d['ephemeris_files']},{441})
                    files=d['ephemeris_files']
                    encountered.update(Path(f['path']).name for f in files)
                    for t in (jd-3,jd,rise,jd+4):
                        for kind in ('sepl','semo'):
                            self.assertTrue(any(Path(f['path']).name.startswith(kind)
                                                and f['start_jd']<=t<=f['end_jd']
                                                for f in files),(date,t,kind))
                    self.assertTrue(all(d['planets'][p]['ephemeris_source']=='swiss'
                                        for p in ('Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu')))
                    if date in ('2400-01-08','2400-01-16'):
                        self.assertGreaterEqual(len(files),3)
                expected={f'se{kind}_{suffix}.se1' for kind in ('pl','mo')
                          for suffix in (f'{year//100-6:02d}',f'{year//100:02d}')}
                self.assertEqual(encountered,expected)

    def test_house_and_significator_consistency(self):
        d=chart(*ARGS)
        for i,c in enumerate(d['cusps']):
            h=i+1
            occupants=[name for name,p in d['planets'].items() if p['house']==h]
            s=d['significators'][str(h)]
            self.assertEqual(s['B_occupant'],occupants)
            self.assertEqual(s['D_owner'],[c['sign_lord']])
            self.assertEqual(s['A_star_of_occupant'],[name for name,p in d['planets'].items() if p['star_lord'] in occupants])
            self.assertEqual(s['C_star_of_owner'],[name for name,p in d['planets'].items() if p['star_lord']==c['sign_lord']])
        self.assertEqual(d['ruling_factors']['moon_star'],d['planets']['Moon']['star_lord'])

class TestPartition(unittest.TestCase):
    def test_all_nakshatra_endpoints_and_neighbours(self):
        jd=2451545.0
        for endpoint in STAR_STARTS[1:]:
            for lon in (math.nextafter(endpoint,0.0),endpoint,math.nextafter(endpoint,math.inf)):
                with self.subTest(lon=lon):
                    balance=dasha_balance(lon)
                    d=vimshottari(lon,jd)
                    self.assertEqual(balance['lord'],chain(lon)['star_lord'])
                    self.assertEqual(d['mahadasha']['lord'],balance['lord'])
                    for k in ('mahadasha','antardasha','pratyantardasha'):
                        self.assertLessEqual(d[k]['start_jd'],jd)
                        self.assertGreater(d[k]['end_jd'],jd)
                    for parent,child in (('mahadasha','antardasha'),('antardasha','pratyantardasha')):
                        self.assertLessEqual(d[parent]['start_jd'],d[child]['start_jd'])
                        self.assertGreaterEqual(d[parent]['end_jd'],d[child]['end_jd'])
                    for key in ('mahadashas','antardashas_in_current_mahadasha','pratyantardashas_in_current_antardasha'):
                        periods=d[key]
                        self.assertEqual(len(periods),9)
                        self.assertTrue(all(a['end_jd']==b['start_jd'] for a,b in zip(periods,periods[1:])))

    def test_circular_wrap_and_negative_subnormal(self):
        for lon in (0.0,360.0,-360.0,math.nextafter(0.0,-math.inf),math.nextafter(0.0,math.inf)):
            with self.subTest(lon=lon):
                self.assertEqual(dasha_balance(lon)['lord'],chain(lon)['star_lord'])
                self.assertEqual(vimshottari(lon,2451545.0)['mahadasha']['lord'],chain(lon)['star_lord'])

class TestPinnedCorpus(unittest.TestCase):
    def fixture(self,root):
        source=Corpus.active()
        rows=[]
        for name in PAIR:
            identity=source.identity(name)
            rows.append(dict(name=name,size=identity.size,git_blob_sha1=identity.git_blob_sha1,sha256=identity.sha256))
            shutil.copyfile(source.path/name,root/name)
        write_json(root/'manifest.json',manifest_object(PIN,rows))
        write_json(root/'active.json',{'directory':'.'})
        return Corpus.active(root)

    def test_active_manifest_identity(self):
        c=Corpus.active()
        self.assertEqual(c.revision,PIN)
        self.assertEqual(len(c.files),102)
        self.assertEqual(c.de_number,441)
        self.assertEqual(source_url(c.revision,PAIR[0]),f'https://raw.githubusercontent.com/aloistr/swisseph/{PIN}/ephe/{PAIR[0]}')

    def test_repair_stages_before_any_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            c=self.fixture(root)
            originals={n:(root/n).read_bytes() for n in PAIR}
            for n in PAIR:
                (root/n).write_bytes(b'broken')
            calls=[]
            def interrupted(url):
                calls.append(url)
                if len(calls)==2: raise OSError('interrupted download')
                return originals[url.rsplit('/',1)[-1]]
            with self.assertRaises(OSError):
                c.repair(interrupted)
            self.assertTrue(all((root/n).read_bytes()==b'broken' for n in PAIR))
            self.assertTrue(all(f'/{PIN}/' in url for url in calls))
            def good(url):
                return originals[url.rsplit('/',1)[-1]]
            self.assertEqual(c.repair(good),2)
            self.assertEqual(c.verify_all(),(sorted(PAIR),[]))
            self.assertEqual(c.repair(lambda _:self.fail('valid files must not download')),0)

    def test_bad_download_does_not_replace_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); c=self.fixture(root)
            (root/PAIR[0]).write_bytes(b'broken')
            with self.assertRaises(RuntimeError):
                c.repair(lambda _:b'not official')
            self.assertEqual((root/PAIR[0]).read_bytes(),b'broken')

    def test_stage_and_activate_are_distinct_and_audited(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); c=self.fixture(root)
            # Isolated fixture emulates an upstream commit with identical file blobs.
            # No new production release is fetched or activated.
            revision='a'*40
            rows=[dict(name=x.name,size=x.size,sha=x.git_blob_sha1,type='file') for x in c.files.values()]
            def listing(url):
                self.assertIn('ref='+revision,url)
                return json.dumps(rows).encode()
            candidate=stage_revision(root,revision,listing)
            self.assertEqual(Corpus.active(root).revision,PIN)
            self.assertTrue((candidate/'audit.json').exists())
            activated=activate(root,candidate,audit_corpus)
            self.assertEqual(activated.revision,revision)
            self.assertEqual(Corpus.active(root).path,candidate)

    def test_failed_stage_and_activation_leave_active_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); c=self.fixture(root)
            revision='b'*40
            with self.assertRaises(ValueError):
                stage_revision(root,revision,lambda _:b'[]')
            self.assertEqual(Corpus.active(root).revision,PIN)
            candidate=root/'releases'/revision
            candidate.mkdir()
            for n in PAIR: shutil.copyfile(root/n,candidate/n)
            rows=[dict(name=x.name,size=x.size,git_blob_sha1=x.git_blob_sha1,sha256=x.sha256) for x in c.files.values()]
            write_json(candidate/'manifest.json',manifest_object(revision,rows))
            (candidate/PAIR[0]).write_bytes(b'corrupt')
            with self.assertRaises(RuntimeError):
                activate(root,candidate,audit_corpus)
            self.assertEqual(Corpus.active(root).revision,PIN)

if __name__=='__main__':
    unittest.main()

