"""Validate every Python and Node adapter against its English control."""
from pathlib import Path
import json, runpy, subprocess, sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from omep_dictionary import languages, translate

def adapters():
    folders={}
    for p in sorted(root.glob('english-*/plugin.json')):
        data=json.loads(p.read_text())
        key=data['language']
        if key in folders or key not in languages or data['reviewRequired'] is not True:
            raise ValueError(p)
        folders[key]=p.parent
    if set(folders)!=set(languages): raise ValueError("Incomplete adapter set")
    return folders

if __name__=='__main__':
    for key,path in adapters().items():
        module=runpy.run_path(str(path/'plugin.py'))
        expected=translate("headache",key,"en")
        assert module['metadata']()["language"]==key
        assert module['from_english']("headache")==expected
        js='import {fromEnglish} from "./index.mjs";console.log(JSON.stringify(fromEnglish("headache")))'
        raw=subprocess.check_output(["node","--input-type=module","-e",js],cwd=path,text=True)
        assert json.loads(raw)==expected,(key,raw)
    print("Both entry points agree for all",len(languages),"language folders.")
