"""Compare a release to its source and check exhaustive suffixes and disabled mode."""
import os,re,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return Path(f).read_text(encoding="utf-8-sig")
release=re.search(r"## Version: ([0-9.]+)",read("RogueSim/RogueSim.toc"))[1]
from zipfile import ZipFile
from lupa.lua51 import LuaRuntime
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute(read("tests/mock.lua"))
with ZipFile(f"RogueSim-{release}.zip") as archive:
    assert archive.testzip() is None
    toc=archive.read("RogueSim/RogueSim.toc").decode('utf-8-sig')
    for f in archive.namelist():
        path=Path(f) if Path(f).is_file() else Path(f).name
        assert archive.read(f)==Path(path).read_bytes(),path
    for f in toc.splitlines():
        if f.endswith(".lua"):vm.execute(archive.read("RogueSim/"+f).decode("utf-8-sig"),name=f)
for m in ('loot_mock','auto_mock'):vm.execute(read("tests/"+m+".lua"))
vm.execute("""
local S,M=RogueSim,RogueSimProfiles
local p=S.planner
function UnitFactionGroup()return "Alliance" end
mockBags[0]={mockItem(15063),mockItem(15062),mockItem(17068),mockItem(12082)}
mockEvent("ADDON_LOADED","RogueSim")
local d=RogueSimDB
d.duration=15;d.durationVariation=0;d.talentString=RogueSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.ROGUESIM("auto off")
SlashCmdList.ROGUESIM("up")
p.query="10108";p.deep=true;p.availability=0;p.run();mockDrain(40000)
local suf={}
for _,q in ipairs(p.rows) do
 assert(q.v.id==10108 and q.v.suffix and q.applied==S.live.ench[15] and q.value and q.value.n>=24)
 assert(not suf[q.v.suffix]);suf[q.v.suffix]=true
end
print("Wanderer's Cloak, all suffixes",#p.rows,#RogueSimCatalog.items[10108].suffix)
assert(#p.rows==#RogueSimCatalog.items[10108].suffix)
SlashCmdList.ROGUESIM("favori 10108")
SlashCmdList.ROGUESIM("favoris")
mockDrain()
assert(#p.rows==1)
p.variants=true;p.sort()
assert(#p.rows==#RogueSimCatalog.items[10108].suffix)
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