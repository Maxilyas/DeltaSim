"""The four healers below level 60, their beta on or off: an answer that says « better » only when it holds for a group in danger and for a whole
quiet dungeon. Then the words of another outfit, for what that outfit is there for. What mana is worth to them: tests/low_healer.py."""
import sys
import outfits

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
    """27 healing more, 12 Intellect and 5 Spirit less for a Paladin of level 42: better in danger and over the dungeon. For 16 Spirit, no longer."""
    for beta in ("false","true"):
        vm=outfits.session("PALADIN",42,"holy")
        vm.execute(SUFFIXED);vm.execute(LUA);vm.execute("beta=%s;S.beta.set(beta)"%beta)
        vm.execute('''
local t,r=tilt(279930,nil,9889,12735)
local got={};for _,f in ipairs(r.list) do if f.delta then got[f.key]=f.delta end end
assert(math.abs(got.heal-27)<.5 and got.int==-12 and got.spi==-5 and (r.list.fights~=nil)==beta,tostring(got.heal).." "..tostring(got.int))
assert(t.sure=="gain" and tilt(9889,12735,279930,nil).sure=="loss",t.low.." "..t.high)
assert(S.path.side({key="int",delta=-12})=="mana" and S.path.side({key="heal",delta=27})=="heal")
-- 19 healing for 16 Spirit: whose group is in danger takes the healing, who counts his pauses the Spirit. The beta says as much.
local u,q=tilt(9889,12730,9889,12734)
assert(u.sure==nil and u.low<0 and u.high>0,u.low.." "..u.high)
local back,z=tilt(9889,12734,9889,12730)
assert(back.sure==nil)
if not beta then assert(S.verdict.sides({open="mixed",facts=q.list})==S.text("fact.healsMore") and S.verdict.sides({open="mixed",facts=z.list})==S.text("fact.healsLonger")) end
-- Healing alone: a sure answer. Intellect for Spirit: the first serves in danger, the second over the dungeon.
for _,p in ipairs({{12735,12734,'loss'},{12734,12735,'gain'},{12730,12720},{12720,12730}}) do local x=tilt(9889,p[1],9889,p[2]);assert(x.sure==p[3],p[1]..' '..tostring(x.sure)..' '..x.low..' '..x.high) end
''',name="healers trade")
    print("27 healing for 12 Intellect: better; 19 for 16 Spirit: uncertain both ways, with the beta and without OK")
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
    for test in [globals()[a] for a in sys.argv[1:] if a in globals()] or (trade,words):test()
    print("Healers OK")
