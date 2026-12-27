"""The four healers, below level 60 and at 60: what mana is worth to them (tools/healer.py), and an answer that says « better » only
when it holds for who never lacks mana and for who empties it. Then the words of another outfit, for what that outfit is there for."""
import sys
from pathlib import Path
import outfits
root=Path(__file__).resolve().parents[1]

# What tools/healer.py finds: one point of Intellect in points of healing, without a lack of mana, then with none left.
FOUND={('PALADIN','holy'):{20:(.05,1.86),30:(.08,2.70),40:(.09,3.11),50:(.11,3.95)},('PRIEST','holy'):{20:(.10,4.27),30:(.11,4.39),40:(.13,5.11),50:(.16,6.12)},
 ('PRIEST','disc'):{20:(.10,4.27),30:(.11,4.39),40:(.13,5.11),50:(.16,6.12)},
 ('DRUID','restoration'):{20:(.11,4.79),30:(.10,4.20),40:(.13,5.12),50:(.18,6.81)},('SHAMAN','restoration'):{20:(.09,3.64),30:(.09,3.45),40:(.09,3.56),50:(.11,4.15)}}
def weights():
    """The weight of Intellect is the middle of the two, a third more or less, and the two of them stay in its margin or close to it."""
    if (root/'.ref/forever/sim/core/spelldata/spells_auto_gen.go').exists():
        sys.path.insert(0,str(root/'tools'))
        import healer
        for (way,level),(_,mean) in healer.table().items():
            for (token,role),levels in FOUND.items():
                if way in (token,token+'.'+role) and level in levels:assert all(abs(a-b)<.006 for a,b in zip(levels[level],mean)),(way,level,mean)
    for (token,role),levels in FOUND.items():
        vm=outfits.session(token,40)
        vm.execute("R.choose('%s')"%role)
        for level,(low,high) in levels.items():
            vm.execute("S.live.level=%d"%level)
            one=vm.eval("(function() local w,m=S.path.weights();return w.int/w.heal end)()")
            middle=(low+high)/2
            assert .67*middle<=one<=1.34*middle,(token,role,level,one,middle)
    print("Four healers from level 20 to 50: Intellect weighs what the spells of the reference say, between a full and an empty mana OK")

LUA='''
function tilt(old,sold,new,snew)
 worn[1]=old;local b=S.loot.baseline();b=copy(b);b.gear,b.suffix=copy(b.gear),copy(b.suffix);b.gear[1],b.suffix[1]=old,sold
 local item=S.loot.parse(mockItem(new,snew));assert(item and item.suffix==snew,tostring(item and item.suffix))
 local r=S.facts.row(b,S.facts.total(b),item,1);assert(not r.error,tostring(r.error))
 return S.path.tilt(r,new,b),r
end
'''
SUFFIXED='function mockItem(id,suffix) return "|cff1eff00|Hitem:"..id..":::::"..":"..(suffix or "").."::60:::::|h["..id.."]|h|r" end'
def trade():
    """A helmet that a level 42 Paladin was told to be « better »: 27 healing more, 12 Intellect and 5 Spirit less."""
    vm=outfits.session("PALADIN",42,"holy")
    vm.execute(SUFFIXED);vm.execute(LUA)
    vm.execute('''
local t,r=tilt(279930,nil,9889,12735)
local got={};for _,f in ipairs(r.list) do if f.delta then got[f.key]=f.delta end end
assert(math.abs(got.heal-27)<.5 and got.int==-12 and got.spi==-5,tostring(got.heal).." "..tostring(got.int))
assert(t.sure==nil and t.low<0 and t.high>0,"a mana that ends turns the answer over")
assert(S.path.side({key="int",delta=-12})=="mana" and S.path.side({key="heal",delta=27})=="heal")
assert(S.verdict.sides({open="mixed",facts=r.list})==S.text("fact.healsMore"),tostring(S.verdict.sides({open="mixed",facts=r.list})))
-- The other way round: as uncertain, with its own words.
local u,q=tilt(9889,12735,279930,nil)
assert(u.sure==nil and S.verdict.sides({open="mixed",facts=q.list})==S.text("fact.healsLonger"))
-- Healing alone, or ten Intellect for six Spirit: still a sure answer.
for _,p in ipairs({{12735,12734,'loss'},{12734,12735,'gain'}}) do local x=tilt(9889,p[1],9889,p[2]);assert(x.sure==p[3],p[1]..' '..tostring(x.sure)..' '..x.low..' '..x.high) end
assert(tilt(9889,12730,9889,12720).sure=="gain" and tilt(9889,12720,9889,12730).sure=="loss")
-- Two words of mana are one and the same doubt: sixteen Intellect for ten Intellect and ten Spirit is no lottery.
local even=tilt(9889,12729,9889,12720);assert(even.high-even.low<.8*16*1.6*2,even.low.." "..even.high)
''',name="healers trade")
    print("27 healing for 12 Intellect: uncertain both ways, in the words of a healer; healing alone or mana alone stays sure OK")
def words():
    """The DPS outfit under the answer of the healer's: what weighs most for who strikes comes first, and the other way round."""
    vm=outfits.session("PALADIN",42,"holy")
    vm.execute('''
strike,heal={id=0,name="DPS",gear=best("retribution",40,3,4)},{id=1,name="HEAL",gear=best("holy",40,1,1,true)}
worn=copy(heal.gear);saved({strike,heal});reread()
assert(R.now.key=="holy" and role(0)=="retribution" and #W.others()==1,W.told())
local seen=0
local function look(name,role_,other)
 for turn=1,8 do for _,id in pairs(best(role_,42,turn,4)) do
  local one=answer(id,name)
  local at=one and one.row and one.row.facts and one.row.open=="mixed" and tip(id,true):find("\\n[^\\n]*"..name)
  if at then
   local text=tip(id,true):sub(at):gsub("%s+"," ")
   local most={}
   for _,f in ipairs(one.row.facts) do if f.delta and f.delta~=0 and not f.neutral then
    local way=f.delta>0 and 1 or 2;if not most[way] or math.abs(f.weight or 0)>math.abs(most[way].weight or 0) then most[way]=f end
   end end
   for way=1,2 do if most[way] then
    local word=bare(S.facts.cell(most[way]).text):gsub("%s+"," ")
    assert(text:find(word,1,true),name..": "..word.." / "..text);seen=seen+1
   end end
  end
 end end
end
look("DPS","retribution")
-- His own exchange: what heals and what keeps the mana, each behind its picture, and no sentence that says it a second time.
local exchanges=0
for turn=1,8 do for _,id in pairs(best("holy",42,turn,3)) do
 GameTooltip:hover(mockItem(id));mockDrain(60000);GameTooltip:Hide()
 local v=S.verdict.current(S.loot.parse(mockItem(id))).rows[1]
 local word=v and S.verdict.sides(v)
 if word==S.text("fact.healsMore") or word==S.text("fact.healsLonger") then
  local raw=table.concat(S.verdict.lines(S.loot.parse(mockItem(id)),S.verdict.current(S.loot.parse(mockItem(id))),true),"\\n"):lower()
  assert(raw:find(S.emblem.sides.heal..":",1,true) and raw:find(S.emblem.sides.mana..":",1,true),raw);assert(not raw:find(word:lower(),1,true),raw)
  exchanges=exchanges+1
 end
end end
assert(exchanges>0,"no healer's exchange to read")
assert(seen>=5,seen.." lines")
''',name="healers words")
    print("Another outfit is told in the words of what it is there for OK")

if __name__=='__main__':
    for test in [globals()[a] for a in sys.argv[1:] if a in globals()] or (weights,trade,words):test()
    print("Healers OK")
