"""Repair the pinned official corpus; stage or activate explicit upstream revisions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from corpus import (DATA,REPOSITORY,REVISION,NAME,Corpus,git_blob,source_url,
                    manifest_object,write_json,activate)
from ephemeris import audit_corpus

def fetch(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'KP-Prashna-ephemeris'}),timeout=45) as response:
                return response.read()
        except Exception:
            if i==2:
                raise
            time.sleep(i+1)

def stage_revision(root, revision, download=fetch):
    """Verify a full upstream commit in isolation; never activate it implicitly."""
    if not REVISION.fullmatch(revision):
        raise ValueError('full 40-character upstream commit required')
    root=Path(root).resolve()
    active=Corpus.active(root)
    releases=root/'releases'
    releases.mkdir(exist_ok=True)
    target=releases/revision
    if target.exists():
        raise ValueError(f'release already exists: {target}')
    url=f'https://api.github.com/repos/{REPOSITORY}/contents/ephe?ref={revision}'
    listing=json.loads(download(url))
    rows=[x for x in listing if NAME.fullmatch(x['name']) and x['type']=='file']
    names={x['name'] for x in rows}
    if len(names)!=len(rows) or not set(active.files).issubset(names):
        raise ValueError('upstream revision omits files from the complete active corpus')
    if {n[4:] for n in names if n.startswith('sepl')} != {n[4:] for n in names if n.startswith('semo')}:
        raise ValueError('upstream revision has incomplete planetary/lunar pairs')
    with tempfile.TemporaryDirectory(prefix='.stage-',dir=releases) as tmp:
        tmp=Path(tmp)
        def one(x):
            name=x['name']
            # Reuse a local file only when the official upstream identity is identical.
            old=active.files.get(name)
            data=None
            if old and old.size==x['size'] and old.git_blob_sha1==x['sha']:
                try:
                    path=active.path/name
                    data=path.read_bytes()
                    old.verify(data)
                except (OSError,RuntimeError):
                    data=None
            if data is None:
                data=download(source_url(revision,name))
            if len(data)!=x['size'] or git_blob(data)!=x['sha']:
                raise RuntimeError(f'upstream file integrity mismatch: {name}')
            (tmp/name).write_bytes(data)
            return dict(name=name,size=len(data),git_blob_sha1=x['sha'],
                        sha256=hashlib.sha256(data).hexdigest())
        with ThreadPoolExecutor(max_workers=8) as pool:
            identities=list(pool.map(one,rows))
        write_json(tmp/'manifest.json',manifest_object(revision,identities))
        candidate=Corpus(tmp/'manifest.json')
        report=audit_corpus(candidate)
        if report['failures'] or report['verified_files']!=len(candidate.files) or report['readable_pairs']!=len(candidate.files)//2:
            raise RuntimeError('staged release failed native audit')
        write_json(tmp/'audit.json',report)
        tmp.rename(target)
    return target

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group()
    group.add_argument('--stage-revision',metavar='COMMIT')
    group.add_argument('--activate',metavar='COMMIT')
    args=p.parse_args()
    try:
        if args.stage_revision:
            target=stage_revision(DATA,args.stage_revision)
            print('Staged and audited (not activated):',target)
        elif args.activate:
            if not REVISION.fullmatch(args.activate):
                raise ValueError('full 40-character upstream commit required')
            corpus=activate(DATA,DATA/'releases'/args.activate,audit_corpus)
            print('Activated audited official revision:',corpus.revision)
        else:
            corpus=Corpus.active()
            repaired=corpus.repair(fetch)
            present,failures=corpus.verify_all()
            if failures:
                raise RuntimeError('; '.join(failures))
            print(f'Pinned revision {corpus.revision}: {len(present)} verified, {repaired} repaired')
    except (OSError,RuntimeError,ValueError,KeyError) as e:
        p.error(str(e))
if __name__=='__main__':
    main()

