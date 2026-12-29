"""An answer during a fight (Auto.lua, Loot.lua): what is put to the dice, and the piece under the mouse. The same answer as after it, a millisecond an
image, and nothing else is computed. Add the names of the parts to run.

A roll lasts three minutes at most, and many of them start while the group is still fighting: a player read his answer after the end."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tests'),str(root/'tools')]
import advice,beta,parallel

SETUP=r'''
S=DeltaSim;A,L,M,V,db=S.auto,S.loot,DeltaSimProfiles,S.verdict,DeltaSimCatalog
DeltaSimDB.lootAuto=true;A.set(true);DeltaSimDB.lootPopup=false
function quiet() for i=1,60 do pcall(mockDrain,20000);if not S.beta.awake and A.idle() then return end end error("never at rest") end
quiet()
-- What the client may keep to itself while he fights: nothing of the character is read then.
for _,name in ipairs({"UnitStat","UnitArmor","UnitAttackPower","UnitRangedAttackPower","UnitDamage","UnitAttackSpeed","GetSpellBonusDamage","GetSpellBonusHealing","GetCritChance","UnitHealthMax","UnitPowerMax","GetInventoryItemLink"}) do
 local real=_G[name];if real then _G[name]=function(...) assert(not mockCombat,name.." read during a fight");return real(...) end end
end
for i=1,4 do local f=CreateFrame("Frame","GroupLootFrame"..i);f:Hide();f.IconFrame=CreateFrame("Frame");_G["GroupLootFrame"..i]=f end
marks={};local mark=S.bags.mark;S.bags.mark=function(b,face,...) marks[b]=face end
function roll(i,id,n) local f=_G["GroupLootFrame"..i];f.rollID=id;f:Show();mockStart(id,mockItem(n),60) end
function over(i,id) _G["GroupLootFrame"..i]:Hide();mockEnd(id) end
function fight() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED") end
function peace() mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED") end
function images(n) local last=0;for i=1,n do mockTime=mockTime+.017;if advance() then last=i end;assert(not A.lastError and not A.lastTipError and not S.beta.lastError and not S.signs.lastError,A.lastError or A.lastTipError or S.beta.lastError or S.signs.lastError) end;return last end
function key(n) return L.parse(mockItem(n)).key end
-- Pieces of his level that are not in his bags, one in so many.
function pieces(most)
 local ids={};for id,i in pairs(db.items) do if i.kind and i.ilvl and not i.suffix and (i.q or 0)>=2 and (DeltaSimLevels[id] or 60)<=S.live.level and (DeltaSimLevels[id] or 60)>S.live.level-10 and L.parse(mockItem(id)) and not A.cached(key(id)) then ids[#ids+1]=id end end
 table.sort(ids);local out={};for j=1,#ids,math.max(1,math.floor(#ids/most)) do out[#out+1]=ids[j] end;return out
end
-- What his tooltip says. At level 60, what each statistic is worth is measured after the fight (Shares.lua): Shift is not compared there.
function numbers(item) return (table.concat(V.lines(item,V.of(item,A.cached(item.key)),S.live.level<60 or nil),"\n"):gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
'''
def fighter(name,level):
    if level==60:
        import shares
        vm=shares.raider(*(name.split('.')+[None])[:2])
    elif name in beta.ROLE:vm=beta.session(name,level)
    else:
        vm=advice.session(*(name.split('.')+[None])[:2],level,'Alliance','',lang='fr');vm.execute('DeltaSim.beta.set(true)')
    vm.execute(SETUP,name='tests/melee.py')
    return vm

def dice(name,level):
    """Rolls that start during a fight: the arrow on the window of the game, the same numbers as after it, and nothing for the others."""
    vm=fighter(name,level)
    print(vm.execute(r'''
local name=...
local list=pieces(12);local shown,longest,told=0,0,{}
fight();assert(images(3)<3,"something still works")
for j,n in ipairs(list) do
 roll(1,100+j,n);local k,took=key(n),nil
 for i=1,3000 do images(1);if i>10 and A.cached(k) and not S.beta.awake then took=i;break end end
 assert(took,"no answer for "..n);longest=math.max(longest,took)
 images(20);assert(images(20)==20) -- the time that is left is still read
 told[n]=numbers(L.parse(mockItem(n)));local face=S.bags.face(L.rolls[1].item);assert(marks[GroupLootFrame1.IconFrame]==face,tostring(face))
 if face=="up" then shown=shown+1 end
 over(1,100+j);assert(images(15)<12,"works for nobody")
end
assert(not (S.frame and S.frame:IsShown()) and not (S.rollFrame and S.rollFrame:IsShown()))
peace();quiet()
-- After the fight, from nothing: the same.
A.reset();quiet();fight();peace()
local other=0
for n,text in pairs(told) do
 local item=L.parse(mockItem(n));GameTooltip:Hide();roll(1,500+n,n);for i=1,400 do images(1);if A.cached(item.key) then break end end
 quiet();local now=numbers(item);if now~=text then
  -- More fights since: another digit, never another word.
  other=other+1;assert(now:gsub("[%d,]+","0")==text:gsub("[%d,]+","0"),n.."\n"..text.."\n--\n"..now)
 end
 over(1,500+n);quiet()
end
return ("%s %d: %d rolls during a fight, %d arrows, %d images at most, %d numbers more precise after it OK"):format(name,S.live.level,#list,shown,longest,other)''',name))
def mouse(name,level):
    """A piece under the mouse during a fight: its answer comes, and stops coming when the mouse leaves. What the fight changes is not guessed."""
    vm=fighter(name,level)
    print(vm.execute(r'''
local name=...
local list=pieces(8);local tip=GameTooltip
local function written() local t={};for i=1,tip:NumLines() do t[i]=(tip:GetLeftLine(i):GetText() or "") end;return table.concat(t,"\n") end
fight()
local n=list[1];tip:hover(mockItem(n));local first=written()
for i=1,600 do images(1);if A.cached(key(n)) then break end end
assert(A.cached(key(n)),"no answer under the mouse");assert(written()~=first,first)
for i=1,900 do if images(1)==0 then break end end;assert(images(5)<5,"works after its answer")
-- The mouse leaves before the answer: nothing goes on.
tip:hover(mockItem(list[2]));images(2);tip:Hide();images(3);assert(images(5)<5 and not A.cached(key(list[2])),"goes on without the mouse")
-- The bags are not read, and their signs stay away.
mockEvent("BAG_UPDATE_DELAYED");assert(images(5)<5,"reads the bags")
-- Another weapon in the middle of the fight: the outfit is not known any more, nothing is said until the end.
tip:hover(mockItem(n));images(2);local said=written();mockEvent("PLAYER_EQUIPMENT_CHANGED",16);assert(S.stale);assert(written()~=said,"the answer of another weapon stays: "..written())
tip:hover(mockItem(list[3]));images(40);assert(not A.cached(key(list[3])));local count=tip:NumLines();roll(1,900,list[4]);images(100);assert(not A.cached(key(list[4])) and not marks[GroupLootFrame1.IconFrame])
peace();for i=1,900 do images(1);if A.cached(key(list[4])) then break end end
images(30);assert(A.cached(key(list[4])),"no answer after the fight");over(1,900);quiet()
-- Switched off: no answer, during a fight as after it.
A.set(false);fight();roll(1,901,list[5]);tip:hover(mockItem(list[6]));images(60);assert(not marks[GroupLootFrame1.IconFrame]);over(1,901);peace()
return ("%s %d: under the mouse during a fight, gone with it, a weapon changed, switched off OK"):format(name,S.live.level)''',name))

def early():
    """A fight that starts while everything is searched: the goals, the bags, the numbers of the page. Whoever held the engine lets it go."""
    vm=fighter('ROGUE',60)
    print(vm.execute(r'''
local list=pieces(40);DeltaSimDB.goalsAuto=true;local waited=0
for j=1,12 do
 S.changed("x");if S.goals.forget then S.goals.forget() end;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
 S.essential.navigate(j%3+1);S.Draw();images(3*j)
 fight();assert(not S.frame:IsShown());roll(1,300+j,list[j]);local took
 for i=1,900 do images(1);if A.cached(key(list[j])) then took=i;break end end
 assert(took,"held by "..tostring(S.engaged()).." "..tostring(S.planner.running).." "..tostring(S.goals.holding).." "..tostring(S.worth.holding).." "..tostring(S.bench.holding).." "..tostring(S.beta.holding).." fight "..j)
 waited=math.max(waited,took);over(1,300+j);peace();images(2)
end
quiet()
return "A fight in the middle of everything: twelve rolls answered, "..waited.." images at most OK"'''))

PARTS=['dice','mouse','early']
if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    each=dict(dice=[('PALADIN',40),('PRIEST.holy',40),('WARRIOR.tank',40),('HUNTER',20),('ROGUE',60),('PRIEST.holy',60)],mouse=[('PALADIN',40),('MAGE',60)])
    parallel.run("melee",[(name,args) for name in names for args in each.get(name,[()])])
