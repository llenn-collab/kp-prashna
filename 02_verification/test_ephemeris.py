import json,os,pathlib,subprocess,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=['chart','--number','74','--at','2026-12-21T16:24:00+05:30','--lat','18.52','--lon','73.86']
class TestEphemeris(unittest.TestCase):
    def cli(self,*args,env=None):
        return subprocess.run([sys.executable,str(ROOT/'kp.py'),*BASE,*args],capture_output=True,text=True,env=env)
    def provenance(self,*args,env=None):
        with tempfile.TemporaryDirectory() as folder:
            p=self.cli('--record',folder,*args,env=env)
            self.assertEqual(p.returncode,0,p.stderr)
            return json.loads((pathlib.Path(folder)/'provenance.json').read_text())
    def test_default_official_files(self):
        d=self.provenance()
        self.assertEqual(d['ephemeris'],'swiss')
        self.assertEqual({x['de_number'] for x in d['ephemeris_files']},{441})
        self.assertEqual({pathlib.Path(x['path']).name for x in d['ephemeris_files']},{'sepl_18.se1','semo_18.se1'})
    def test_reject_moshier(self):
        p=self.cli('--ephemeris','moshier')
        self.assertNotEqual(p.returncode,0)
        self.assertEqual(p.stdout,'')
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            p=self.cli('--ephe-path',folder)
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(p.stdout,'')
            self.assertIn('ephemeris',p.stderr.lower())
    def test_missing_moon_file(self):
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder)/'sepl_18.se1').symlink_to(ROOT/'_shared/ephe/sepl_18.se1')
            p=self.cli('--ephe-path',folder)
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(p.stdout,'')
    def test_environment_override_not_allowed(self):
        with tempfile.TemporaryDirectory() as folder:
            d=self.provenance(env=dict(os.environ,SE_EPHE_PATH=folder))
            self.assertEqual({str(pathlib.Path(x['path']).parent) for x in d['ephemeris_files']},{str(ROOT/'_shared/ephe')})
    def test_graha_sources(self):
        d=self.provenance()
        self.assertEqual(d['graha_sources'],{**dict.fromkeys(('sun','moon','mars','mercury','jupiter','venus','saturn'),'swiss'),
                                             'rahu':'mean_node_model','ketu':'opposite_rahu'})
if __name__=='__main__': unittest.main()
