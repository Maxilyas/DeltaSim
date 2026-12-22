"""Compare a release to its source, then use it: every suffix of a piece, followed pieces with the
comparisons off, a search cancelled by closing the window. Run by tools/refresh.py after tools/package.py."""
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
for m in ('loot_mock','auto_mock','display'):vm.execute(read("tests/"+m+".lua"))
vm.execute("""
local S,M=DeltaSim,DeltaSimProfiles
local W,B,P=S.workshop,S.bench,S.planner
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
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
SlashCmdList.DELTASIM("auto off")
-- Every suffix that this cloak can carry is there once, with the enchant of the sheet and its own worth.
SlashCmdList.DELTASIM("atelier")
local R,all=W.rooms.pieces,DeltaSimCatalog.items[10108].suffix
W.change(function(b) assert(M.equip(b,15,10108));b.suffix[15]=all[1] end)
R.pick(15,"suffix");S.Draw()
local suf,measured={},0
assert(#R.rows==#all)
for _,q in ipairs(R.rows) do local z=M.copy(S.sheet);q.apply(z);assert(z.ench[15]==S.live.ench[15] and not suf[z.suffix[15]]);suf[z.suffix[15]]=true end
for first=1,#all,8 do R.first=first;S.Draw();mockDrain(60000) end
for _,q in ipairs(R.rows) do if q.value and (q.value.same or q.value.n>=B.first) then measured=measured+1 end end
echo("Wanderer's Cloak, all suffixes",#R.rows,"measured",measured)
assert(measured==#all,measured)
W.reset();mockFinish()
SlashCmdList.DELTASIM("favori 10108")
SlashCmdList.DELTASIM("favoris");mockDrain(60000)
assert(#R.rows==1 and R.rows[1].id==10108)
local t=GameTooltip
t:hover(mockItem(10108));assert(t:body():find("Suivie") and not t:body():find("DPS"));t:Hide()
-- The best outfit of the bags, then the same search cancelled by closing the window.
SlashCmdList.DELTASIM("tenue");S.outfit.deep=true;P.run();mockDrain(200000)
assert(not P.lastError and S.outfit.complete and #S.outfit.results>0)
P.run();advance();advance();assert(P.running)
S.frame:Hide();mockDrain(60000)
assert(not P.running and not S.outfit.complete and not S.lastDrawError and not S.auto.lastError)
echo("Followed pieces with the comparisons off, deep search, cancellation and archive integrity OK")
""")
