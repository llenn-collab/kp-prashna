"""Compare all rows with independently transcribed Reader VI page hashes."""
import ast,hashlib,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from divisions import table,entry
class TestReaderVI(unittest.TestCase):
    def test_all_nine_printed_pages(self):
        source=ROOT/'_shared/sources/moira-horary-reference.py.txt'
        tree=ast.parse(source.read_text())
        fixture=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_READER_VI' for t in n.targets))
        rows=table()
        self.assertEqual(sum(last-first+1 for _,first,last,_ in fixture),249)
        for page,first,last,digest in fixture:
            with self.subTest(page=page):
                lines=['{number},{start_arcsec},{end_arcsec},{sign},{sign_lord},{star_lord},{sub_lord}\n'.format(**r) for r in rows[first-1:last]]
                self.assertEqual(hashlib.sha256(''.join(lines).encode('ascii')).hexdigest(),digest)
    def test_founder_number_48(self):
        r=entry(48)
        self.assertEqual((r['sign'],r['sign_lord'],r['star_lord'],r['sub_lord']),('Gemini','Mercury','Rahu','Jupiter'))
        self.assertEqual(r['start_arcsec'],247200)
        self.assertAlmostEqual(r['start_arcsec']/3600+23+20/60,92)
if __name__=='__main__': unittest.main()
