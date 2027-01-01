"""Audit the active or explicitly selected official corpus through its native adapter."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from corpus import Corpus,write_json
from ephemeris import audit_corpus

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path,help='audit a staged corpus instead of the active release')
    p.add_argument('--output',type=Path,default=ROOT/'02_verification/ephe-audit.json')
    args=p.parse_args()
    corpus=Corpus(args.manifest) if args.manifest else Corpus.active()
    report=audit_corpus(corpus)
    write_json(args.output,report)
    print(f"{report['verified_files']}/{report['expected']} file hashes verified; "
          f"{report['readable_pairs']}/{report['expected']//2} pairs passed native calculation; "
          f"{len(report['failures'])} failures")
    print('Official upstream revision:',report['revision'])
    for failure in report['failures']:
        print(failure)
    return int(bool(report['failures']) or report['verified_files']!=report['expected']
               or report['readable_pairs']!=report['expected']//2)
if __name__=='__main__':
    sys.exit(main())

