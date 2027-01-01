"""The DPS below level 60, in beta (Beta.lua): nothing changes until the player asks for it; then the worn equipment has a number,
each piece has what it brings to it, and the two agree with fights of their own. Level 60 never sees any of it.
Add --zip <archive>, or the names of functions to run."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import advice

WORN={('PALADIN',38):"16=13042,1=3836,3=4835,5=2870,7=4831,8=8160,11=2933"}
# One name for each engine: its class, then its role when the class has two. The role is the page that the player reads.
ROLE={'PALADIN':'retribution','ROGUE':None,'WARRIOR':'fury','MAGE':'frost','HUNTER':None,'PRIEST':'shadow','WARLOCK':'affliction',
 'SHAMAN':'elemental','SHAMAN.enhancement':'enhancement','DRUID':'balance','DRUID.cat':'cat','PRIEST.smite':'smite',
 'WARRIOR.tank':'tank','PALADIN.tank':'tank','DRUID.bear':'bear'}
HOLD=('WARRIOR.tank','PALADIN.tank','DRUID.bear') # those who hold, when they ask for their damage
# The points of the way that the addon advises, in its order: the offline client gives no talents.
LEARNED={'ROGUE':{20:'-320032001',30:'-320033011201131',40:'-3200330212012321051',55:'025300002-3200330212012321351'},
 'PALADIN':{20:'--05203001',38:'--0523301120130134',40:'--05233011201301351'},
 'WARRIOR':{20:'-05051',30:'-0505300340001',40:'-050530035122100211'},
 'HUNTER':{20:'53200001',30:'53200015041',40:'5320001505101251'},
 'PRIEST':{20:'02--00522',30:'02--005520012013',40:'02--5055210120130004'},'WARLOCK':{20:'155',30:'25500303000201',40:'25500313000201351'},
 'SHAMAN':{20:'2500301',30:'3500331023001',40:'3500331023101351'},'DRUID':{20:'551',30:'553222011',40:'5532220115001301'},
 'SHAMAN.enhancement':{20:'-0520301',30:'-0530303100312',40:'-05303031003121225'},'DRUID.cat':{20:'-50230001',30:'-502300021230021',40:'-50230002123112125001'},
 'WARRIOR.tank':{20:'--05051',30:'--050530120301001',40:'--050530120301021341'},'PALADIN.tank':{20:'-053021',30:'-05302102313001',40:'-05302102313501401',50:'-05302102313501531-501'},
 'DRUID.bear':{20:'-502301',30:'-502303321000101',40:'-5023033212311012101'},
 'PRIEST.smite':{20:'515',30:'525035000000001',40:'525035000000001-00505'},
 'MAGE':{20:'2300002--04',30:'2300002--0520300301',40:'2300002--0532300301013012'}}
LUA='''
V,B,Q,L=S.verdict,S.beta,S.guess,S.loot
function lines(id,shift)
 local item=S.loot.parse(mockItem(id))
 return (table.concat(V.lines(item,V.of(item,S.loot.plan(item)),shift or "stats"),"\\n"):gsub("|T[^|]*native.tga:10:[^|]*|t","#"):gsub("|T[^|]*|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""))
end
-- Pieces that this character could wear, one after another, in any place.
function pieces(most,salt)
 local ids,out={},{}
 for id,i in pairs(db.items) do local reach=W.reach(id);if i.kind and not i.suffix and reach and reach<=level+2 and reach>=level-15 then ids[#ids+1]=id end end
 table.sort(ids)
 for n=1,#ids do
  local id=ids[(n*7919+salt)%#ids+1]
  local item=S.loot.parse(mockItem(id))
  local slot=item and item.slots[(n%#item.slots)+1]
  if slot and L.trial(L.baseline(),item,slot) and F.trained(item.info)~=false then out[#out+1]={item=item,slot=slot};if #out==most then break end end
 end
 return out
end
-- Until nobody works any more: the fights, the bags, then the goals, that are read again for them. On a slow machine they end long after the fights, and
-- show meanwhile what they said before.
function settle() for i=1,1300 do pcall(mockDrain,300);if not B.awake and S.auto.idle() and not S.goals.awake then return end end error("the beta never rests") end
'''
def session(name,level,beta=True,worn=None,lang='fr'):
    vm=advice.session(name.split('.')[0],ROLE[name],level,'Alliance',worn or WORN.get((name,level),''),lang=lang,talents=LEARNED.get(name,{}).get(level,''))
    vm.execute(LUA,name='tests/beta.py')
    if level in LEARNED.get(name,{}):vm.execute('assert(not S.live.unreadable and M.points(S.live.talents)==level-9,"these talents are not those of this level")')
    # A tank has fights when it is his damage that he asks for (tests/low_tank_dps.py).
    if name in HOLD:vm.execute('S.roles.aim("damage")')
    if beta:vm.execute('B.set(true);assert(B.on());settle()')
    return vm

def spared(name,level):
    """The goals are not searched again for fights that change nothing of them, and the Workshop only reads the lines that the fights speak of:
    a search and a list made from nothing say the same, to the last digit."""
    vm=session(name,level)
    vm.execute('DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end')
    print(vm.execute('''
local E,G,R=S.essential,S.goals,S.workshop.rooms.pieces
local function flat(v,deep)
 if type(v)=="number" then return ("%.17g"):format(v) elseif type(v)~="table" then return type(v)=="function" and "f" or tostring(v) elseif deep>6 then return "." end
 local keys,out={},{};for k in pairs(v) do if type(k)~="table" and k~="info" and k~="item" then keys[#keys+1]=k end end
 table.sort(keys,function(a,b) return tostring(a)<tostring(b) end)
 for j,k in ipairs(keys) do out[j]=tostring(k)..":"..flat(v[k],deep+1) end
 return "{"..table.concat(out,",").."}"
end
local function goals() local out={};for _,row in ipairs(G.rows) do out[#out+1]=row.key..flat(row.values,0) end;table.sort(out);return table.concat(out,"\\n") end
local function list() local out={};for j,row in ipairs(R.shown) do out[j]=row.key..flat(row.change,0)..tostring(row.rank)..("%.17g"):format(row.order) end;return table.concat(out,"\\n") end
local function page() E.navigate(2);S.Draw();settle();pcall(mockDrain,20000);settle();assert(not G.error and not S.lastDrawError,G.error or S.lastDrawError) end
local function room(slot) E.lab("pieces",slot);S.Draw();settle();S.Draw();settle();assert(not S.lastDrawError,S.lastDrawError) end
page();page()
local work,stamp,places=G.work,B.stamp,goals()
-- What the lists of the Workshop ask for moves the stamp of the fights. The places that read none of it stand.
local kept,again=0,0
for _,slot in ipairs({16,13,1,8,10,11}) do
 room(slot)
 local before=B.stamp;page()
 if before~=stamp then if G.work==work then kept=kept+1 else again=again+1 end end
 work,stamp=G.work,B.stamp
 local now=goals();G.forget();page();assert(goals()==now,"a search from nothing says something else after place "..slot);work,stamp=G.work,B.stamp
end
-- The list: other fights are over, only some of its lines are read again. A piece on the screen may play its own meanwhile: until none does.
-- In one image, or the lines that pass on the screen while a slow machine puts the others in order would keep their estimate, and nobody sees them any
-- more. That a list read in several images says the same: spread.
mockTicks(0)
local calls,row=0,F.row;function F.row(...) calls=calls+1;return row(...) end
local function read(whole) R.known=nil;if whole then R.plain=nil end;S.bench.show("nobody",{});calls=0;room(16);return calls end
local all
for i=1,30 do local turns=B.turns;all=read(true);if B.turns==turns then break end;assert(i<30,"the fights never end") end
local whole=list();local some=read();assert(list()==whole,"another list");F.row=row
assert(some>0 and some<.7*all,some.." of "..all)
return string.format("%s %d: %d searches spared, %d done again, %d lines read in place of %d, the same numbers OK",B.who(),level,kept,again,some,all)'''))

def stale():
    """What a list of the Workshop or a search of the goals keeps from the one before falls with all that weighs in it: the talents that he
    tried and then learned, where his talents go, a second weapon, plate, a point of weapon skill. The same words as read from nothing."""
    HELP='''
E,G,R=S.essential,S.goals,S.workshop.rooms.pieces
DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
-- More fights of his own move the whole of it, and how sure a line is: no part of what is asked here.
local loose={dps=true,margin=true,low=true,high=true,n=true}
local function flat(v,deep)
 if type(v)=="number" then return ("%.10g"):format(v) elseif type(v)~="table" then return type(v)=="function" and "f" or tostring(v) elseif deep>6 then return "." end
 local keys,out={},{};for k in pairs(v) do if type(k)~="table" and k~="info" and k~="item" and not loose[k] then keys[#keys+1]=k end end
 table.sort(keys,function(a,b) return tostring(a)<tostring(b) end)
 for j,k in ipairs(keys) do out[j]=tostring(k)..":"..flat(v[k],deep+1) end
 return "{"..table.concat(out,",").."}"
end
function rest() for i=1,60 do pcall(mockDrain,3000);if not (B.awake or not S.auto.idle() or R.reading) then break end end;assert(not G.error and not S.lastDrawError and not B.lastError,tostring(G.error)..tostring(S.lastDrawError)..tostring(B.lastError)) end
function page(n) for i=1,2 do E.navigate(n);S.Draw();rest() end end
function room(slot) E.lab("pieces",slot);S.Draw();rest();S.Draw();rest() end
local function goals() local out={};for _,row in ipairs(G.rows) do out[#out+1]=row.key..flat(row.values,0) end;table.sort(out);return table.concat(out,"\\n") end
local function list() local out={};for j,row in ipairs(R.shown) do out[j]=row.key..flat(row.change,0)..("%.10g"):format(row.order) end;return table.concat(out,"\\n") end
-- Fights of a weapon that he looks at: the list is read again for them.
function fight() local n=B.stamp;for _,one in ipairs(pieces(400,3)) do if one.item.info.low then lines(one.item.id);rest();if B.stamp>n then break end end end end
function whole(slot,why)
 local function again() R.known=nil;S.bench.show("nobody",{});room(slot) end
 page(4);room(slot)
 -- Until a piece on the screen asks for no fight of its own any more: the list that is kept is the one that is compared.
 for i=1,30 do local turns=B.turns;again();if B.turns==turns then break end;assert(i<30,"the fights never end") end
 local kept=list();R.plain=nil;S.version=(S.version or 0)+1;again();assert(kept==list(),"the list keeps an answer of before: "..why)
 page(2);local kept=goals();G.forget();page(2);assert(kept==goals(),"the goals keep an answer of before: "..why)
end
'''
    def client(name,level):
        vm=session(name,level);vm.execute(HELP,name='tests/beta.py');return vm
    vm=client('ROGUE',40)
    vm.execute('''
learned="-320033011201131";mockEvent("PLAYER_TALENT_UPDATE");rest();room(16)
assert(S.workshop.change(function(z) z.talents=DeltaSimCharacter.ParseTalentString("025300002-3200330212012321351") end,"talents"));rest();room(16)
learned="025300002-3200330212012321351";mockEvent("PLAYER_TALENT_UPDATE");rest();assert(S.same(S.live.talents,S.sheet.talents))
fight();whole(16,"talents tried, then learned")
for j,build in ipairs(S.companion.builds()) do if j<=3 then room(16);S.companion.choose(build);rest();fight();whole(16,"where his talents go") end end''')
    vm=client('WARRIOR',20)
    vm.execute('''
local both=false;CanDualWield=function() return both end
local one;for id,i in pairs(db.items) do if i.wt=="Sword" and i.hand~=4 and i.low and not i.suffix and (W.reach(id) or 99)<=19 and (W.reach(id) or 0)>=15 and (not one or id<one) then one=id end end
worn39[16],worn39[17]=one,nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",16);S.read(true);rest();room(17)
both=true;fight();whole(17,"a second weapon")''')
    vm=client('PALADIN',40)
    vm.execute('''
local plate=false;C_PlayerInfo={CanUseItem=function(id) return (DeltaSimHeavyArmor[id] or 0)<4 or plate end}
for slot,id in pairs(worn39) do if (DeltaSimHeavyArmor[id] or 0)>=4 then worn39[slot]=nil end end
mockEvent("PLAYER_EQUIPMENT_CHANGED",5);S.read(true);rest();room(5)
local function waits() local n=0;for _,row in ipairs(R.shown) do if row.change and row.change.armor then n=n+1 end end;return n end
assert(waits()>0);plate=true;fight();page(2);room(5);assert(waits()==0,waits().." pieces of plate still wait for a trainer");whole(5,"plate")''')
    vm=client('PALADIN',40)
    vm.execute('''
local lacks={}
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="line "..id,rank=200-(lacks[id] or 0),maxRank=200,modifier=0} end}
local function find(kind) local best;for id,i in pairs(db.items) do if i.wt==kind and i.hand==4 and i.low and not i.suffix and (W.reach(id) or 99)<=40 and (W.reach(id) or 0)>=32 and M.fits(i,16) and (not best or id<best) then best=id end end;return best end
worn39[16],worn39[17]=find("Sword"),nil;lacks[55]=40
mockEvent("PLAYER_EQUIPMENT_CHANGED",16);mockEvent("SKILL_LINES_CHANGED");S.read(true);rest()
assert(S.workshop.change(function(z) local ok,why=M.equip(z,16,find("Mace"));if not ok then return why end end,"mace"));rest();room(16)
lacks[55]=0;mockEvent("SKILL_LINES_CHANGED");rest();whole(16,"a point of weapon skill")''')
    print("What the lists keep falls with the talents learned, where they go, a second weapon, plate and a point of weapon skill OK")

def paired(name):
    """A piece changed with the page Combat open: that page and the pieces under the mouse both ask for fights. One waits for the other, and
    both end: in turns, each would throw away what the other began, image after image. Two to four thousand fights are enough, on any machine."""
    vm=session(name,40)
    print(vm.execute('''
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.navigate(3);S.Draw();settle()
local other;for _,one in ipairs(pieces(400,3)) do if one.item.info.low and one.slot==16 then other=one.item.id;break end end
worn39[16]=other;if db.items[other].hand==4 then worn39[17]=nil end
mockEvent("PLAYER_EQUIPMENT_CHANGED",16);for i=1,3 do advance() end;S.Draw()
for _,one in ipairs(pieces(60,7)) do lines(one.item.id) end
assert(B.awake and S.fight.hungry())
local turns,calls=B.turns,engineCalls
mockUntil(function() assert(engineCalls-calls<6000,"each throws away what the other began");return not (B.awake or S.fight.hungry()) end,"the page waits, and nobody works")
assert(B.turns>turns)
return string.format("%s 40: the page Combat and the pieces under the mouse end what they asked for in %d fights OK",B.who(),engineCalls-calls)'''))

def switch(name,level):
    """Off, the addon says what it said before, word for word. On, then off again: the same words are back."""
    vm=session(name,level,False)
    print(vm.execute('''
assert(B.possible() and not B.on() and S.worth()==nil and S.sheet.at==nil and B.hint()==S.text("beta.hint"))
local list,before=pieces(12,5),{}
for j,one in ipairs(list) do before[j]=lines(one.item.id,true);assert(not before[j]:find("DPS",1,true) or before[j]:find("DPS",1,true) and S.companion.applies(),before[j]) end
local engine,unit=S.engine,S.unit
B.set(true);settle()
assert(B.on() and B.hint()==nil and S.engine==S.class.engine and S.sheet.at==level and S.live.at==level and not S.profile().error,S.profile().error)
local told=0
for j,one in ipairs(list) do lines(one.item.id) end
settle()
for j,one in ipairs(list) do local text=lines(one.item.id,true);if text:find("DPS",1,true) then told=told+1;assert(text:find("êta",1,true),text) end end
assert(told>=8,told.." of "..#list.." pieces have their DPS")
B.set(false);pcall(mockDrain,2000)
assert(not B.on() and S.engine==engine and S.unit==unit and S.sheet.at==nil and S.live.at==nil and S.worth()==nil)
for j,one in ipairs(list) do local now=lines(one.item.id,true);assert(now==before[j],before[j].."\\n---\\n"..now) end
return string.format("%s level %d: the same words before and after, %d pieces of %d with their DPS meanwhile OK",B.who(),level,told,#list)'''))

def honest(name,level):
    """What the page tells of a piece, against fights that it never saw: nearly always inside its margin."""
    vm=session(name,level)
    print(vm.execute('''
local base=L.baseline()
local ref=M.build(base,DeltaSimDB);assert(not ref.error and ref.level==level and ref.target.level==(ref.options.aim and level-3 or level) and ref.target.front,tostring(ref.error)) -- a tank meets two elites, a little lower
local list=pieces(26,11)
-- Asked once from far, then as the piece that the player looks at.
for near=1,2 do
 for _,one in ipairs(list) do one.trial=L.trial(base,one.item,one.slot);one.told=B.tell(base,one.trial,one.slot,near==2 and one.item.key or nil) end
 settle()
 for _,one in ipairs(list) do one[near]=B.tell(base,one.trial,one.slot,near==2 and one.item.key or nil) end
end
local worn=DeltaSimEngine.Run(ref,1500,987654)
local inside,all,far,sum,worth={0,0},0,"",0,0
for _,one in ipairs(list) do
 local p=M.build(one.trial,DeltaSimDB)
 if not p.error and one[2] then
  all=all+1
  local delta,margin=S.pairedDiff(worn.samples,DeltaSimEngine.Run(p,1500,987654).samples,1500)
  worth=worth+math.abs(delta)/worn.dps
  for near=1,2 do
   local g=one[near]
   if g then
    local gap=math.abs(g.delta-delta)
    if gap<=math.sqrt(g.margin^2+margin^2) then inside[near]=inside[near]+1 elseif near==2 then far=far..string.format(" %s %+.2f and not %+.2f (within %.2f);",one.item.info.name,g.delta,delta,g.margin) end
    if near==1 then sum=sum+gap/worn.dps end
   else inside[near]=inside[near]+1 end
  end
 end
end
assert(all>=18,all);assert(inside[1]>=all-3 and inside[2]>=all-2,inside[1].." and "..inside[2].." of "..all..far)
local dps,n=B.total()
assert(math.abs(dps/worn.dps-1)<.04,dps.." and not "..worn.dps)
return string.format("%s level %d: %.0f DPS; %d pieces, the estimate is %.2f %% of the DPS away, for pieces worth %.2f %%; inside its margin %d times, with fights of their own %d times OK",B.who(),level,dps,all,100*sum/all,100*worth/all,inside[1],inside[2])'''))

def bar():
    """The bar, its number and its colour say the same thing, and the list is in the order of what it says."""
    vm=session('PALADIN',38)
    print(vm.execute('''
local list,seen=pieces(60,3),{up=0,down=0,same=0}
local base=L.baseline()
for _,one in ipairs(list) do lines(one.item.id) end
settle()
for _,one in ipairs(list) do
 F.near=one.item.key
 local row=F.row(base,F.total(base),one.item,one.slot);F.near=nil
 local v=V.of(one.item,{facts={level=level,rows={row}}},{method="facts"}).rows[1]
 local gap,low,high,half=V.scale(v)
 if gap then
  assert(low<=gap+1e-9 and high>=gap-1e-9 and half>=math.abs(gap),one.item.info.name)
  local face=V.tone(v);seen[face]=(seen[face] or 0)+1
  assert(face~="up" or low>=0 and gap>0,one.item.info.name);assert(face~="down" or high<=0 and gap<0,one.item.info.name)
  local fights=row.list.fights
  if fights then
   assert(fights.margin>=0 and fights.dps>0 and (V.lead(v)==fights or math.abs(fights.delta)<.05 or V.against(v)),one.item.info.name)
   -- When nothing helps to hold on, no answer is on the other side of its own number.
   local hold=false;for _,fact in ipairs(row.list) do if fact.delta and not fact.neutral and W.side(fact)~="kill" then hold=true end end
   if not hold and face=="up" then assert(fights.delta>0,one.item.info.name) elseif not hold and face=="down" then assert(fights.delta<0,one.item.info.name) end
  end
 end
end
assert(seen.up>=5 and seen.down>=5,seen.up.." "..seen.down)
return string.format("The bar: %d pieces, %d better, %d worse, %d uncertain, each number on the side of its colour OK",#list,seen.up,seen.down,seen.same)'''))

def sixty():
    """The answer for level 60 that a character reads from level 50 on is the same with the beta. Level 60 ends the beta."""
    vm=session('ROGUE',55,False)
    vm.execute('''
list=pieces(8,21);at60={}
function ahead(item) local v=V.of(item,S.loot.plan(item));return v.ahead and string.format("%.17g %.17g",v.ahead.row.delta,v.ahead.row.margin) or "none" end
mockBags[0]={};for j,one in ipairs(list) do mockBags[0][j]=mockItem(one.item.id) end
DeltaSimDB.lootAuto=true;S.auto.set(true);mockEvent("BAG_UPDATE_DELAYED");pcall(mockDrain,60000)
for j,one in ipairs(list) do at60[j]=ahead(one.item) end''')
    print(vm.execute('''
local some=0;for j=1,#list do if at60[j]~="none" then some=some+1 end end
assert(some>=2,some)
B.set(true);settle();mockEvent("BAG_UPDATE_DELAYED");pcall(mockDrain,60000)
for j,one in ipairs(list) do assert(ahead(one.item)==at60[j],one.item.info.name.." "..ahead(one.item).." "..at60[j]) end
-- One level after another until the last one: the sheet loses its level of fight, its number is that of level 60.
function UnitLevel() return 60 end
mockEvent("PLAYER_LEVEL_UP",60);pcall(mockDrain,60000);S.read()
assert(S.live.level==60 and not B.on() and not B.possible() and S.sheet.at==nil and S.live.at==nil and S.profile().level==60 and S.context.current().key~="beta")
return "Level 60: "..some.." answers for later are the same to the last digit with the beta, and nothing of it is left at level 60 OK"'''))

def roles():
    """A Paladin who heals, or who tanks to hold, has no fights: nothing of the beta is his. Neither is it of a character who is not there yet."""
    vm=session('PALADIN',38,False)
    print(vm.execute('''
-- Off, one button of the page offers it, and the page of the role says that it exists. A click, and the number is there.
local E,T=S.essential,S.text
local function view() E.navigate(1);S.Draw();pcall(mockDrain,20000);return E.model() end
local v=view()
assert(v.offer and v.offer.label==T("beta.try") and v.roles and #v.contexts==3 and v.unit~="DPS")
local known=S.fight.model().known
assert(known and #known.actions==4 and known.text[2]==T("beta.offer"))
v.offer.run();settle()
v=view()
assert(B.on() and not v.offer and v.value and v.unit=="DPS" and v.roles and #v.contexts==3,"the beta keeps the choice of the role")
assert(not S.fight.model().known)
return "Offered in one click, and the roles stay at the bottom of the page OK"'''))
    print(vm.execute('''
DeltaSimDB.beta=true
S.roles.choose("holy");pcall(mockDrain,20000)
assert(not B.possible() and not B.on() and S.engine==nil and S.sheet.at==nil and S.worth()==nil and B.hint()==nil)
S.roles.choose("retribution");pcall(mockDrain,20000)
assert(B.on() and S.engine=="mana" and S.sheet.at==level)
return "Roles: only the one who strikes has a DPS below level 60 OK"'''))
    # Before the first level of the beta, the page says which one it is: ten, or the one that teaches a Druid to be a cat.
    for name,level,first in (('WARLOCK',9,10),('DRUID.cat',19,20),('DRUID',19,None),('WARLOCK',10,None)):
        vm=advice.session(name.split('.')[0],ROLE[name],level,'Alliance','')
        vm.execute('DeltaSimDB.beta=true;S.read();mockDrain(20000)')
        on,hint=vm.eval('S.beta.on()'),vm.eval('S.beta.hint()')
        assert on==(first is None) and hint==(None if on else vm.eval('S.text')('beta.soon',first)),(name,level,on,hint)
        assert on or vm.eval('S.engine')is None and vm.eval('S.fight.ways().dps')is None
    print("Level 10 opens it, and level 20 for a cat OK")
    # Where a real fight stands among those of real players: the words follow the table. Seven Elemental Shamans are no crowd.
    said=vm.execute('''
local B,out,crowd=DeltaSim.beta,{},0
for key,r in pairs(B.real) do assert(DeltaSim.texts["folk."..key],key);assert(r[1]>=20 and r[2]<r[3] and r[3]<r[4],key);out[#out+1]=key;crowd=crowd+r[1] end
DeltaSim.class={key="PALADIN"}
for ratio,word in pairs({[1.3]="top",[1]="high",[.95]="mid",[.5]="low"}) do assert(B.place(ratio)==word,ratio) end
DeltaSim.class={key="SHAMAN",combat={key="SHAMAN.enhancement"}};assert(B.who()=="SHAMAN.enhancement" and B.place(.9)=="top")
DeltaSim.class={key="SHAMAN",combat={}};assert(B.who()=="SHAMAN" and B.place(.9)==nil)
table.sort(out);assert(#out==13);return table.concat(out,", ")..", "..crowd.." outfits"''')
    print("Where a real fight stands among real players: %s OK"%said)

def coats(name,level):
    """An oil, a stone or a poison has its DPS, the one that fights of their own give. Without the beta, its statistics only."""
    vm=session(name,level,False)
    print(vm.execute("""
for _,e in ipairs(S.tips.rows()) do assert(e.worth==nil,e.name) end
B.set(true);settle()
for i=1,3 do S.tips.rows();settle() end
local base,out=L.baseline(),{}
local alone=DeltaSimEngine.Run(M.build(base,DeltaSimDB),4000,11).dps
for _,e in ipairs(S.tips.rows()) do
 local w=assert(e.worth,e.name)
 local z=M.copy(base);e.put(z)
 local p=M.build(z,DeltaSimDB);assert(not p.error,p.error)
 local gain=DeltaSimEngine.Run(p,4000,11).dps-alone
 assert(w.delta>0 and math.abs(gain-w.delta)<=w.margin,string.format("%s: %.2f +- %.2f, and %.2f in fights of its own",e.name,w.delta,w.margin,gain))
 out[#out+1]=string.format("%s %+.1f (%+.1f)",e.name,w.delta,gain)
end
assert(#out>0);return S.class.key.." level "..level.." on "..string.format("%.0f",alone).." DPS: "..table.concat(out,", ").." OK" """))

def hands(name):
    """Two weapons in the wrong hands: said with what the change brings, tried in one click, and never once they are right."""
    for worn,wrong in (('16=3849,17=19552,5=2870',True),('16=19552,17=3849,5=2870',False)):
        vm=session(name,40,worn=worn)
        vm.globals().wrong=wrong
        told=vm.execute("""
local function find() for _,e in ipairs(S.tips.rows()) do if e.key=="tip/hands" then return e end end end
for i=1,3 do find();settle() end
local e=find()
if not wrong then assert(not e,"they are right already");return end
assert(e and e.worth.delta>e.worth.margin,"nobody said it")
local base=L.baseline();local z=M.copy(base);e.put(z)
assert(z.gear[16]==19552 and z.gear[17]==3849)
local gain=DeltaSimEngine.Run(M.build(z,DeltaSimDB),4000,11).dps-DeltaSimEngine.Run(M.build(base,DeltaSimDB),4000,11).dps
assert(math.abs(gain-e.worth.delta)<=e.worth.margin,gain.." and "..e.worth.delta)
-- Tried on the sheet, in one click, from the page of the equipment.
DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.advise("tip/hands");S.Draw();assert(not S.lastDrawError,S.lastDrawError)
S.essentialModel().action.run();S.Draw();assert(S.sheet.gear[16]==19552 and S.sheet.gear[17]==3849 and S.live.gear[16]==3849)
return string.format("%+.1f DPS (%+.1f)",e.worth.delta,gain)""")
        if told:print('%s level 40, two weapons in the wrong hands: %s, tried in one click, and nothing once they are right OK'%(name,told))

def blows(level):
    """An elemental Shaman below level 35 strikes when he spares his mana, and no fight here plays it: a weapon that hits harder is worth
    something between nothing and what the real ones get from it, and the margin holds both ends. Later, nothing."""
    vm=session('SHAMAN',level)
    print(vm.execute('''
local base=L.baseline()
local function edge(i) return (i.low+i.high)/2/i.speed end
-- The softest and the hardest blade that he can hold and that has nothing else.
local soft,hard
local ids={};for id in pairs(DeltaSimCatalog.items) do ids[#ids+1]=id end;table.sort(ids)
for _,id in ipairs(ids) do
 local i=DeltaSimCatalog.items[id]
 if i.low and i.speed and not i.ranged and not next(i.stats or {}) and not i.effects and i.q==1 and (i.req or 1)<=level and M.fits(i,16) and i.wt=="Mace" and i.hand~=4 then
  if not soft or edge(i)<edge(DeltaSimCatalog.items[soft]) then soft=id end
  if not hard or edge(i)>edge(DeltaSimCatalog.items[hard]) then hard=id end
 end
end
assert(soft and hard and soft~=hard,"no plain blade")
local worn=M.copy(base);worn.gear[16],worn.gear[17]=soft,nil
local trial=M.copy(worn);trial.gear[16]=hard
B.tell(worn,trial,16);settle();local up=B.tell(worn,trial,16);assert(up,"nothing said")
local more=edge(DeltaSimCatalog.items[hard])-edge(DeltaSimCatalog.items[soft])
if S.live.level<35 then
 assert(math.abs(up.delta-.14*more)<.01,up.delta.." for "..more);assert(up.margin>=.14*more-.01,up.margin)
 B.tell(trial,worn,16);settle();local down=B.tell(trial,worn,16);assert(down and math.abs(down.delta+.14*more)<.01,"the other way round")
else assert(math.abs(up.delta)<.01,up.delta) end
return string.format("SHAMAN level %d: a blade of %.1f damage/s more is worth %+.2f DPS, give or take %.2f OK",level,more,up.delta,up.margin)'''))
def points(name,level):
    """In the trees of the way to 60, what the next point of a talent adds: the number that fights of its own give, and only where a point
    can go today. Nothing without the beta."""
    import display,ui
    vm=session(name,level,False);ui.bind(vm)
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    vm.execute("""if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.lab("talents");R=S.workshop.rooms.talents;R.view="trees";S.Draw();trees=DeltaSimData.talentTrees
function each(fn) for _,tr in ipairs(trees) do for _,v in ipairs(tr.talents) do fn(v) end end end
each(function(v) assert(R.worth(v,S.live.talents)==nil,v.key) end)
B.set(true);for i=1,12 do S.Draw();settle() end""")
    told=vm.execute("""
local base,n,most=L.baseline(),0,{}
local alone=DeltaSimEngine.Run(M.build(base,DeltaSimDB),4000,11).dps
each(function(v)
 local gain,z=R.worth(v,S.live.talents),M.copy(base)
 local free=M.rank(z,v,1)
 assert((gain~=nil)==free,v.key.." has a number and no point to take, or the other way round")
 if free then assert(gain,"nothing yet for "..v.key);n=n+1;most[#most+1]={v=v,z=z,gain=gain} end
end)
table.sort(most,function(a,b) return a.gain.delta>b.gain.delta end)
local out={}
for j=1,math.min(4,#most) do
 local q=most[j]
 local own=DeltaSimEngine.Run(M.build(q.z,DeltaSimDB),4000,11).dps-alone
 assert(math.abs(own-q.gain.delta)<=q.gain.margin+.004*alone,string.format("%s: %.2f +- %.2f, and %.2f in fights of its own",q.v.key,q.gain.delta,q.gain.margin,own))
 out[j]=string.format("%s %+.1f (%+.1f)",q.v.name,q.gain.delta,own)
end
S.Draw();assert(not S.lastDrawError,S.lastDrawError)
-- He takes a point away to see: what is left, against his talents, as in fights of its own. A build for level 60 waits for its points.
local H,gone=S.companion,nil
assert(R.trial(H.road())==nil)
each(function(v) local z=M.copy(base);if not gone and (z.talents[v.key] or 0)>0 and M.rank(z,v,-1) then gone={v=v,z=z} end end)
assert(H.edit(gone.v,-1)==nil and H.road().extra==1)
for i=1,8 do S.Draw();settle() end
local gain=assert(R.trial(H.road()),"nothing for a point less")
local own=DeltaSimEngine.Run(M.build(gone.z,DeltaSimDB),4000,11).dps-alone
assert(math.abs(own-gain.delta)<=gain.margin+.004*alone,string.format("%s less: %.2f +- %.2f, and %.2f in fights of its own",gone.v.key,gain.delta,gain.margin,own))
S.Draw();local said={};for _,c in ipairs(S.layout()) do if c.text then said[#said+1]=tostring(c.text) end end;said=table.concat(said," / ")
assert(said:find(S.text("road.away"),1,true) and said:find(S.text("road.trial",S.facts.text(gain)),1,true),said)
out[#out+1]=string.format("%s less %+.1f (%+.1f)",gone.v.name,gain.delta,own)
H.choose(H.builds()[1]);assert(R.trial(H.road())==nil);H.choose(nil)
return n.." points to choose from, "..table.concat(out,", ")""")
    commands=display.checked_layout(vm,'points')
    if ui.FONTS:ui.draw(None,'points of '+name,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry=True)
    print('%s level %d, the next talent point: %s OK'%(name,level,told))

def drawn():
    """The open window shows these numbers by itself: nobody clicks, nobody moves the mouse. Not at each fight that is over: a drawing takes a frame, and
    a long work has a few of them each second."""
    vm=session('ROGUE',40,False)
    print(vm.execute("""
DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.navigate(1);for i=1,200 do advance() end
-- What stands on the screen is what the last drawing put there.
-- close: the drawings that come less than a quarter of a second after the one before.
local screen,times,close,last,draw={},0,0,-1e9,S.Draw
S.Draw=function(...) local now=debugprofilestop();if now-last<250 then close=close+1 end;last=now;draw(...);times=times+1;screen={};for _,c in ipairs(S.layout()) do if c.k=="label" then screen[c.text]=true end end end
B.set(true)
local function read() local row=S.tips.rows()[1];return row.worth and S.facts.cell(row.worth).text or nil end
mockDrain()
local text=assert(read(),"no number yet")
assert(screen[text],text.." is known and nobody drew it")
assert(B.turns>40 and close<20,close.." drawings of "..times.." follow another one at once, for "..B.turns.." turns of fights")
return "ROGUE level 40: "..text.." on the open window, in "..times.." drawings, "..close.." of them close to another, without a click OK" """))

def true(name,level,lang):
    """No page says that nothing is fought while a DPS of simulated fights stands below it (a player, 29 December 2026: the settings said so)."""
    vm=session(name,level,lang=lang)
    seen=vm.execute(r"""
local E,said,pages=S.essential,{},0
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
local false_={"sans combat simulé","ne simule pas","without a simulated","simulates no fight","[Rr]ien ne tourne","[Nn]othing runs","compare les statistiques de tes pièces","compares the stats of your items","compare les pièces par leurs statistiques","compares items by their stats"}
local function read(where)
 settle();S.Draw();assert(not S.lastDrawError,S.lastDrawError);pages=pages+1
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or "",c.tip or ""}) do
  said[text]=true
  if B.on() then for _,word in ipairs(false_) do assert(not tostring(text):find(word),where..": "..tostring(text)) end end
 end end
end
for _,page in ipairs({1,2,3,5}) do E.navigate(page);read("page "..page) end
for tab=1,6 do E.navigate(4);E.settings=tab;read("settings "..tab) end
E.settings=4;said={};read("pace");assert(said[S.text("set.count")] and not said[S.text("set.low")])
-- Switched off, the old sentence is true again. A class of several roles then compares without an engine, and has its own words.
B.set(false);said={};read("off");assert((said[S.text("set.low")]~=nil)==(S.engine~=nil) and not said[S.text("set.count")])
return pages""")
    print(lang+": "+name+" "+str(level)+": "+str(seen)+" pages, none denies its fights OK")

def card():
    """The card of a level tells the same numbers, once they are known: the point to place and the oil that opens. A talent whose use the
    fights leave out keeps its name alone."""
    for name,code,shown,silent in (('WARLOCK','2550031300020135',2,None),('ROGUE','-320033021201232105',0,'AdrenalineRush')):
        LEARNED[name][39]=code
        vm=session(name,39);LEARNED[name].pop(39)
        vm.globals().shown,vm.globals().silent=shown,silent
        print(vm.execute("""
free=1;C_ClassTalents={HasUnspentTalentPoints=function() return free>0,free,0 end}
for _,b in ipairs(S.companion.builds()) do if not S.roles.now or b.role==S.roles.now.key then S.companion.choose(b);break end end
S.frame:Hide();for i=1,200 do advance() end
mockLevel=40;mockEvent("PLAYER_LEVEL_UP",40);for i=1,4000 do advance() end
local out,n={},0
for _,line in ipairs(S.reminders.lines) do
 if line.kind=="talent" or line.kind=="coat" then out[#out+1]=line.title..": "..line.text end
 local told=line.text and line.text:match("≈ %+([%d,]+) DPS")
 if told then n=n+1;assert(told~="0,0",line.text) end
end
local first=S.companion.road().steps[1].talent.key
assert(n==shown,n.." numbers: "..table.concat(out," / "))
assert(silent==nil or first==silent,first)
return S.class.key.." level 40, on the card: "..table.concat(out," / ").." OK" """))

def learned():
    """A rank that the trainer still keeps is not played. A client that knows nothing of a technique is not believed."""
    for name,level,rank,before in (('PALADIN',40,20918,20915),('ROGUE',38,8621,1760),('WARRIOR',40,11565,11564),('MAGE',40,8408,8407),('HUNTER',40,13552,13551),
     ('PRIEST',40,8106,8105),('WARLOCK',40,7641,1106),('SHAMAN',40,10391,6041),('SHAMAN.enhancement',40,10412,8046),('DRUID',40,8950,8949),('DRUID.cat',40,5201,3029),('PRIEST.smite',40,6060,1004)):
        vm=session(name,level)
        print(vm.execute("""
local rank,older=%d,%d
local function dps(ask)
 C_SpellBook={IsSpellKnown=ask};S.version=S.version+1;S.read(true)
 local p=M.build(S.sheet,DeltaSimDB);assert(not p.error,p.error)
 return DeltaSimEngine.Run(p,1500,3).dps,p.unlearned or {}
end
local all=dps(function() return true end)
local less,missing=dps(function(id) return id~=rank end)
assert(missing[rank] and not missing[older] and less<all,less.." "..all)
local silent,none=dps(function() return false end)
assert(not next(none) and silent==all)
return string.format("%%s level %%d: %%.0f DPS, %%.0f without the last rank of one technique, and a client that knows none is not believed OK",B.who(),level,all,less)"""%(rank,before)))

def early():
    """The Legacy of an account gives the points of talents up to five levels early (Talented): one player in three. What a talent teaches is
    played as soon as it is taken, and the workshop counts the points that he really has."""
    for token,role,level,code,word in (('PALADIN','retribution',15,'--05203001','Seal of Command'),('WARRIOR','fury',35,'-050530035122100211','Bloodthirst'),
     ('WARRIOR','arms',35,'30303213132215101','Mortal Strike'),('MAGE','arcane',25,'230005203100311','Arcane Wrath'),
     ('SHAMAN','enhancement',20,'-055030110001','Stormstrike'),('PRIEST','smite',25,'525035000000001','Penance')):
        vm=advice.session(token,role,level,'Alliance','',talents=code);vm.globals().word=word
        vm.execute(LUA,name='tests/beta.py');vm.execute('B.set(true);assert(B.on());settle()')
        print(vm.execute('''
local points=M.points(S.live.talents)
assert(points==level-4 and not S.live.unreadable,points)
local p=M.build(S.sheet,DeltaSimDB);assert(not p.error,p.error)
local z=DeltaSimEngine.Run(p,600,3)
assert(z.abilities[word] and z.abilities[word].dps>0,word)
local road=S.companion.road();assert(not road or road.spent==points,road and road.spent)
return string.format("%s level %d with %d points of talents: %s does %.0f of %.0f DPS OK",S.class.key,level,points,word,z.abilities[word].dps,z.dps)'''))

def real():
    """A real fight beside the estimate of the same fight: the same creature, the same length, the pieces that he wore."""
    vm=session('PALADIN',38)
    print(vm.execute('''
UnitExists=function() return true end;UnitIsPlayer=function() return false end;UnitCanAttack=function() return true end
UnitLevel=function(who) return who=="target" and 40 or 38 end
local foe,met=B.foe();assert(met and foe.level==40 and foe.armor==DeltaSimGrowth.creature(40) and foe.front)
local b=L.baseline();b.name,b.warnings=nil,nil
S.state.reviews={{at=1,dps=100,total=1800,duration=18,label="Ogre",casts={},swings={},spells={[0]=1800},source="1/18/1800",snapshot={sheet=b,target=foe}}}
S.review.choose(1);S.review.compare();settle();pcall(mockDrain,60000)
local r=S.state.reviews[1]
assert(r.model and r.model>0 and not S.review.error,S.review.error)
local p=M.build(b,{duration=18,durationVariation=0,target=foe,rates=DeltaSimDB.rates})
local same=DeltaSimEngine.Run(p,DeltaSimDB.iterations,S.seed)
assert(same.dps==r.model,same.dps.." "..r.model)
return string.format("A real fight of 18 s against a level 40 creature: 100 DPS counted, %.0f estimated, the engine alone says the same OK",r.model)'''))

def screens(name,lang):
    """Its pages, off then on, in both languages: every text in its box, none over another, no sentence without its end."""
    import display,ui
    level=38 if name=='PALADIN' else 30
    vm=session(name,level,False,lang=lang);ui.bind(vm)
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    seen=[]
    def look(what):
        commands=display.checked_layout(vm,what);seen.append(what)
        if ui.FONTS:ui.draw(None,what,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry=True)
        return [c.text for c in commands if c.k=='label']
    # The window as a player has it: open, with the search of the goals that starts by itself.
    vm.execute('DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end;assert(S.frame:IsShown());E=S.essential;function turn(page) E.navigate(page);S.Draw();pcall(mockDrain,20000) end')
    for page in (1,3,4):vm.execute('turn(%d)'%page);look('off, page %d'%page)
    vm.execute('B.set(true);assert(B.on());settle()')
    for page in (1,3,4):vm.execute('turn(%d)'%page);look('on, page %d'%page)
    # What to look for first, when the bags hold nothing: its DPS stands before its statistics, too close to call or not.
    vm.execute('turn(1);for i=1,20 do if S.goals.ready then break end;pcall(mockDrain,20000) end;assert(S.goals.ready);S.Draw()')
    advised=vm.execute('local a=S.essentialModel().advice;return a and a.verdict.view.cells[1].text')
    assert advised is None or advised.startswith('≈') and advised in look('advice'),advised
    # One real fight, short then long: a minute of fights places him among the real players of his role, when they are enough.
    for seconds in (20,90):
        vm.execute("""
local b=L.baseline();b.name,b.warnings=nil,nil
S.state.reviews={{at=1,dps=50,total=1000,duration=%d,label="Ogre",casts={},swings={},spells={[0]=1000},source="1/%d/1000",snapshot={sheet=b,target=(B.foe())}}}
E.navigate(3);E.face("real");S.review.choose(1);S.review.compare();settle();pcall(mockDrain,60000)
local r=S.state.reviews[1];assert(r.model and not S.review.error,S.review.error);r.dps=.7*r.model;S.Draw()"""%(seconds,seconds));look('%d s'%seconds)
    print("%s level %d, %s: %d pages, every text whole and in its box%s OK"%(name,level,lang,len(seen),'' if ui.FONTS else ' (without the fonts: only the clicks)'))

def firm():
    """What a Paladin of level 42 saw in the game: a weapon that a guess carries is told so and is never the first advice; a piece that its
    statistics make better never shows a loss of DPS as its reason; the first line after the DPS is what weighs the most beside it."""
    # One point more than his level gives: the heritage of his account.
    vm=advice.session('PALADIN','retribution',42,'Alliance','1=274959,2=281321,3=4705,15=281305,5=273035,9=6040,10=8139,6=273023,7=7455,8=273042,11=1156,12=273806,13=273298,14=280766,16=13042',talents='50320015202111--05032001')
    vm.execute(LUA,name='tests/beta.py');vm.execute('B.set(true);assert(B.on());settle()')
    print(vm.execute('''
DeltaSimDB.goalsAuto=true;local E,G=S.essential,S.goals
local function tell(id) lines(id);settle();local item=L.parse("item:"..id);return V.of(item,L.plan(item)).rows[1] end
-- Ravager stops the blows of who wields it, and nobody played that: counted, and said. Pendulum of Doom is played.
local r=tell(7717);assert(B.guessed(7717)>0 and r.told==S.text("effect.guessed",S.facts.number(S.facts.effect(7717))),r.told)
r=tell(9425);assert(B.guessed(9425)==0 and r.told==S.text("effect.played",S.facts.number(S.facts.effect(9425))),r.told)
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end;settle()
-- The lists come first from the statistics, then once more when the fights have measured each of them.
local function played() for _,slot in ipairs(M.slots) do for _,one in ipairs(G.list(slot)) do if one.value.facts and not one.value.facts.list.fights then return false end end end return G.ready end
local function places() for i=1,40 do S.Draw();pcall(mockDrain,4000);mockTime=mockTime+1;if played() then break end end;assert(played(),"pieces without their DPS");S.Draw() end
E.navigate(1);places()
local weak=assert(G.weakest());assert(B.guessed(weak.row.item.id)==0 and weak.row.values[weak.slot].facts.direction=="gain",weak.row.item.info.name)
local slots,against=0,0
for _,slot in ipairs(M.slots) do if S.live.gear[slot] then
 E.pickSlot(slot);S.Draw()
 if slot==1 then places() end
 local c=S.essentialModel().chart
 local sure=false
 for _,o in ipairs(c.options) do if o.verdict and not o.later and not o.luck and o.verdict.direction=="gain" and B.guessed(o.item.id)==0 and not o.verdict.swap then sure=true end end
 local pick=c.selected
 if sure and pick and not pick.own then assert(pick.verdict.direction=="gain" and B.guessed(pick.item.id)==0,slot.." "..pick.item.info.name) end
 for _,o in ipairs(c.options) do local v=o.verdict
  local fights=v and v.facts and v.facts.fights
  -- One that moves no DPS is told by what it does move.
  if fights and math.abs(fights.delta)>=.05 then
   local cells=v.view.cells
   assert(cells[1].text==S.facts.cell(fights).text,o.item.info.name)
   slots=slots+1
   if v.direction=="gain" and fights.delta<0 then
    against=against+1
    local lead=S.verdict.lead(v);assert(lead~=fights and lead.delta>0,o.item.info.name.." is better for a loss")
   end
   -- Nor is it better for a number that its margin takes back, where something else weighs more.
   if v.direction and v.direction~="equal" and math.abs(fights.delta)<=fights.margin then
    local lead=S.verdict.lead(v);assert(lead==fights or V.shade(v)=="same" and lead.delta*(v.direction=="gain" and 1 or -1)>0,o.item.info.name.." is told by a guess")
   end
  end
 end
end end
assert(slots>20,slots.." pieces")
-- The boots of a player, 29 December 2026: three points of Strength pay for half a point of critical strikes, and the armor of plate decides.
r=tell(275003);local fights=r.facts.fights
assert(r.direction=="gain" and math.abs(fights.delta)<=fights.margin and V.lead(r).key=="armorValue" and V.shade(r)=="same",tostring(V.lead(r).key))
local item=L.parse("item:275003")
for _,deep in ipairs({"stats",true}) do assert(table.concat(V.lines(item,V.of(item,L.plan(item)),deep),"\\n"):lower():find(S.text("tip.even",S.facts.within(fights)):lower(),1,true),"what the fights say of them") end
return string.format("What carries an answer: a guess is told and never advised first, %d pieces with their DPS and then their reason, %d better in spite of it OK",slots,against)'''))

def company():
    """Who fights beside him is followed as his equipment is: the demon of a Warlock, the beast of a Hunter. One that is away stays the last
    one known, and a beast chosen on the sheet stays there."""
    vm=session('WARLOCK',30)
    print(vm.execute('''
local who
local player=UnitGUID
function UnitGUID(unit) if unit=="pet" then return who and "Pet-0-1-1-1-"..who.."-0000000001" or nil end return player(unit) end
local function fights() local p=M.build(S.sheet,DeltaSimDB);assert(not p.error,p.error);return DeltaSimEngine.Run(p,600,3) end
local first=fights();assert(first.abilities.Firebolt and not first.abilities["Lash of Pain"],"an Imp when he has none")
who=1863;mockEvent("UNIT_PET","player")
local hers=fights();assert(hers.abilities["Lash of Pain"] and not hers.abilities.Firebolt and hers.dps~=first.dps)
-- On a mount it goes away and comes back: nothing is read again for that, and a new reading meanwhile keeps it.
local version=S.version
who=nil;mockEvent("UNIT_PET","player");who=1863;mockEvent("UNIT_PET","player");mockEvent("UNIT_PET","party1");assert(S.version==version)
who=nil;S.read();assert(fights().dps==hers.dps)
-- Called during a fight, it is read when the fight ends.
mockCombat=true;who=416;mockEvent("UNIT_PET","player");mockCombat=nil;assert(fights().dps==hers.dps)
mockEvent("PLAYER_REGEN_ENABLED");assert(fights().dps==first.dps)
return string.format("WARLOCK level %d: %.0f DPS with an Imp, %.0f with a Succubus; away, late or in a fight OK",level,first.dps,hers.dps)'''))
    vm=session('HUNTER',40)
    print(vm.execute('''
local family
local number
function UnitCreatureFamily(unit) if unit=="pet" and family then return family,number end end
local function pet(name,id) family,number=name,id;mockEvent("UNIT_PET","player");return S.sheet.options.pet end
local before=S.sheet.options.pet
local one,two=before=="Boar" and "Bear" or "Boar",before=="Cat" and "Wolf" or "Cat"
assert(pet(nil)==before and pet(one)==one and pet(nil)==one and pet(two)==two)
S.sheet.options.pet="Raptor";S.changed();assert(pet(one)=="Raptor","he chose it")
S.sheet.options.pet=one;S.changed();assert(pet(two)==two,"he is back to the one that he leads")
S.read(true);assert(S.sheet.options.pet==two and S.sheet.beast==nil)
-- The number of a family is the same in every language; its name, here in German and with small words, is only for want of it.
assert(pet("Raubvogel",26)=="BirdOfPrey" and pet("Wildschwein",5)=="Boar" and pet("Crocolisk",6)=="Crocilisk" and pet("Bird of Prey")=="BirdOfPrey" and pet("Félin",2)=="Cat")
assert(pet("Teufelsjäger",15)=="Cat" and pet("Félin",2)=="Cat","a family that he cannot lead changes nothing")
return "HUNTER: the beast at his side, until he chooses another one OK"'''))

def waiting(name,level,late,idle):
    """A better rank waits at his trainer: the strongest one alone, with what the fights of his level say of it, and not a word when the client says
    nothing, when he knows no rank of it, once he refused it, or a moment after he learned it."""
    vm=session(name,level);vm.globals().late,vm.globals().idle=vm.table_from(late),vm.table_from(idle)
    print(vm.execute(r"""
local gone={}
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return "Technique "..id end;C_Spell.GetSpellSubtext=function(id) return "Rang de "..id end
local function client(ask) C_SpellBook={IsSpellKnown=ask};S.version=S.version+1;S.read(true) end
local function told() for i=1,4 do S.tips.rows();settle() end;local out={};for _,e in ipairs(S.tips.rows()) do if e.key:find("^tip/rank") then out[#out+1]=e end end;return out end
client(function() return true end);assert(#told()==0,"he knows everything")
client(function() return false end);assert(#told()==0,"a client that says no to everything says nothing")
client(function(id) if not gone[id] then return true end end);for _,id in ipairs(late) do gone[id]=true end;assert(#told()==0,"no answer is no refusal")
client(function(id) return not gone[id] end)
local rows=told();assert(#rows==1,#rows.." ranks told: a list is read by nobody")
local e=rows[1];assert(e.key=="tip/rank/own" and e.name=="Technique "..late[1].." (Rang de "..late[1]..")" and e.caption==S.text("rank.own") and e.quiet,e.name)
assert(e.worth.delta>e.worth.margin and e.worth.delta>=S.tips.least)
-- The number is that of the fights, with this rank and without it.
local base=L.baseline();local z=M.copy(base);e.put(z)
local gain=DeltaSimEngine.Run(M.build(z,DeltaSimDB),4000,11).dps-DeltaSimEngine.Run(M.build(base,DeltaSimDB),4000,11).dps
assert(math.abs(gain-e.worth.delta)<=e.worth.margin,gain.." and "..e.worth.delta)
for _,one in ipairs(B.waiting()) do local y=M.copy(base);y.taught=one.ids;local r=B.tell(base,y,16,"rank/"..one.id);assert(not r or r.delta<=e.worth.delta,one.id.." brings more") end
-- One that changes nothing in his fights is not worth the walk.
gone={};for _,id in ipairs(idle) do gone[id]=true end;client(C_SpellBook.IsSpellKnown);assert(#idle==0 or #B.waiting()>0 and #told()==0,"a useless rank")
gone={};for _,id in ipairs(late) do gone[id]=true end;client(C_SpellBook.IsSpellKnown);assert(#told()==1)
-- On the screen, in both languages, then the refusal of the player: this rank is never named again.
DeltaSimDB.goalsAuto=true;if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
S.essential.advise("tip/rank/own");S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local v=S.essentialModel();assert(v.selected.key=="tip/rank/own" and v.action.label==S.text("coat.hush") and v.selected.note==S.text("rank.ownWhy"))
-- The card of a level that names it on the screen says it first.
local R=S.reminders;local was,named=R.active,S.companion.told
R.active,S.companion.told=true,{[late[1]]=true};for _,q in ipairs(S.tips.rows()) do assert(q.name~=e.name,"said twice") end;R.active,S.companion.told=was,named
-- Learned at last: the client says so, and the estimate follows without another click.
local before=B.total();gone[late[1]]=nil;mockEvent("LEARNED_SPELL_IN_SKILL_LINE",late[1],1,false);for i=1,3 do settle();S.tips.rows() end
local after=told();assert(not after[1] or after[1].name~=e.name,"still told")
B.total();settle();assert(B.total()>before,B.total().." after "..before)
gone[late[1]]=true;mockEvent("SPELLS_CHANGED");assert(told()[1].name==e.name);told()[1].go();S.Draw()
after=told();assert(not after[1] or after[1].name~=e.name,"refused and told again");assert(S.state.refused["rank/"..late[1]])
return string.format("%s level %d: a rank that waits brings %+.1f DPS (%+.1f), told alone, until he learns it or refuses it OK",S.class.key,S.live.level,e.worth.delta,gain)"""))

def beast():
    """The same for the pet of a Hunter: the rank that its own level opens, of a skill that it knows, and what the client proves of the way to learn it."""
    vm=session('HUNTER',40)
    print(vm.execute(r"""
Enum=Enum or {};Enum.SpellBookSpellBank={Player=0,Pet=1}
local R=DeltaSimHunterRanks.pet
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return "Technique "..id end;C_Spell.GetSpellSubtext=function(id) return "Rang de "..id end
local family,lvl,knows,points="Bear",40,{},{0,0}
UnitCreatureFamily=function(unit) if unit=="pet" then return family end end
local there=UnitExists;UnitExists=function(unit) if unit=="pet" then return family~=nil end return there(unit) end
local level=UnitLevel;UnitLevel=function(unit) if unit=="pet" then return lvl end return level(unit) end
C_PetInfo={GetPetTrainingPoints=function() return points[1],points[2] end}
C_SpellBook={IsSpellKnown=function(id,bank) if bank==1 then return family~=nil and knows[id]==true end return true end}
local function told() S.version=S.version+1;S.read(true);for i=1,4 do S.tips.rows();settle() end;local out={};for _,e in ipairs(S.tips.rows()) do if e.key:find("^tip/rank") then out[#out+1]=e end end;return out end
local function learn(word,upto) for j,row in ipairs(R[word]) do knows[row[1]]=j<=upto or nil end end
assert(S.live.beast=="Bear" or not told()[1],"a pet that says nothing")
learn("Claw",2);learn("Bite",6);learn("Swipe",3)
local rows=told();assert(S.live.beast=="Bear" and #rows==1 and rows[1].key=="tip/rank/pet",#rows)
local e=rows[1];assert(e.name=="Technique "..R.Claw[6][1].." (Rang de "..R.Claw[6][1]..")" and e.caption==S.text("rank.pet") and e.note:find("Technique 5149",1,true),e.name)
assert(e.worth.delta>4 and e.worth.delta>e.worth.margin,e.worth.delta)
local whole=e.worth.delta
-- Its level is its own: at 30 it can learn the fourth rank, no more.
lvl=30;rows=told();assert(rows[1].name=="Technique "..R.Claw[4][1].." (Rang de "..R.Claw[4][1]..")" and rows[1].worth.delta<whole,rows[1].name);lvl=40
-- A skill of another family is no advice, and one of which it knows no rank is a choice.
learn("Swipe",0);learn("LavaBreath",1);rows=told();assert(#rows==1 and rows[1].name==e.name)
-- Not one of its points is left: it learns nothing today.
points={120,120};assert(#told()==0);points={120,90};assert(#told()==1);points={0,0}
-- While it is away, the estimate keeps what it lacked. Another one that knows everything lacks nothing.
local function dps() return DeltaSimEngine.Run(M.build(S.sheet,DeltaSimDB),1200,3).dps end
local with=dps();family=nil;S.version=S.version+1;S.read();assert(dps()==with,dps().." and "..with.." "..S.sheet.options.pet)
family="Bear";for _,list in pairs(R) do for _,row in ipairs(list) do knows[row[1]]=true end end;assert(#told()==0 and dps()>with)
-- The client says ten times that a book changed, and a pet that comes back has an empty one for a moment: one look, a second later, and never
-- under a simulation that he waits for.
local later,n,changed,full={},0,S.changed,knows
C_Timer={After=function(_,fn) later[#later+1]=fn end};S.changed=function(...) n=n+1;return changed(...) end
local function look() local list=later;later={};for _,fn in ipairs(list) do fn() end end
knows={};for _=1,10 do mockEvent("SPELLS_CHANGED") end;knows=full;assert(#later==1);look();assert(n==0 and #later==0,"an empty book for a moment")
knows={};for id in pairs(full) do knows[id]=true end;for j=3,#R.Claw do knows[R.Claw[j][1]]=nil end
S.busy=true;mockEvent("SPELLS_CHANGED");look();assert(n==0 and #later==1,"under a simulation");S.busy=nil;look();assert(n==1 and #later==0,n)
S.changed,C_Timer,knows=changed,nil,full
return string.format("HUNTER level 40: the Claw of his bear waits for four ranks, %+.1f DPS; its own level, its own points, its own family OK",whole)"""))

def hunter():
    """What a Hunter does alone, what he carries for his bow, what his pet has learned, which weapons count: each goes from the client to
    his fights, and from his own fights to their estimate."""
    vm=session('HUNTER',40)
    print(vm.execute('''
local D,R=S.class.combat,DeltaSimHunterRanks
local function now() S.version=S.version+1;S.read(true);local p=M.build(S.sheet,DeltaSimDB);assert(not p.error,p.error);return p end
local function dps(p) return DeltaSimEngine.Run(p,1200,3).dps end
-- His habits: the first half of the fight for his mana, neither Wing Clip nor Sniper Shot, and Growl for his pet.
local p=now()
for _,key in ipairs({"spares","noClip","noSniper","growl"}) do assert(p.options[key]==true,key) end
assert(p.target.front and p.options.cooldowns==nil and p.options.pet~="PetNone")
-- His bags: arrows of 3.5 and no quiver, then a quiver of 13 %, then a client that says nothing.
local ammo,bags,class=nil,{},{[4496]=1,[8217]=11}
local worn=GetInventoryItemID
function GetInventoryItemID(unit,slot) if slot==0 then return ammo elseif slot>30 then return bags[slot-30] end return worn(unit,slot) end
C_Item=C_Item or {};local instant=C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant=function(id) if class[id] then return id,"","","",1,class[id],0 end if instant then return instant(id) end end
local quiver=0
for id,percent in pairs(R.quiver) do if percent==13 then bags[2],class[id]=id,11;quiver=percent;break end end
assert(quiver==13)
C_Container={ContainerIDToInventoryID=function(bag) return 30+bag end}
ammo=2515;p=now();local good=dps(p);local a,q=D.supplies(p);assert(a==3.5 and q==13,a.." "..q)
bags={4496};p=now();local bare=dps(p);a,q=D.supplies(p);assert(a==3.5 and q==0,a.." "..q)
bags,ammo={},nil;C_Container=nil;p=now();a,q=D.supplies(p);assert(p.shots.ammo==nil and p.shots.quiver==nil and a==13 and q==13,a.." "..q)
assert(bare<.97*good,bare.." "..good)
-- What his pet knows is asked of its own book. One that knows no skill of its class is not believed.
Enum=Enum or {};Enum.SpellBookSpellBank={Player=0,Pet=1}
local behind={}
for _,rows in pairs(R.pet) do for j,row in ipairs(rows) do if rows[j+1] and rows[j+1][2]>S.live.level or not rows[j+1] and row[2]<=S.live.level then behind[row[1]]=true end end end
local whole=dps(now())
C_SpellBook={IsSpellKnown=function(id,bank) if bank==1 then return not behind[id] end return true end}
p=now();local young=dps(p)
local missing=0;for id in pairs(p.unlearned) do assert(behind[id],id);missing=missing+1 end
assert(missing>=5 and young<whole,missing.." "..young.." "..whole)
local there=UnitExists;UnitExists=function(unit) return unit=="pet" or there(unit) end
C_SpellBook={IsSpellKnown=function(id,bank) return bank~=1 end};p=now()
assert(next(p.unlearned)==nil and dps(p)==whole,"a pet that knows nothing is a client that says nothing")
C_SpellBook=nil
-- Who shoots fights with his bow alone: another blade is a handful of statistics. Who strikes, with everything he holds.
assert(table.concat(D.arms(p),",")=="bow")
p.options.style="sv_melee";assert(table.concat(D.arms(p),",")=="mh,oh,bow")
-- In a fight of his own he does what he did there: no Arcane Shot, a Wing Clip every four seconds, a pet that nobody asked to growl.
local mine=M.build(S.sheet,DeltaSimDB)
mine.duration=30
B.played(mine,{[13551]=2,[14267]=8,[20901]=3},1,{[16830]=9})
local o=mine.options
assert(o.noArcane and not o.noClip and not o.noAimed and not o.noSting and o.noMulti and o.noSniper and o.noTrap and o.noVolley and not o.growl and not o.cooldowns)
-- Few spells for the time: he stopped halfway. Three times as many: he never stopped.
assert(o.spares);B.played(mine,{[13551]=6,[14284]=12},1,{[2649]=6});assert(not o.spares and o.growl and not o.noArcane and o.noClip and o.noAimed)
-- His hawks and his Arcane Shots wait for each other: who casts the second alone plays without the first, who casts neither could have either.
local function hawks() local r=DeltaSimEngine.Run(mine,100,3);return (r.abilities["Summon Hawk"] or {dps=0}).dps end
assert(mine.talents.summonHawk and o.noHawk and hawks()==0)
B.played(mine,{[13551]=6,[14284]=6,[1293525]=6},1,{});assert(not o.noHawk and not o.noArcane and hawks()>0)
B.played(mine,{[13551]=6},1,{});assert(not o.noHawk and o.noArcane and hawks()>0)
return string.format("HUNTER level 40: %.0f DPS with what his bags say, %.0f without a quiver, %.0f when his pet is a rank behind (%.0f when it is not); his habits and his own fights OK",good,bare,young,whole)'''))

# A talent tree that the player fills and empties in front of his trainer, as the client gives it: the active set, its nodes, the free points.
TREE=r'''
now=9;function UnitLevel() return now end
free,active,silent,sets=0,501,false,{[501]={},[502]={}}
C_ClassTalents={GetActiveConfigID=function() return active end,HasUnspentTalentPoints=function() if silent then return end return free>0,free,0 end}
nodes,byNode={},{}
for j,t in ipairs(DeltaSimData.talentTrees) do for i,v in ipairs(t.talents) do nodes[#nodes+1]=j*100+i;byNode[j*100+i]=v end end
C_Traits={GetConfigInfo=function(id) return {treeIDs={900}} end,GetTreeNodes=function() return nodes end,
 GetNodeInfo=function(id,n) local r=sets[id][n] or 0;return {activeRank=r,ranksPurchased=r,activeEntry={entryID=n}} end,
 GetEntryInfo=function(_,e) return {definitionID=byNode[e].def} end,GetDefinitionInfo=function() return {} end}
C_SpecializationInfo=nil;GetTalentInfo=function() end
function fill(tree,n) local own={};for i,v in ipairs(DeltaSimData.talentTrees[tree].talents) do local r=math.min(v.max,n);if r>0 then own[tree*100+i]=r;n=n-r end end;sets[active]=own end
function told(...) for _,e in ipairs({...}) do mockEvent(e,e=="PLAYER_LEVEL_UP" and now or active) end;settle() end
function same(what)
 local read,sheet=DeltaSimCharacter.TalentString(S.live.talents),DeltaSimCharacter.TalentString(S.sheet.talents)
 assert(read==sheet,what..": he has "..read..", the page counts "..sheet);return M.points(S.sheet.talents)
end
'''
def tree(name):
    """Talents placed, taken back, placed elsewhere, in one specialization then in another: the page always counts those of the player.
    A tree without a point is a tree like another, below level 60: neither a stand-in build of 51 points, nor « pick your talents »."""
    which={'PALADIN':3,'ROGUE':1,'WARRIOR':2,'MAGE':3,'HUNTER':1,'PRIEST':3,'WARLOCK':1,'SHAMAN':1,'SHAMAN.enhancement':2,'DRUID':1,'DRUID.cat':2,'PRIEST.smite':1}[name]
    vm=advice.session(name.split('.')[0],ROLE[name],9,'Alliance')
    vm.execute(LUA,name='tests/beta.py');vm.execute(TREE)
    g=vm.globals();g.mine,g.name=which,name
    print(vm.execute('''
local other=mine%3+1
DeltaSimDB.beta=nil -- as he installs it: the estimate is there without asking
local function start() S.state.role,S.state.road=nil,nil end
local function dps() assert(not S.profile().error,S.profile().error);return assert(B.total(),"no DPS") end
-- Level 10: the level is there, its point is not placed. Then it is. A Druid is a cat from level 20 only.
now=name=="DRUID.cat" and 20 or 10;free=now-9;told("PLAYER_LEVEL_UP","PLAYER_TALENT_UPDATE")
assert(S.live.bare and not S.live.fallback and not S.live.unreadable and not S.sheet.needsTalents and same("no point placed")==0)
assert(next(S.companion.learned())==nil)
for _,said in ipairs(S.live.warnings) do assert(said~=S.text("warn.talents") and not said:find(S.text("warn.model",""):sub(1,12),1,true),said) end
if wantRole then S.state.role=wantRole;S.read();settle() end
local before=dps()
fill(mine,1);free=now-10;told("TRAIT_CONFIG_UPDATED");assert(same("its first point")==1 and not S.live.bare)
local after=dps();assert(math.abs(after/before-1)<.12,name..": "..before.." without a point, "..after.." with one")
-- Level 40: 31 points, all taken back, then placed in another tree, said by one event.
start();now=40;fill(mine,31);S.read(true);settle();assert(same("31 points")==31)
sets[501]={};free=31;told("TRAIT_CONFIG_UPDATED","PLAYER_TALENT_UPDATE");assert(same("all taken back")==0 and not S.sheet.needsTalents)
fill(other,31);free=0;told("TRAIT_CONFIG_UPDATED");assert(same("placed again")==31)
-- The same with a client that never says how many points are free: the page keeps the last ones, then follows.
silent=true;sets[501]={};told("TRAIT_CONFIG_UPDATED","PLAYER_TALENT_UPDATE");S.read();S.read();settle();assert(M.points(S.sheet.talents)==31)
fill(mine,31);told("PLAYER_TALENT_UPDATE");assert(same("placed again, without a count")==31);silent=false
-- A second specialization, still empty, then filled; back to the first, and again. Only the event of the client that says so is heard.
active=502;free=31;told("ACTIVE_COMBAT_CONFIG_CHANGED");assert(same("a new specialization")==0)
fill(other,31);free=0;told("TRAIT_CONFIG_UPDATED");local second=DeltaSimCharacter.TalentString(S.sheet.talents);same("the second one")
active=501;told("ACTIVE_TALENT_GROUP_CHANGED");same("the first one");assert(DeltaSimCharacter.TalentString(S.sheet.talents)~=second)
active=502;told("ACTIVE_COMBAT_CONFIG_CHANGED");same("the second one again");assert(DeltaSimCharacter.TalentString(S.sheet.talents)==second)
-- The three trees of the account are asked for by nobody while the client says which set is played.
C_Traits.GetConfigIDByTreeID=function() error("the trees of the account") end;C_Traits.GetConfigIDBySystemID=C_Traits.GetConfigIDByTreeID
sets[502]={};free=31;told("TRAIT_CONFIG_UPDATED");assert(same("emptied")==0);fill(other,31);free=0;told("TRAIT_CONFIG_UPDATED");same("filled again")
-- An old name for the active set: the one of the active group.
C_ClassTalents.GetActiveConfigID=nil;C_SpecializationInfo={GetActiveSpecGroup=function() return 2 end,GetCombatConfigIDForSpecGroup=function(group) return ({501,502})[group] end}
S.read(true);assert(DeltaSimCharacter.TalentString(S.live.talents)==second)
-- Talents that he tries on the page are his: another reading does not take them away.
local tried=M.copy(S.sheet.talents);tried[next(tried)]=nil;S.sheet.talents=tried;S.changed();S.read()
assert(DeltaSimCharacter.TalentString(S.sheet.talents)==DeltaSimCharacter.TalentString(tried))
S.read(true);same("back to my character")
return string.format("%s: %.1f DPS without a point, %.1f with one; talents taken back, placed elsewhere, second specialization OK",name,before,after)'''))

def pole():
    """A fishing pole takes both hands, and the catalog does not know it: no shield and no second blade is « better than an empty slot »."""
    vm=session('WARRIOR',24,worn='16=1484,5=2041')
    print(vm.execute('''
C_Item=C_Item or {};local real=C_Item.GetItemInfoInstant or GetItemInfoInstant
C_Item.GetItemInfoInstant=function(id) if id==6256 then return id,"","","INVTYPE_2HWEAPON",1,2,20 elseif real then return real(id) end end
local T=S.text("error.twoHands")
assert(not db.items[6256] and lines(5443,true):find(T,1,true),"the shield beside a staff")
local function wear(id) worn39[16]=id;mockBags[0]={mockItem(5443)};told=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",16,false);mockEvent("BAG_UPDATE_DELAYED");settle();S.loot.scanBags(true);settle() end
wear(6256);assert(S.live.fishing and S.live.gear[16]==1484 and lines(5443,true):find(T,1,true),lines(5443,true))
S.state.hands=nil;wear(6256);assert(S.live.fishing and S.live.gear[16]==6256 and lines(5443,true):find(T,1,true),"no weapon known: "..lines(5443,true))
assert(S.bags.face(S.loot.bags[1])~="up","no arrow on the shield")
local ok,why=M.canEquip({[16]=6256},17,5443);assert(not ok and why==T)
-- A weapon that the catalog ignores and that takes one hand, or a client that does not answer: the hand is free.
C_Item.GetItemInfoInstant=function(id) if id==6256 then return id,"","","INVTYPE_WEAPON",1,2,7 end end
assert(M.canEquip({[16]=6256},17,5443));C_Item.GetItemInfoInstant=function() error("refused") end;assert(M.canEquip({[16]=6256},17,5443))
return "WARRIOR: a shield beside a fishing pole is refused like beside a staff OK"'''))

def kept(name):
    """A sheet of a version before the fights of its class, below level 60: read again, it says what a new character says. The blessings
    of a raid that 0.29 to 0.38.1 put on it leave, once; those that the player asks for stay."""
    vm=session(name,38 if name=='PALADIN' else 30)
    print(vm.execute('''
local function count(t) local n=0;for _ in pairs(t or {}) do n=n+1 end;return n end
local function total() local p=M.build(S.sheet,DeltaSimDB);assert(not p.error,p.error);return DeltaSimEngine.Run(p,400,3).dps end
local z,fresh=S.sheet,total();local buffs=count(z.buffs)
-- From before: no version at all, statistics only.
z.dpsVersion=nil;S.read();assert(S.sheet==z and z.dpsVersion==2 and count(z.buffs)==buffs and total()==fresh,total().." for "..fresh)
-- Then through one of the versions that prepared a raid.
M.raidMode(z,true);z.autoRaid=true;z.consumes,z.stones,z.dpsVersion={},{},1;S.changed();local raised=total();assert(raised~=fresh and count(z.buffs)>buffs,raised.." for "..fresh)
S.read();assert(count(z.buffs)==buffs and not z.autoRaid and total()==fresh,total().." for "..fresh)
-- The raid that he asks for himself, on the page of his preparation.
M.prepareRaid(z,true,S.state);S.changed();S.read();assert(z.autoRaid and count(z.buffs)>buffs and count(z.consumes)>0)
return string.format("%s: %.1f DPS from an old sheet as from a new one, %.1f with the raid that was put on it OK",B.who(),fresh,raised)'''))

def rare(name,level):
    """A power that comes back in two minutes or more is not played below level 60, by any engine, and the tooltip says so. A Paladin had a
    helm at +23 DPS for a ball of fire thrown every five minutes."""
    vm=session(name,level)
    print(vm.eval('''(function()
local list,n={},0
for id,i in pairs(DeltaSimCatalog.items) do if B.rare(id) and (DeltaSimLevels[id] or 99)<=60 then for _,slot in ipairs(M.slots) do if M.fits(i,slot) then list[#list+1]={id=id,slot=slot};break end end end end
table.sort(list,function(a,b) return a.id<b.id end)
local function dps(one)
 local b=S.loot.baseline();b.gear[one.slot],b.ench[one.slot],b.suffix[one.slot]=one.id,nil,nil
 local p=M.build(b,DeltaSimDB);if p.error then return end
 return string.format("%%.10g",DeltaSimEngine.Run(p,20,7).dps)
end
for _,one in ipairs(list) do
 local with=dps(one)
 local effect,uses=DeltaSimItems.items[one.id],DeltaSimCasters and DeltaSimCasters.uses or {}
 local a,b=effect and effect.onUse,uses[one.id]
 if effect then effect.onUse=nil end;uses[one.id]=nil
 local without=dps(one)
 if effect then effect.onUse=a end;uses[one.id]=b
 assert(with==without,one.id.." "..tostring(with).." "..tostring(without));if with then n=n+1 end
end
assert(n>=8,n)
return S.class.key.." "..tostring(S.roles.now and S.roles.now.key or "").." %d: "..n.." pieces with a power of two minutes or more, none of them played OK"
end)()'''%level))

def spread(name,level,beta):
    """The list of a hand is read a few milliseconds for each image, and says in the end what one single reading says."""
    def play(slow):
        vm=session(name,level,beta);vm.globals().slow=slow
        return vm.execute(r"""
local S=DeltaSim
local R,E=S.workshop.rooms.pieces,S.essential
-- One millisecond for each piece read: the slices are then the same on every machine.
local time,read=0,S.facts.row
debugprofilestop=function() return time end
S.facts.row=function(...) if slow then time=time+1 end;return read(...) end
local function images() local n,most=0,0;while R.reading do local was=time;advance();n=n+1;most=math.max(most,time-was);assert(n<2000 and not S.lastDrawError,S.lastDrawError) end;return n,most end
local out={}
-- With the fights of his level, a weapon in sight plays its own once it is drawn twice, and a new outfit has its total a moment later: only
-- the first list of armour is compared then, and what is in sight.
local function told()
 for _,r in ipairs(R.rows) do assert(r.change,"a piece was not read") end
 if B.on() then if out[1] then return end;settle();S.Draw();S.Draw() end
 for j=1,math.min(B.on() and 10 or 40,#R.shown) do local r=R.shown[j];out[#out+1]=table.concat({r.key,tostring(r.rank),string.format("%.4f",r.order),tostring(r.change and r.change.direction),tostring(r.change and r.change.list and r.change.list.fights and r.change.list.fights.delta)}," ") end
end
for _,slot in ipairs(B.on() and {5} or {16,5}) do
 E.lab("pieces",slot);S.Draw()
 local first=0;for _,r in ipairs(R.rows) do if r.change then first=first+1 end end
 -- Every line is there from the first image, the highest pieces with their numbers.
 assert(#R.shown>=#R.rows-1)
 if slow then
  assert(R.reading and first<#R.rows/2 and R.shown[1].change,first)
  assert(({images()})[2]<=60)
 else assert(not R.reading and first==#R.rows) end
 told()
end
-- Another piece on trial while the list is being read: the old numbers go, and the reading starts again.
local try=R.shown[3]
if slow then E.lab("pieces",16);R.query="a";S.Draw();assert(R.reading);R.query="";E.lab("pieces",5);S.Draw() end
S.workshop.change(try.apply);S.Draw();images();told()
-- Closed in the middle: nothing goes on behind, and the list ends its reading when it comes back.
if slow then
 R.filter="all";S.Draw();assert(R.reading)
 S.frame:Hide();for i=1,5 do advance() end
 local was=time;for i=1,20 do advance() end;assert(R.reading and time==was)
 S.frame:Show();S.Draw();images()
else R.filter="all";S.Draw() end
told()
return table.concat(out,"\n")""")
    a,b=play(False),play(True)
    assert a==b,[p for p in zip(a.split("\n"),b.split("\n")) if p[0]!=p[1]][:3]
    print("%s %d: a list read over several images ends like one read at once, %s, %d lines OK"%(name,level,"with its fights" if beta else "statistics",len(a.split("\n"))))

PARTS=("true","rare","spread","kept","tree","pole","switch","honest","coats","hands","blows","drawn","points","card","bar","sixty","roles","learned","early","real","screens","firm","company","waiting","beast","hunter","spared","stale","paired")
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    each=dict(true=[(name,level,lang) for name,level in (('PALADIN',40),('ROGUE',20),('WARLOCK',40)) for lang in ('fr','en')],waiting=[('WARRIOR',40,(20660,),(8380,)),('MAGE',40,(8408,),()),('ROGUE',40,(8621,),(1767,)),('DRUID.cat',40,(5201,),()),('PALADIN',40,(20918,),(20306,)),('SHAMAN.enhancement',40,(10412,),())],tree=[(name,) for name in ROLE if name not in HOLD],kept=[(name,) for name in ROLE if name not in ('ROGUE','WARRIOR',*HOLD)],honest=[(name,level) for name in ROLE for level in (20,40)],switch=[(name,38 if name=="PALADIN" else 30) for name in ROLE],
     screens=[(name,lang) for name in ROLE for lang in ('fr','en')],
     rare=[(name,42) for name in ROLE],spared=[(name,40) for name in ('PALADIN','ROGUE','WARLOCK','PALADIN.tank')],
     paired=[('PALADIN',),('ROGUE',),('WARRIOR',)],
     spread=[(name,level,beta) for name,level in (('PALADIN',38),('ROGUE',30)) for beta in (False,True)],hands=[('ROGUE',),('WARRIOR',)],blows=[(20,),(40,)],points=[('ROGUE',20),('WARRIOR',30),('MAGE',40),('PRIEST',20),('DRUID.cat',40)],coats=[('WARLOCK',30),('WARLOCK',40),('ROGUE',20),('ROGUE',40),('WARRIOR',30),('PALADIN',38),('MAGE',40),('PRIEST',30),('SHAMAN',30),('SHAMAN.enhancement',30),('DRUID',40),('DRUID.cat',40)])
    parallel.run("beta",[(name,args) for name in names for args in each.get(name,[()])])
