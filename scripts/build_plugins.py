"""Package one local language adapter with the pinned teaching vocabulary."""
from plugin_folders import adapters, root
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

def build(folder):
    files=[root/'LICENSES/MIT.txt']
    for folder_path,suffix in [(folder,'*'),(root/'omep_dictionary','*.py'),(root/'omep_dictionary/packs','*.json'),(root/'omep_dictionary/packs','*.py'),(root/'js','*.mjs'),(root/'js','*.mts')]:
        files.extend(x for x in folder_path.glob(suffix) if x.is_file() and x.suffix in ('.py','.json','.md','.mjs','.mts') and x.name!='draft.json')
    out=root/'dist/plugins'/(folder.name+'.zip')
    out.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(out,'w') as z:
        for f in sorted(files):
            info=ZipInfo(f.relative_to(root).as_posix(),(2024,1,1,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,f.read_bytes(),compress_type=ZIP_DEFLATED)
    print(out.name)

if __name__=='__main__':
    options=adapters()
    for key in sys.argv[1:] or options:
        if key not in options: raise SystemExit("Unknown language")
        build(options[key])
