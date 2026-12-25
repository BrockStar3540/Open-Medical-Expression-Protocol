"""Exercise the real offline edition using public publisher identifiers."""
from pathlib import Path
import subprocess, sys, urllib.request, urllib.parse
from contextlib import closing

if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    cli=subprocess.check_output([sys.executable,'library.py','HGNC:1100'],cwd=root,text=True)
    assert 'BRCA1' in cli and 'HGNC:1100' in cli
    proc=subprocess.Popen([sys.executable,'python-bot/browse.py','--no-browser'],stdout=subprocess.PIPE,cwd=root,text=True)
    try:
        base=proc.stdout.readline().strip()
        assert base.startswith("http://127.0.0.1:")
        local=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        def get(q):
            with closing(local.open(base+'?'+urllib.parse.urlencode({'q':q}),timeout=10)) as response:
                assert response.status==200
                return response.read().decode()
        assert 'How to use results' in get('')
        assert 'BRCA1' in get('@HGNC:1100')
        assert 'HGNC:1100' in get('brca1')
        assert '<td>' in get('heart')
        assert 'No matching reference' in get('fictional-term-that-is-not-in-this-catalog')
        assert '<script>' not in get('<script>')
        print('CLI, local search, ID and name matches, missing results and text escaping passed.')
    finally:
        proc.terminate()
        proc.wait(timeout=10)
