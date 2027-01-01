"""Pinned official Swiss planetary/lunar corpus: identity, integrity and activation."""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '_shared/ephe'
REPOSITORY = 'aloistr/swisseph'
NAME = re.compile(r'se(?:pl|mo)(?:_\d{2,3}|m\d{2,3})\.se1\Z')
REVISION = re.compile(r'[0-9a-f]{40}\Z')
HEX256 = re.compile(r'[0-9a-f]{64}\Z')

def git_blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

def source_url(revision, name):
    return f'https://raw.githubusercontent.com/{REPOSITORY}/{revision}/ephe/{name}'

def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.' + path.name + '.', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def write_json(path, value):
    atomic_write(path, (json.dumps(value, indent=2) + '\n').encode())

@dataclass(frozen=True)
class FileIdentity:
    name: str
    size: int
    git_blob_sha1: str
    sha256: str

    def verify(self, data):
        if (len(data) != self.size or git_blob(data) != self.git_blob_sha1
                or hashlib.sha256(data).hexdigest() != self.sha256):
            raise RuntimeError(f'ephemeris integrity mismatch: {self.name}')
        return self.sha256

class Corpus:
    """A single trust manifest and one directory of matching data."""
    def __init__(self, manifest_path, data_path=None):
        self.manifest_path = Path(manifest_path).resolve()
        self.path = Path(data_path).expanduser().resolve() if data_path else self.manifest_path.parent
        obj = json.loads(self.manifest_path.read_text())
        self.revision = obj['revision']
        self.de_number = obj['de_number']
        if obj.get('repository') != REPOSITORY or not REVISION.fullmatch(self.revision) or self.de_number != 441:
            raise ValueError('unapproved official ephemeris manifest identity')
        identities = [FileIdentity(**{k: x[k] for k in ('name','size','git_blob_sha1','sha256')})
                      for x in obj['files']]
        self.files = {x.name: x for x in identities}
        if (not identities or len(self.files) != len(identities)
                or any(not NAME.fullmatch(x.name) or type(x.size) is not int or x.size <= 0
                       or not REVISION.fullmatch(x.git_blob_sha1) or not HEX256.fullmatch(x.sha256)
                       for x in identities)):
            raise ValueError('invalid ephemeris manifest entries')
        planets = {n[4:] for n in self.files if n.startswith('sepl')}
        moons = {n[4:] for n in self.files if n.startswith('semo')}
        if not planets or planets != moons:
            raise ValueError('ephemeris manifest must contain complete planetary/lunar pairs')

    @classmethod
    def active(cls, root=DATA, data_path=None):
        root = Path(root).resolve()
        pointer = root / 'active.json'
        relative = json.loads(pointer.read_text())['directory'] if pointer.exists() else '.'
        directory = (root / relative).resolve()
        if not directory.is_relative_to(root):
            raise ValueError('active ephemeris path escapes corpus root')
        return cls(directory / 'manifest.json', data_path)

    def identity(self, name):
        try:
            return self.files[name]
        except KeyError:
            raise RuntimeError(f'ephemeris file not in official manifest: {name}') from None

    def verify_file(self, path):
        path = Path(path)
        if path.parent.resolve() != self.path:
            raise RuntimeError(f'ephemeris file outside approved path: {path}')
        identity = self.identity(path.name)
        digest = identity.verify(path.read_bytes())
        return dict(path=str(path), sha256=digest, official_git_blob=identity.git_blob_sha1)

    def verify_all(self):
        present, failures = [], []
        for name in sorted(self.files):
            try:
                self.verify_file(self.path / name)
                present.append(name)
            except (OSError, RuntimeError, ValueError) as e:
                failures.append(f'{name}: {e}')
        return present, failures

    def repair(self, download):
        """Fetch only missing/invalid files; verify every staged byte before installing any."""
        if not self.path.is_dir():
            raise ValueError(f'ephemeris directory missing: {self.path}')
        staged = []
        with tempfile.TemporaryDirectory(prefix='.repair-', dir=self.path) as temporary:
            temporary = Path(temporary)
            for name, identity in sorted(self.files.items()):
                target = self.path / name
                try:
                    self.verify_file(target)
                    continue
                except (OSError, RuntimeError, ValueError):
                    pass
                data = download(source_url(self.revision, name))
                identity.verify(data)
                staged_path = temporary / name
                staged_path.write_bytes(data)
                staged.append((staged_path, target))
            # All downloads validated. Replacing a file is atomic, and every file
            # has the same pinned identity, so no mixed-version corpus can result.
            for src, dst in staged:
                os.replace(src, dst)
        return len(staged)

def manifest_object(revision, files):
    if not REVISION.fullmatch(revision):
        raise ValueError('full upstream Git commit required')
    return dict(schema_version=1, repository=REPOSITORY, revision=revision,
                de_number=441, files=sorted(files, key=lambda x: x['name']))

def activate(root, candidate, native_audit):
    """Publish a complete, audited release with one atomic pointer replacement."""
    root, candidate = Path(root).resolve(), Path(candidate).resolve()
    if not candidate.is_relative_to(root / 'releases'):
        raise ValueError('candidate must be under the corpus releases directory')
    corpus = Corpus(candidate / 'manifest.json')
    active = Corpus.active(root)
    if not set(active.files).issubset(corpus.files):
        raise ValueError('candidate omits files from the active complete corpus')
    if candidate.name != corpus.revision:
        raise ValueError('candidate directory must match the manifest revision')
    report = native_audit(corpus)
    if report['failures'] or report['verified_files'] != len(corpus.files) or report['readable_pairs'] != len(corpus.files) // 2:
        raise RuntimeError('candidate ephemeris audit failed; active release unchanged')
    write_json(root / 'active.json', {'directory': str(candidate.relative_to(root))})
    return corpus

