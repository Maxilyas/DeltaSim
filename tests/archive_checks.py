"""Compare a release to its source and check exhaustive suffixes and disabled mode."""
import os,re,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return Path(f).read_text(encoding="utf-8-sig")
release=re.search(r"## Version: ([0-9.]+)",read("DeltaSim/DeltaSim.toc"))[1]
from zipfile import ZipFile
from lupa.lua51 import LuaRuntime
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute(read("tests/mock.lua"))
with ZipFile(f"DeltaSim-{release}.zip") as archive:
    assert archive.testzip() is None
    toc=archive.read("DeltaSim/DeltaSim.toc").decode('utf-8-sig')
    files=archive.namelist()
    assert len(files)==len(set(f.lower() for f in files))
    assert re.findall(r"^## SavedVariables.*$",toc.replace(chr(13),""),re.M)==["## SavedVariables: DeltaSimDB"]
    scripts=[line.strip() for line in toc.splitlines() if line.strip().endswith(".lua")]
    assert len(scripts)==len(set(scripts))
    expected={"DeltaSim/DeltaSim.toc","DeltaSim/Bindings.xml","DeltaSim/LICENSE"}|{"DeltaSim/"+f for f in scripts}
    expected.update(p.as_posix() for p in Path("DeltaSim/Art").glob("*.tga"))
    assert set(files)==expected,set(files)^expected
    icon=re.search(r"^## IconTexture: (.+)$",toc,re.M)[1].strip().replace(chr(92),"/")
    assert icon.startswith("Interface/AddOns/") and icon.removeprefix('Interface/AddOns/') in expected,icon
    for f in files:
        path=Path("LICENSE" if f=="DeltaSim/LICENSE" else f)
        assert archive.read(f)==path.read_bytes(),path
        if f.endswith((".lua",".toc")):assert b"roguesim" not in archive.read(f).lower(),f
    for f in toc.splitlines():
        if f.endswith(".lua"):vm.execute(archive.read("DeltaSim/"+f).decode("utf-8-sig"),name=f)
for m in ('loot_mock','auto_mock'):vm.execute(read("tests/"+m+".lua"))
vm.execute("""
local S,M=DeltaSim,DeltaSimProfiles
local p=S.planner
function UnitFactionGroup()return "Alliance" end
mockBags[0]={mockItem(15063),mockItem(15062),mockItem(17068),mockItem(12082)}
RogueSimDB={duration=777}
mockEvent("ADDON_LOADED","RogueSim")
assert(not DeltaSimDB and not RogueSim)
mockEvent("ADDON_LOADED","DeltaSim")
assert(DeltaSimDB and DeltaSimDB.duration~=777 and RogueSimDB.duration==777)
assert(SLASH_DELTASIM1=="/dsim" and SLASH_DELTASIM2=="/deltasim" and not SlashCmdList.ROGUESIM)
local d=DeltaSimDB
d.duration=15;d.durationVariation=0;d.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("auto off")
SlashCmdList.DELTASIM("up")
p.query="10108";p.deep=true;p.availability=0;p.run();mockDrain(40000)
local suf={}
for _,q in ipairs(p.rows) do
 assert(q.v.id==10108 and q.v.suffix and q.applied==S.live.ench[15] and q.value and q.value.n>=24)
 assert(not suf[q.v.suffix]);suf[q.v.suffix]=true
end
print("Wanderer's Cloak, all suffixes",#p.rows,#DeltaSimCatalog.items[10108].suffix)
assert(#p.rows==#DeltaSimCatalog.items[10108].suffix)
SlashCmdList.DELTASIM("favori 10108")
SlashCmdList.DELTASIM("favoris")
mockDrain()
assert(#p.rows==1)
p.variants=true;p.sort()
assert(#p.rows==#DeltaSimCatalog.items[10108].suffix)
local t=GameTooltip
t:hover(mockItem(10108));assert(t:body():find("Favori") and not t:body():find("DPS"));t:Hide()
p.open(2);p.deep=true;p.run();mockDrain()
assert(not p.lastError and #p.rows>0)
p.open(1);p.deep=true;p.run();advance();advance()
assert(p.running)
S.frame:Hide();mockDrain()
assert(not p.running and not S.lastDrawError and not S.auto.lastError)
print("Favorites with auto off, deep pairs, cancellation and archive integrity OK")
""")