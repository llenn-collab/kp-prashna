"""Regression coverage for the four deepened modules."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from datetime import datetime
import swisseph as swe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
sys.path.insert(0,str(ROOT/'_tools'))
from corpus import Corpus, manifest_object, write_json, source_url, activate
from engine import calculate_chart
from ephemeris import judgment_sky, audit_corpus
from request import PrashnaRequest
from fetch_ephe import stage_revision

AT=datetime.fromisoformat('2026-12-21T16:24:00+05:30')
ARGS=(74,AT,18.52,73.86)
PIN='7311318f62f59e7b91d2021415d80cbcd86579e0'
PAIR=('sepl_18.se1','semo_18.se1')

class TestRequestAndSky(unittest.TestCase):
    """The port. Ayanamsa models, overrides and the true node went with K0.4; see test_engine.TestRefusals."""
    def test_invalid_direct_configuration(self):
        for kw in ({'ephemeris':'moshier'},{'time_scale_model':'guess'},{'cusp_obliquity_model':'guess'},{'horizon':'years'},
                   {'topic':'marriage','horizon':'soon'},{'include_auxiliary':1}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                PrashnaRequest(*ARGS,**kw)
        with self.assertRaises(ValueError):
            PrashnaRequest(74,datetime(2026,12,21),18.52,73.86)

    def test_sky_is_number_independent_and_unmoved_by_outside_state(self):
        a=judgment_sky(PrashnaRequest(*ARGS))
        swe.set_sid_mode(swe.SIDM_KRISHNAMURTI_VP291)
        self.assertEqual(a,judgment_sky(PrashnaRequest(1,AT,18.52,73.86)))
        self.assertEqual({f['de_number'] for f in a.files},{441})
        self.assertEqual(a.revision,PIN)

    def test_custom_path_does_not_leak(self):
        default=calculate_chart(PrashnaRequest(*ARGS))
        prior=os.environ.get('SE_EPHE_PATH')
        with tempfile.TemporaryDirectory() as tmp:
            for name in PAIR:
                shutil.copyfile(ROOT/'_shared/ephe'/name,Path(tmp)/name)
            alternate=calculate_chart(PrashnaRequest(*ARGS,ephe_path=tmp))
            self.assertTrue(all(Path(f['path']).parent==Path(tmp).resolve()
                                for f in alternate.provenance['ephemeris_files']))
            self.assertEqual(alternate.chart_state,default.chart_state)
        self.assertEqual(os.environ.get('SE_EPHE_PATH'),prior)
        self.assertEqual(calculate_chart(PrashnaRequest(*ARGS)),default)

    def test_time_scales_differ_by_less_than_a_second_of_motion(self):
        a,b=(judgment_sky(PrashnaRequest(*ARGS,time_scale_model=m)) for m in ('legacy-ut','utc-tt'))
        self.assertAlmostEqual((b.julian_day_tt-b.julian_day_utc)*86400,69.184,delta=.0001)
        for x,y in zip(a.grahas,b.grahas):
            self.assertLess(abs(x.tropical_longitude-y.tropical_longitude)*3600,1)

    def test_file_transition_sunrise_and_provenance(self):
        # Swiss files overlap, and planetary/lunar transitions are staggered.
        # Exercise both sides and actual multi-file transitions; do not assume
        # that the nominal 600-year filename dictates the native switch date.
        # The port is asked directly: the playbook refuses charts before 1840 (B1.3).
        for year in (1800,2400):
            with self.subTest(year=year):
                encountered=set()
                for date in (f'{year-1}-12-25',f'{year}-01-01',f'{year}-01-08',f'{year}-01-16',f'{year}-01-31'):
                    sky=judgment_sky(PrashnaRequest(74,datetime.fromisoformat(date+'T04:00:00+05:30'),18.52,73.86))
                    jd,rise,files=sky.julian_day_ut,sky.sunrise['julian_day_ut'],sky.files
                    self.assertLessEqual(rise,jd)
                    self.assertEqual({f['de_number'] for f in files},{441})
                    encountered.update(Path(f['path']).name for f in files)
                    for t in (jd-3,jd,rise,jd+4):
                        for kind in ('sepl','semo'):
                            self.assertTrue(any(Path(f['path']).name.startswith(kind) and f['start_jd']<=t<=f['end_jd']
                                                for f in files),(date,t,kind))
                    if date in ('2400-01-08','2400-01-16'):
                        self.assertGreaterEqual(len(files),3)
                expected={f'se{kind}_{suffix}.se1' for kind in ('pl','mo')
                          for suffix in (f'{year//100-6:02d}',f'{year//100:02d}')}
                self.assertEqual(encountered,expected)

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

