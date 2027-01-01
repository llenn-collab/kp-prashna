import json, pathlib, shutil, subprocess, sys, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=['chart','--number','74','--at','2026-12-21T16:24:00+05:30','--lat','18.52','--lon','73.86']
class TestEpheIntegrity(unittest.TestCase):
    def test_altered_file_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ('sepl_18.se1','semo_18.se1'):
                shutil.copyfile(ROOT/'_shared/ephe'/name,pathlib.Path(folder)/name)
            with (pathlib.Path(folder)/'sepl_18.se1').open('ab') as f: f.write(b'corrupted')
            p=subprocess.run([sys.executable,str(ROOT/'kp.py'),*BASE,'--ephe-path',folder],capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(p.stdout,'')
    def test_explicit_swiss(self):
        p=subprocess.run([sys.executable,str(ROOT/'kp.py'),*BASE,'--ephemeris','swiss'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads(p.stdout)
        self.assertEqual(d['ephemeris'],'swiss')
        self.assertEqual(d['planets']['Rahu']['ephemeris_source'],'mean_node_model')
        self.assertEqual(d['planets']['Ketu']['ephemeris_source'],'opposite_rahu')
        for name in ('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn'):
            self.assertEqual(d['planets'][name]['ephemeris_source'],'swiss')
