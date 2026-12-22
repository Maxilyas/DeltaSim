"""The archive of the addon, from tracked files alone: the manifest, the key bindings, the scripts in the order of
the manifest, the textures and the licence. Same files, same order, same dates: the same sources give the same bytes.

    python tools/archive.py                  writes DeltaSim-<version>.zip, prints its size and its SHA-256
    python tools/archive.py --compare <zip>  does this tree give that archive?

tools/package.py builds the archive with this after its long checks, and .github/workflows/release.yml on a clean
checkout. Nothing here needs .ref, Lua or a download."""
import hashlib,re,sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
root=Path(__file__).resolve().parents[1]
ADDON=root/'DeltaSim'

def manifest():return (ADDON/'DeltaSim.toc').read_text(encoding='utf-8-sig')
def version():return re.search(r'(?m)^## Version: (\d+\.\d+\.\d+)\s*$',manifest())[1]
def files():
    """(name in the archive, file), in the order of the archive."""
    lua=[line.strip() for line in manifest().splitlines() if line.strip().endswith('.lua')]
    on_disk={p.name for p in ADDON.glob('*.lua')}
    assert len(lua)==len(set(lua)) and set(lua)==on_disk,('The manifest and the folder differ',set(lua)^on_disk)
    return [('DeltaSim/'+n,ADDON/n) for n in ['DeltaSim.toc','Bindings.xml',*lua]]+\
        [('DeltaSim/Art/'+p.name,p) for p in sorted((ADDON/'Art').glob('*.tga'))]+[('DeltaSim/LICENSE',root/'LICENSE')]
def content():
    raw=BytesIO()
    with ZipFile(raw,'w') as z:
        for name,path in files():
            info=ZipInfo(name,date_time=(2026,12,19,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644<<16
            info.create_system=3 # the same from Windows
            z.writestr(info,path.read_bytes())
    return raw.getvalue()
def build():
    """Writes the archive at the root and returns its path."""
    out=root/('DeltaSim-'+version()+'.zip')
    out.write_bytes(content())
    return out
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def compare(other):
    """Byte for byte. Another version of zlib may compress differently: say so when the files are the same."""
    mine,theirs=content(),Path(other).read_bytes()
    if mine==theirs:return 'identical'
    a,b=ZipFile(BytesIO(mine)),ZipFile(BytesIO(theirs))
    if a.namelist()!=b.namelist():return 'other files: '+(', '.join(sorted(set(a.namelist())^set(b.namelist()))) or 'same names, other order')
    changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
    return 'other content: '+', '.join(changed) if changed else 'same files, compressed by another zlib'

if __name__=='__main__':
    if '--compare' in sys.argv:
        answer=compare(sys.argv[sys.argv.index('--compare')+1]);print(answer)
        sys.exit(0 if answer=='identical' else 1)
    out=build();print(out.name,out.stat().st_size,digest(out))
