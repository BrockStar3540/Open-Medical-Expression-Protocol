"""Build offline SDK packages from an explicit MIT-only stage. No publishing."""
import hashlib
import gzip
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'dist/sdk'
EPOCH = 1704067200
README = """# OMEP Dictionary SDK

Developer preview 0.1.0. Controlled expressions using fictional teaching packs.
Python 3.10+ or Node.js 20+. Local use needs no account, API, model or network.
Use python -m omep_dictionary --help or import {render} from "@brockstar3540/omep-dictionary".
Preserve the English control, evidence, ownership and review status. These exercises cannot
establish clinical meaning or the accuracy of a translation. Avoid patient data.

This SDK contains MIT code and teaching packs only. Obtain the source project separately
for the English Medical Library and local image masking application.

[SDK examples](https://github.com/BrockStar3540/Open-Medical-Expression-Protocol/blob/main/docs/sdk.md) · [Optional integrations](https://medcodeboss.com/plugins/)
"""
NOTICE = "OMEP Dictionary SDK and original teaching packs. Copyright (c) 2026 Carl B. Brock, BrockStar Media Corp. MIT.\n"


def stage(dest):
    pkg = json.loads((ROOT/'package.json').read_text())
    py = tomllib.loads((ROOT/'pyproject.toml').read_text())['project']
    if (py['name'],pkg['name'],py['version'],pkg['version'],py['license'],pkg['license']) != (
            'omep-dictionary','@brockstar3540/omep-dictionary','0.1.0','0.1.0','MIT','MIT'):
        raise ValueError('Package metadata changed')
    for pattern in ('js/*.mjs','js/*.d.mts','omep_dictionary/*.py','omep_dictionary/packs/*.py',
                    'omep_dictionary/packs/*.json','LICENSES/MIT.txt','pyproject.toml'):
        for path in sorted(ROOT.glob(pattern)):
            item=dest/path.relative_to(ROOT)
            item.parent.mkdir(exist_ok=True, parents=True)
            item.write_bytes(path.read_bytes())
            item.chmod(0o644)
    pkg.pop('scripts',None)
    pkg['private']=True
    (dest/'package.json').write_text(json.dumps(pkg,indent=2)+'\n')
    (dest/'LICENSE').write_bytes((ROOT/'LICENSES/MIT.txt').read_bytes())
    (dest/'NOTICE').write_text(NOTICE)
    (dest/'README.md').write_text(README)
    for p in dest.rglob('*'):
        if p.is_file():
            p.chmod(0o644)


def normalize(path):
    buf=io.BytesIO()
    with tarfile.open(path) as src, gzip.GzipFile(fileobj=buf,mode='wb',mtime=0) as stream, \
            tarfile.open(mode='w',fileobj=stream) as dst:
        for entry in sorted(src,key=lambda x:x.name):
            if not (entry.isdir() or entry.isfile()) or '..' in Path(entry.name).parts or entry.name.startswith('/'):
                raise ValueError(entry.name)
            raw=src.extractfile(entry) if entry.isfile() else None
            entry.pax_headers={}
            entry.uid=entry.gid=0
            entry.uname=entry.gname=''
            entry.mtime=EPOCH
            entry.mode=0o755 if entry.isdir() else 0o644
            dst.addfile(entry, raw)
    path.write_bytes(buf.getvalue())


def build():
    os.umask(0o022)
    env=dict(os.environ,SOURCE_DATE_EPOCH=str(EPOCH),PYTHONHASHSEED='0',PIP_NO_INDEX='1',
             npm_config_offline='true',npm_config_ignore_scripts='true')
    OUT.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as work:
        temp=Path(work)
        dest=temp/'stage'
        dest.mkdir()
        stage(dest)
        out=temp/'packages'
        out.mkdir()
        def run(*args):
            subprocess.run(args,cwd=dest,env=env,check=True)
        run('npm','pack','--offline','--ignore-scripts','--pack-destination',str(out))
        run(sys.executable,'-m','build','--no-isolation','--outdir',str(out))
        for f in sorted(out.iterdir()):
            if f.suffix=='.whl':
                with zipfile.ZipFile(f) as z:
                    names=z.namelist()
                    assert not z.testzip()
            else:
                normalize(f)
                with tarfile.open(f) as t:
                    names=[m.name for m in t if m.isfile()]
            assert len(names)==len(set(names))
            assert any(x.endswith('LICENSES/MIT.txt') for x in names)
            assert any(x.endswith('/NOTICE') for x in names)
            assert any(x.endswith('packs/index.json') for x in names)
            for n in names:
                if any(x in n for x in ['rdactor/','python-bot/','english-medical-library/','tests/','.env','__pycache__']):
                    raise ValueError(n)
            shutil.copyfile(f,OUT/f.name)
            print(hashlib.sha256(f.read_bytes()).hexdigest(),len(names),f.name)
        assert {f.suffix for f in out.iterdir()}=={'.whl','.gz','.tgz'}


if __name__=='__main__':
    build()
