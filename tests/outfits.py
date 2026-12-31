"""Several outfits for one character (Wardrobe.lua, docs/TENUES.md): the ones of the equipment manager of the game, what each one is
for, one line for each of them in a tooltip, and the role that follows the outfit that is put on.

    python tests/outfits.py            everything, or the names of functions
    python tests/outfits.py --draw     the page of the settings as well, in apercus/"""
import sys
import beta,classes,display,quests,ui

# The equipment manager as the client answers it: a number for where each piece is, the places set aside, the pieces that are gone.
# Whatever would save, change or put on an outfit is an error.
CLIENT='''
-- bankHeld: links in the first tab of the bank. Closed, the client calls these pieces lost (seen in the game, client 1.60.1).
outfits,bankHeld,bankOpen={},{},false
function bank(open,list)
 if list then bankHeld=list end
 mockBags[6]=open and bankHeld or nil;bankOpen=open
 mockEvent(open and "BANKFRAME_OPENED" or "BANKFRAME_CLOSED");mockDrain(60000)
end
hiddenValue=setmetatable({},{__index=function() error("a hidden value was read") end})
function issecretvalue(v) return v==hiddenValue end
C_EquipmentSet={}
for name in ("AssignSpecToEquipmentSet ClearIgnoredSlotsForSave CreateEquipmentSet DeleteEquipmentSet IgnoreSlotForSave ModifyEquipmentSet PickupEquipmentSet SaveEquipmentSet UnassignEquipmentSetSpec UnignoreSlotForSave UseEquipmentSet"):gmatch("%S+") do
 C_EquipmentSet[name]=function() error(name.." called by the addon") end
end
local function find(id) for _,o in ipairs(outfits) do if o.id==id then return o end end error("no outfit "..tostring(id)) end
local function number(link) return link and tonumber(link:match("item:(%d+)")) end
twin={} -- by outfit: a piece that is not the one that he wears, though it has the same number
local function place(slot,id,taken,other)
 if number(GetInventoryItemLink("player",slot))==id and not other then return 0x100000+slot end
 for bag,list in pairs(mockBags) do for n,link in pairs(bag<5 and list or {}) do if number(link)==id and not taken[bag.."/"..n] then taken[bag.."/"..n]=true;return 0x300000+bag*256+n end end end
 for n,held in ipairs(bankOpen and bankHeld or {}) do if number(held)==id and not taken["6/"..n] then taken["6/"..n]=true;return 0x700000+256+n end end
 return -1
end
local function read(o)
 local where,taken={},{}
 for slot,id in pairs(o.gear) do where[slot]=place(slot,id,taken,twin[o]==id) end
 return where
end
asked=0
function C_EquipmentSet.GetEquipmentSetIDs() asked=asked+1;local t={};for _,o in ipairs(outfits) do t[#t+1]=o.id end;return t end
function C_EquipmentSet.GetEquipmentSetInfo(id)
 local o=find(id)
 local all,on,bags,lost=0,0,0,0
 for slot,at in pairs(read(o)) do if not (o.skip or {})[slot] then all=all+1;if at==-1 then lost=lost+1 elseif at<0x200000 then on=on+1 else bags=bags+1 end end end
 local skipped=0;for _ in pairs(o.skip or {}) do skipped=skipped+1 end
 return o.secret and hiddenValue or o.name,o.icon or 132938,id,on==all,all,on,bags,lost,skipped
end
function C_EquipmentSet.GetItemIDs(id) local o,t=find(id),{};for slot=1,19 do t[slot]=(o.skip or {})[slot] and -1 or o.gear[slot] or 0 end;return t end
function C_EquipmentSet.GetItemLocations(id) local o=find(id);local t=read(o);for slot=1,19 do if (o.skip or {})[slot] then t[slot]=1 elseif not o.gear[slot] then t[slot]=0 end end;return t end
-- The number of an empty place is not documented: 0, or nothing. Its location says that it is empty.
hollow=false
do local ids=C_EquipmentSet.GetItemIDs;function C_EquipmentSet.GetItemIDs(id) local t=ids(id);if hollow then for slot=1,19 do if t[slot]==0 then t[slot]=nil end end end;return t end end
function C_EquipmentSet.GetIgnoredSlots(id) local o,t=find(id),{};for slot=1,19 do t[slot]=(o.skip or {})[slot] or false end;return t end
-- The best pieces for a role at a level, or nearly. turn moves the choice down the list. kept: the main hand and the shield.
function best(role,level,turn,hand,shield)
 local db,M,now,out=DeltaSimCatalog,DeltaSimProfiles,S.roles.now,{}
 S.roles.now=S.roles.list and assert(S.roles.find(role),role) or nil
 for _,slot in ipairs(M.slots) do
  local list={}
  for id,i in pairs(db.items) do
   local at=DeltaSimLevels[id] or i.ilvl or 99
   if DeltaSimSources.items[id] and M.fits(i,slot) and i.q<=3 and i.q>=2 and not i.suffix and i.phase==1 and (i.faction or 1)==1 and at<=level and at>=level-12 and not i.effects
      and not (level<40 and DeltaSimHeavyArmor[id]==((S.class.key=="WARRIOR" or S.class.key=="PALADIN") and 4 or 3))
      and (slot~=16 or not hand or (i.hand==4)==(hand==4)) and (slot~=17 or shield and i.wt=="Shield" or not shield and i.wt~="Shield") and M.canEquip(out,slot,id) then list[#list+1]={id=id,v=S.path.measure(id,nil,slot)} end
  end
  table.sort(list,function(a,b) if a.v~=b.v then return a.v>b.v end return a.id<b.id end)
  if list[1] and not (slot==17 and (db.items[out[16]] or {}).hand==4) then out[slot]=list[math.min(#list,turn or 1)].id end
 end
 S.roles.now=now
 return out
end
-- What the worn equipment says of a piece, at once.
function main(id) local item=S.loot.parse(mockItem(id));local v=S.verdict.of(item,(S.loot.plan(item)));return S.verdict.tone(v.rows[v.best]) end
function copy(t) local o={};for k,v in pairs(t) do o[k]=v end;return o end
-- Everything that no outfit wears now is in the bags.
function pack(extra)
 local need,bag={},{}
 for _,o in ipairs(outfits) do
  local held={};for _,id in pairs(o.gear) do if not (o.gone or {})[id] then held[id]=(held[id] or 0)+1 end end
  for id,n in pairs(held) do need[id]=math.max(need[id] or 0,n) end
 end
 for _,id in pairs(worn) do if need[id] then need[id]=need[id]-1 end end
 for id,n in pairs(need) do for i=1,n do bag[#bag+1]=mockItem(id) end end
 -- Sixteen places a bag: what else he found has its own.
 local more={};for _,id in ipairs(extra or {}) do more[#more+1]=mockItem(id) end
 mockBags[0],mockBags[1]=bag,more
end
-- What a click of the player on an outfit does, piece by piece.
function wear(o,extra)
 for slot=1,18 do
  local id=o.gear[slot]
  if not (o.skip or {})[slot] and worn[slot]~=id then worn[slot]=id;pack(extra);mockEvent("PLAYER_EQUIPMENT_CHANGED",slot) end
 end
 pack(extra)
 mockEvent("EQUIPMENT_SWAP_FINISHED",true,o.id);mockEvent("BAG_UPDATE_DELAYED");mockDrain(100000)
end
function saved(list) outfits=list;pack();mockEvent("EQUIPMENT_SETS_CHANGED");mockDrain(100000) end
function bare(text) return (text:gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("^ +","")) end
-- The lines of the tooltip of a piece. how: nil for the two lines, true for everything.
function tip(id,how) local item=S.loot.parse(mockItem(id));local t={};for j,line in ipairs(S.verdict.lines(item,S.verdict.current(item),how)) do t[j]=bare(line) end;return table.concat(t,"\\n") end
function line(id,name,how) for text in (tip(id,how).."\\n"):gmatch("(.-)\\n") do if text:find(name,1,true)==1 then return text end end end
function answer(id,name) local item=S.loot.parse(mockItem(id));for _,one in ipairs(S.wardrobe.answers(item)) do if one.outfit.name==name then return one end end end
function known(id) for _,o in ipairs(S.wardrobe.list) do if o.id==id then return o end end end
function role(id) local o=known(id);return o.role and o.role.key or tostring(o.role),o.how end
'''
START='start();R=S.roles;W=S.wardrobe;S.state.talentString=learn("%s",level);reread();'
def session(token,level,role=None,saved=None):
    vm=classes.session(token,level,saved)
    vm.execute(CLIENT,name="outfits client")
    vm.execute(START%role if role else 'start();R=S.roles;W=S.wardrobe;reread();')
    return vm
def paladin():
    """A Paladin who levels to strike, holds and heals in dungeons: three outfits, three lines, and the role of the one that he puts on."""
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
assert(R.now.key=="retribution" and R.why=="talents")
strike,hold,heal={id=0,name="Vindicte",gear=best("retribution",36,1,4)},{id=1,name="Mon Tank",gear=best("tank",36,1,1,true)},{id=2,name="Soins donjon",gear=best("holy",36,1,1,true)}
worn=copy(strike.gear);saved({strike,hold,heal});reread()
assert(role(0)=="retribution" and role(1)=="tank" and role(2)=="holy",W.told())
for _,o in ipairs(W.list) do assert(o.how=="name" and o.sure) end
assert(W.now.id==0 and R.now.key=="retribution" and R.why=="outfit" and #W.others()==2)
-- One sign for each word, the same as in the window: "?" to check, "±" uncertain, "=" too close.
local seen={}
for _,o in ipairs({hold,heal}) do for _,q in ipairs({"tank","holy","retribution"}) do for turn=1,5 do for _,id in pairs(best(q,38,turn,1)) do
 local one=answer(id,o.name)
 if one and one.face=="same" then local n=S.verdict.stone(one.face,one.word);assert(n==S.verdict.badge(one.row),one.word.." "..n);seen[n]=true end
end end end end
assert(seen.mixed)
-- A better shield: for the tank, never for who holds a two-handed weapon.
local shield=best("tank",38,1,1,true)[17];assert(shield~=hold.gear[17])
local t=tip(shield)
assert(line(shield,"Mon Tank"):find("Mieux",1,true),t);assert(not line(shield,"Vindicte"),t)
-- Each one is read against its own piece: the same answer as when it is worn.
local two={}
for _,id in ipairs({shield,best("holy",38,1,1,true)[1],best("retribution",38,1,4)[7],best("tank",38,2,1,true)[5],best("holy",38,3,1,true)[16]}) do two[#two+1]={id,answer(id,"Mon Tank"),answer(id,"Soins donjon")} end
wear(hold)
assert(R.now.key=="tank" and R.why=="outfit" and W.now.id==1,tostring(R.now.key).." "..W.told())
for _,q in ipairs(two) do if not q[2].mine then assert(main(q[1])==q[2].face,q[1].." "..q[2].face) end end
assert(line(shield,"Vindicte"):find("Pas pour elle",1,true),tip(shield))
wear(heal);assert(R.now.key=="holy")
for _,q in ipairs(two) do if not q[3].mine then assert(main(q[1])==q[3].face,q[1].." "..q[3].face) end end
-- A piece that one of them holds says so, and nothing else of it.
assert(line(hold.gear[5],"Mon Tank"):find("Déjà dedans",1,true),tip(hold.gear[5]))
-- He clicks on a role: his choice, until he puts another outfit on.
R.choose("retribution");assert(R.now.key=="retribution" and R.why=="chosen" and #W.others()==3)
reread();assert(R.now.key=="retribution")
wear(strike);assert(R.now.key=="retribution" and R.why=="outfit" and not S.state.role)
-- He replaces two pieces and does not save the outfit again: it is still this one.
worn[5],worn[7]=best("retribution",38,2,4)[5],best("retribution",38,2,4)[7];pack();mockEvent("PLAYER_EQUIPMENT_CHANGED",5);reread()
assert(not W.now.on and W.now.id==0 and R.now.key=="retribution" and #W.others()==2)
-- The next session: before the client knows the outfits, the role is the one of yesterday.
wear(hold);assert(S.state.outfit.role=="tank")
local kept=outfits;W.had=nil;outfits={};mockEvent("EQUIPMENT_SETS_CHANGED");W.seen=nil;assert(R.sync()==false and R.now.key=="tank" and #W.others()==0)
saved(kept);assert(R.now.key=="tank" and W.now.id==1)
assert(S.checkup.text():find("outfits=3 retribution:name:",1,true) and not S.checkup.text():find("Soins",1,true))
-- The client says nothing for a moment, and nothing changed: what he chose stays.
kept=outfits;outfits={};mockEvent("BAG_UPDATE_DELAYED");W.dirty=true;W.read();assert(S.state.outfit and #W.list==0);saved(kept);assert(W.now.id==1)
-- He deletes them all: nothing is left of the last one, his talents speak again.
saved({});assert(not S.state.outfit and R.now.key=="retribution" and R.why=="talents",R.now.key.." "..R.why)
-- His only outfit was set aside, then deleted: the next one, with the same number, starts afresh.
saved({hold});W.choose(1,false);assert(S.state.outfits[1]==false);saved({});assert(S.state.outfits==nil);saved({hold});assert(role(1)=="tank",W.told())
''',name="outfits PALADIN")
    print("A Paladin with three outfits: one line each, against its own piece, the same answer as once it is worn; the role follows OK")
def pieces():
    """Names that say nothing: what an outfit is made of says what it is for. Outfits that look alike change nothing."""
    for token,talents,made in (("WARRIOR","arms",(("arms",4,False),("tank",1,True))),("PALADIN","retribution",(("retribution",4,False),("tank",1,True),("holy",1,True))),
      ("DRUID","restoration",(("restoration",1,False),("cat",4,False),("bear",4,False))),("PRIEST","shadow",(("shadow",1,False),("holy",1,False))),
      ("SHAMAN","enhancement",(("enhancement",1,True),("restoration",1,True)))):
        for level in (24,38,52):
            vm=session(token,level,talents)
            vm.execute("made,sideOf={},{};for j,q in ipairs(%s) do made[j]={id=j,name='Tenue '..j,gear=best(q[1],level-2,2,q[2],q[3])};sideOf[j]=R.find(q[1]).side end"%("{"+",".join('{"%s",%d,%s}'%(r,h,str(s).lower()) for r,h,s in made)+"}"))
            vm.execute('''
worn=copy(made[1].gear);saved(made);reread()
for j,o in ipairs(W.list) do assert(o.role.side==sideOf[j],token.." "..level.." "..j.." "..W.told()) end
-- The one of his talents stays his own way: the pieces only name a side.
assert(R.now.side==sideOf[1] and (R.now.side~=R.base().side or R.now==R.base()),R.now.key)
for j,o in ipairs(made) do wear(o);assert(R.now.side==sideOf[j],token.." "..level.." "..j.." "..R.now.key.." "..W.told()) end
wear(made[1]);assert(R.now.side==sideOf[1])
-- Twice the same outfit: nobody can say, the talents do.
local same={{id=7,name="A",gear=copy(made[1].gear)},{id=8,name="B",gear=copy(made[1].gear)}}
saved(same);reread();assert(role(7)==R.base().key and role(8)==R.base().key and select(2,role(7))=="talents",W.told())
''',name="pieces %s %d"%(token,level))
    # At this level the healer in mail has the best shield of the two: it takes more than the number of armor to say who holds.
    vm=session("PALADIN",58,"retribution")
    vm.execute('''worn=best("retribution",56,1,4);saved({{id=0,name="1",gear=copy(worn)},{id=1,name="2",gear=best("holy",56,1,1,true)}});reread()
assert(role(0)=="retribution" and role(1)=="holy",W.told())''',name="pieces PALADIN 58")
    print("Without a name that speaks, the pieces tell who strikes, holds or heals: five classes, three levels; two alike say nothing OK")
def names_():
    """The words that the player may write, in both languages, with their accents."""
    vm=session("DRUID",30,"cat")
    vm.execute('''
local gear=best("cat",28,1,4);worn=copy(gear)
local list,want={},{["Farouche - chat"]="cat",["OURS"]="bear",["Équilibre"]="balance",["Resto"]="restoration",["Heal"]="restoration",["Tank"]="bear",["dps"]="cat",["Pêche"]="false",["Level up"]="cat",["Bear tank"]="bear"}
local n=0
for name in pairs(want) do list[#list+1]={id=n,name=name,gear=copy(gear)};n=n+1 end
saved(list);reread()
for _,o in ipairs(W.list) do local got=o.role and o.role.key or tostring(o.role);assert(got==want[o.name] and o.how=="name",o.name.." "..got) end
-- Two sides at once: the name says nothing.
saved({{id=0,name="Tank et heal",gear=gear},{id=1,name="Défaut",gear=gear}});assert(select(2,role(0))=="talents" and select(2,role(1))=="talents",W.told())
''',name="names DRUID")
    print("The names of the outfits: French, English, accents, a fishing outfit that nobody asks for OK")
def kept():
    """The places that an outfit leaves alone, a piece that was sold, one in the bank, a suffix that nobody can read."""
    vm=session("WARRIOR",38,"arms")
    vm.execute('''
strike,hold={id=3,name="Armes",gear=best("arms",36,1,4)},{id=5,name="Tank",gear=best("tank",36,1,1,true)}
local neck=hold.gear[2]
hold.skip={[15]=true};worn=copy(strike.gear);saved({strike,hold});reread()
local o=known(5);assert(o.same[15] and not o.gear[15] and not o.same[5])
-- His own cloak stays on with this outfit: it is the one that a new cloak is read against.
assert(W.sheet(o).gear[15]==strike.gear[15] and W.sheet(o).gear[5]==hold.gear[5] and W.sheet(o).gear[16]==hold.gear[16])
assert(L.baseline().gear[5]==strike.gear[5])
-- Sold: the game would leave there what he wears.
hold.gone={[neck]=true};pack();mockEvent("EQUIPMENT_SETS_CHANGED");o=(W.others())[1];assert(o.same[2] and o.lost==1 and W.sheet(o).gear[2]==strike.gear[2],W.told())
-- In the bank, then the bank closes.
hold.gone=nil;hold.gone={[hold.gear[5]]=true};pack();bank(true,{mockItem(hold.gear[5])});o=(W.others())[1]
assert(not o.same[5] and o.gear[5]==hold.gear[5] and not o.vague[5] and o.away==1,W.told())
bank(false);mockEvent("EQUIPMENT_SETS_CHANGED");o=(W.others())[1];assert(o.gear[5]==hold.gear[5] and o.lost==0 and o.away==1,W.told())
-- A piece with a random suffix that nobody can read: no line for its place, the others answer.
local green;for id,i in pairs(DeltaSimCatalog.items) do if i.suffix and DeltaSimProfiles.fits(i,5) and (not green or id<green) then green=id end end
hold.gear[5]=green;hold.gone={[green]=true};pack();bank(true,{mockItem(green)});o=(W.others())[1];assert(o.vague[5],W.told())
local chest,head=best("tank",38,1,1,true)[5],best("tank",38,1,1,true)[1];assert(not answer(chest,"Tank") and answer(head,"Tank"),"vague")
-- An enchant of the piece that leaves goes to the one that comes, on this outfit too.
hold.gear[5]=best("tank",36,1,1,true)[5];hold.gone=nil;bank(false,{});pack();local link=mockItem
mockItem=link;for n,text in ipairs(mockBags[0]) do if text:find("item:"..hold.gear[5]..":") then mockBags[0][n]=text:gsub("(item:%d+:)%d*","%11891") end end
mockEvent("EQUIPMENT_SETS_CHANGED");o=(W.others())[1];assert(o.ench[5]==1891,tostring(o.ench[5]))
local item=L.parse(mockItem(chest));local row=S.facts.plan(W.sheet(o),item).rows[1];assert(row.ench==1891,tostring(row.ench))
-- The client hides one value: this outfit does not exist, the others do.
hold.secret=true;mockEvent("EQUIPMENT_SETS_CHANGED");assert(#W.others()==0 and #W.list==1);hold.secret=nil
''',name="kept WARRIOR")
    print("Places left alone, pieces sold, in the bank or unreadable, enchants, a value that the client hides OK")
def banked():
    """An outfit whose pieces wait in the bank: the client calls them lost once it is closed. None of them is a gain for its own outfit, and
    nobody is told to save it again. Seen on a Paladin whose two outfits hold the same leggings under two suffixes."""
    vm=session("PALADIN",42,"retribution")
    vm.execute('''
strike,heal={id=0,name="DPS",gear=best("retribution",40,1,4)},{id=1,name="HEAL",gear=best("holy",40,2,1,true)}
-- The leggings of the two outfits: the same number, another suffix. Mail, with a suffix for each.
local legs,eagle,knight=7455,12718,12755
strike.gear[7],heal.gear[7]=legs,legs
worn=copy(strike.gear);local link=mockItem
local plain=GetInventoryItemLink
function GetInventoryItemLink(unit,slot) if slot==7 and worn[7]==legs then return link(legs,0,knight) end return plain(unit,slot) end
local far={};heal.gone={}
for slot,id in pairs(heal.gear) do if id~=strike.gear[slot] or slot==7 then far[#far+1]=slot==7 and link(legs,0,eagle) or link(id);if slot~=7 then heal.gone[id]=true end end end
-- The client tells one pair of leggings from the other: those that he wears are not those of this outfit.
twin={[heal]=legs}
saved({strike,heal});reread()
-- The first login after the update, the bank closed: nothing is known of these pieces, they are gone as far as anyone can tell.
local o=known(1);local n=#far;assert(o.lost==n and o.away==0,W.told().." "..n)
-- One visit is enough, whatever the bags do.
bank(true,far);o=known(1);assert(o.lost==0 and o.away==n and not next(o.vague),W.told())
assert(o.gear[7]==legs and o.suffix[7]==eagle and known(0).suffix[7]==knight)
local stamp=W.stamp
local function check(when)
 for _,text in ipairs(far) do
  local item=L.parse(text);local all=W.answers(item);local said
  for _,one in ipairs(all) do if one.outfit.name=="HEAL" then said=one end end
  assert(said and said.word==T("outfit.mine"),when..": "..text.." "..tostring(said and said.word).." "..W.told())
 end
 o=known(1);assert(not W.stale(o) and o.lost==0 and o.away==n,when..": "..W.told())
end
T=S.text
check("open");bank(false);check("closed");assert(W.stamp==stamp,"an answer changed with the door of the bank")
-- The page of the settings says where they are, and the diagnostic too.
local rows=W.settings();local text=rows[2].text;assert(text:find(T("outfit.away",n),1,true),text);assert(W.told():find("/0b"..n,1,true),W.told())
-- After a logout the memory stays.
W.text,W.seen=nil,nil;mockEvent("EQUIPMENT_SETS_CHANGED");check("again")
-- One of them is sold: at the next visit it is gone, the others stay.
local sold=table.remove(far,1);n=#far;bank(true,far);bank(false);o=known(1);assert(o.lost==1 and o.away==n,W.told());assert(W.stale(o)==T("outfit.lostOne"))
-- He deletes the outfit: nothing is kept of it.
saved({strike});assert(not S.state.banked)
''',name="banked PALADIN")
    print("An outfit in the bank: whole once it was seen there, bank open or closed, until a piece is sold OK")
def quiet():
    """Without an outfit nothing changes, in a fight nothing is computed, and no fight starts for an outfit in the bags."""
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
strike,hold={id=3,name="DPS",gear=best("retribution",36,1,4)},{id=5,name="Tank",gear=best("tank",36,1,1,true)}
worn=copy(strike.gear);pack({});reread()
local ids={};for _,id in pairs(best("retribution",38,2,4)) do ids[#ids+1]=id end;for _,id in pairs(best("tank",38,2,1,true)) do ids[#ids+1]=id end;table.sort(ids)
local function all(how) local t={};for _,id in ipairs(ids) do t[#t+1]=tip(id,how) end;return table.concat(t,"\\n--\\n") end
local short,long=all(),all(true)
assert(#W.answers({id=1,slots={5},key="1/0"})==0,"a piece that nobody knows")
local held=C_EquipmentSet;C_EquipmentSet=nil;W.dirty=true;assert(all()==short and all(true)==long and not W.possible());C_EquipmentSet=held;W.dirty=true
assert(all()==short and all(true)==long)
-- One outfit, the one that he wears: the same words.
saved({strike});reread();assert(all()==short)
-- With two, the first lines are the same and one comes after them.
saved({strike,hold});local text=all()
for j,id in ipairs(ids) do local a=tip(id);local lines=select(2,a:gsub("\\n",""));assert(line(id,"Tank"),a) end
assert(#text>#short)
-- In a fight: what is known shows, the rest waits, and the client is not asked.
reread();local first=ids[1];tip(first);local n=asked
mockCombat=true;assert(line(first,"Tank") and not line(ids[2],"Tank") and #W.answers(L.parse(mockItem(ids[2])))==0 and asked==n);mockCombat=false
assert(line(ids[2],"Tank"))
''',name="quiet PALADIN")
    # The DPS of his level: a fight for what he wears, none for what waits in the bags, and the same number with or without outfits.
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
strike,hold={id=3,name="DPS",gear=best("retribution",36,1,4)},{id=5,name="Tank",gear=best("tank",36,1,1,true)}
DeltaSimDB.beta=true;worn=copy(strike.gear);pack({});reread();mockDrain(400000)
local chest=best("retribution",38,2,4)[5];assert(chest~=strike.gear[5])
local function played() local item=L.parse(mockItem(chest));for turn=1,4 do L.plan(item);mockDrain(400000) end;return L.plan(item).facts.rows[1].list.fights end
local one=assert(played());saved({strike,hold});mockDrain(400000);local two=assert(played())
assert(one.delta==two.delta and one.margin==two.margin,one.delta.." "..two.delta)
wear(hold);mockDrain(400000);assert(R.now.key=="tank" and not S.beta.on())
local n=engineCalls;local other=answer(chest,"DPS");mockDrain(400000);assert(other.face and not other.row.facts.fights and engineCalls==n,engineCalls-n.." fights")
''',name="beta PALADIN")
    print("No outfit, no difference; nothing in combat; no fight for an outfit in the bags, the same DPS for the one that is worn OK")
def decide():
    """The page of the settings: his word is the last one, an outfit that he ignores is gone, ten of them hold on two pages."""
    vm=session("SHAMAN",38,"enhancement")
    vm.execute('''
strike,heal={id=0,name="A",gear=best("enhancement",36,1,1,true)},{id=1,name="B",gear=best("restoration",36,1,1,true)}
worn=copy(strike.gear);saved({strike,heal});reread();open()
local function page() S.Draw();assert(not S.lastDrawError,S.lastDrawError);return S.essentialModel().settings.rows end
local function press_(row,label) for _,q in ipairs(row.options) do if q.label==label then q.run();return end end error("no "..label) end
E.navigate(4);E.settings=6
local rows=page();assert(#rows==2 and rows[1].title=="A" and rows[1].text:find("d’après ses pièces",1,true) and rows[1].text:find("Tu la portes",1,true),rows[1].text)
assert(#rows[1].options==5)
press_(rows[2],"Élémentaire");rows=page();assert(role(1)=="elemental" and rows[2].text=="Élémentaire, ton choix." and S.state.outfits[1]=="elemental")
-- Two ways to strike: his word tells one from the other, and the engine of the class follows.
wear(heal);assert(R.now.key=="elemental" and R.why=="outfit")
press_(page()[2],"Ignorer");assert(role(1)=="false" and R.now.key=="enhancement" and #W.others()==1,W.told())
wear(strike);assert(#W.others()==0 and not tip(heal.gear[5]):find("B",1,true))
press_(page()[2],"Auto");assert(role(1)=="restoration" and S.state.outfits==nil and #W.others()==1,W.told())
-- Ten outfits, the most that the game keeps.
local old=best("restoration",26,1,1,true)
local many={};for j=0,9 do many[j+1]={id=j,name="Une tenue au nom très long "..j,gear=copy(j%2==0 and strike.gear or old)} end
saved(many);rows=page();assert(#rows==6 and rows[6].options[1].label=="Suivantes")
local seen={};for turn=1,3 do rows=page();for _,row in ipairs(rows) do seen[row.title]=true end;press_(rows[#rows],"Suivantes") end
for _,o in ipairs(many) do assert(seen[o.name],o.name) end
local item
for turn=1,6 do for _,id in pairs(best("restoration",38,turn,1,true)) do local one=answer(id,many[2].name);if one.face=="up" and (not item or id<item.id) then item=L.parse(mockItem(id)) end end end
assert(item,"nothing better");assert(#W.answers(item)==9 and #W.brief(item)==4,#W.answers(item).." "..#W.brief(item).." "..W.told())
-- What is better for one of them is never the line that is left out.
for _,one in ipairs(W.brief(item)) do assert(one.face=="up",one.outfit.name.." "..one.face) end
saved({});rows=page();assert(#rows==1 and rows[1].kind=="note" and rows[1].title=="Aucune tenue enregistrée")
''',name="decide SHAMAN")
    if ui.FONTS:
        vm=session("PALADIN",38,"retribution")
        vm.execute('''strike,hold,heal={id=0,name="Vindicte",gear=best("retribution",36,1,4)},{id=1,name="Mon Tank",gear=best("tank",36,1,1,true)},{id=2,name="Soins",gear=best("holy",36,1,1,true)}
worn=copy(strike.gear);saved({strike,hold,heal});reread();open();E.navigate(4);E.settings=6;S.Draw()''')
        quests.bind(vm);ui.draw(None,"reglages-tenues",strict=True,dry='--draw' not in sys.argv)
        vm.execute("saved({});S.Draw()");quests.bind(vm);ui.draw(None,"reglages-sans-tenue",strict=True,dry='--draw' not in sys.argv)
    print("The page of the outfits: a role by hand, one that is ignored, ten on two pages, none yet; every text in its box OK")
def bags():
    """The bags: a blue arrow on what helps another outfit. A reward and a roll speak of the outfit, not of what he strikes with."""
    vm=session("WARRIOR",38,"arms")
    vm.execute('''
strike,hold={id=3,name="Armes",gear=best("arms",36,1,4)},{id=5,name="Tank",gear=best("tank",36,1,1,true)}
worn=copy(strike.gear);saved({strike,hold});reread()
local shield,own=best("tank",38,1,1,true)[17],strike.gear[5]
local item=L.parse(mockItem(shield))
assert(W.serves(item)==nil,"asked for");for i=1,20 do advance() end;assert(W.serves(item)==true and S.bags.face(item)=="other")
-- The same arrow as for a gain, in blue. The next piece of this slot has its own colour again.
local t={};for _,name in ipairs({"SetTexture","SetSize","SetPoint","SetTexCoord","Show","Hide"}) do t[name]=function() end end
function t:SetDesaturated(on) self.grey=on end;function t:SetVertexColor(r,g,b) self.tint={r,g,b} end
local slot={CreateTexture=function() return t end};S.bags.mark(slot,"up");assert(t.grey==nil and not t.tint)
S.bags.mark(slot,"other");assert(t.grey==true and t.tint[1]<.5 and t.tint[3]==1);S.bags.mark(slot,"up");assert(t.grey==false and t.tint[1]==1 and t.tint[2]==1)
-- One that the tank has already is worth no arrow, and neither is a better sword for who strikes: that one is green.
local held=L.parse(mockItem(hold.gear[17]));W.serves(held);for i=1,20 do advance() end;assert(W.serves(held)==false and S.bags.face(held)~="other")
-- Its own shield is better than none, and worse than the one of his outfit: a reward says nothing any more.
local worse=best("tank",30,4,1,true)[17];assert(worse~=shield and worse~=hold.gear[17])
assert(R.other(L.parse(mockItem(shield)))=="hold" and R.other(L.parse(mockItem(worse)))==nil,tostring((R.other(L.parse(mockItem(worse))))))
outfits={};mockEvent("EQUIPMENT_SETS_CHANGED");assert(R.other(L.parse(mockItem(worse)))=="hold")
assert(not S.bags.lastError and not W.lastError,tostring(S.bags.lastError or W.lastError))
''',name="bags WARRIOR")
    print("The bags: a blue arrow for another outfit, a reward read against the outfit that it would join OK")
def idle():
    """What nobody fights in: a fishing pole, a carrot, clothes for the town, whatever their name. And they change no role."""
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
local ROD,CARROT=6256,11122
C_Item=C_Item or {};local instant=C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant=function(id) if id==ROD then return id,"","","INVTYPE_2HWEAPON",1,2,20 end if instant then return instant(id) end end
strike,heal={id=0,name="Tenue 1",gear=best("retribution",36,1,4)},{id=1,name="Tenue 2",gear=best("holy",36,1,1,true)}
fish,ride,town={id=2,name="Tenue 3",gear=copy(heal.gear)},{id=3,name="Tenue 4",gear=copy(strike.gear)},{id=4,name="Tenue 5",gear={[5]=strike.gear[5],[8]=strike.gear[8]}}
fish.gear[16],fish.gear[17]=ROD,nil;ride.gear[13]=CARROT
worn=copy(strike.gear);saved({strike,heal,fish,ride,town});reread()
assert(role(0)=="retribution" and role(1)=="holy" and #W.others()==1,W.told())
for id,how in pairs({[2]="tool",[3]="tool",[4]="weak"}) do assert(role(id)=="false" and select(2,role(id))==how,W.told()) end
-- He heals, then he fishes: he is still a healer. What he holds is a pole, and his healing outfit has its own line.
wear(heal);assert(R.now.key=="holy" and R.why=="outfit" and W.now.id==1 and not W.aside)
local mace=best("holy",38,2,1,true)[16];assert(not line(mace,"Tenue 2"))
wear(fish);assert(R.now.key=="holy" and W.now.id==1 and W.aside and line(mace,"Tenue 2"),W.told())
open();E.navigate(4);E.settings=6;S.Draw();local rows=S.essentialModel().settings.rows
assert(rows[3].text=="Ignorée : elle sert à pêcher ou à voyager.  Tu la portes." and rows[5].text=="Ignorée : trop faible pour se battre." and not rows[2].text:find("Tu la portes",1,true),rows[3].text)
wear(strike);assert(R.now.key=="retribution" and not W.aside)
hollow=true;saved({strike,heal,fish,ride,town});assert(role(4)=="false" and select(2,role(4))=="weak" and role(1)=="holy",W.told());hollow=false
-- One click brings one back.
W.choose(4,"tank");assert(role(4)=="tank" and #W.others()==2);W.choose(4,nil);assert(role(4)=="false")
-- The game gives the number of a deleted outfit to the next one: what he said of the first is forgotten.
W.choose(1,false);assert(#W.others()==0 and S.state.outfits[1]==false)
saved({strike,fish,ride,town});assert(S.state.outfits==nil)
saved({strike,heal,fish,ride,town});assert(role(1)=="holy" and #W.others()==1,W.told())
-- An outfit named for a side is looked at, however old it is.
town.name="Tank";saved({strike,heal,fish,ride,town});assert(role(4)=="tank")
''',name="idle PALADIN")
    print("Fishing, riding, clothes for the town: no line, no role, one click to bring them back; a number used again starts afresh OK")
def aged():
    """An outfit saved long ago: what he found since then counts, the page and Shift tell when to save it again. And who has none learns of them."""
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
strike,hold={id=3,name="DPS",gear=best("retribution",36,1,4)},{id=5,name="Tank",gear=best("tank",24,1,1,true)}
local good,fair=best("tank",38,1,1,true),best("tank",32,1,1,true)
worn=copy(strike.gear);saved({strike,hold});reread()
-- Better than what the outfit holds: a gain, until something better still waits in a bag.
local tried=0
for _,slot in ipairs({1,5,7,16,17}) do
 local new,old=good[slot],fair[slot]
 if new~=old and answer(old,"Tank").face=="up" then
  pack({new});mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);W.dirty=true
  local one,two=answer(old,"Tank"),answer(new,"Tank")
  R.choose("tank");local b=L.baseline();b.gear[slot],b.ench[slot],b.suffix[slot]=new,nil,nil;if slot==16 or slot==17 then b.gear[16]=slot==16 and new or hold.gear[16];b.gear[17]=slot==17 and new or hold.gear[17] end
  local v=S.verdict.item(L.parse(mockItem(old)),{facts=S.facts.plan(b,L.parse(mockItem(old)))},{});local worse=S.verdict.tone(v.rows[1])=="down";R.choose(nil)
  assert(two.face=="up",slot.." "..two.word)
  if worse then assert(one.owned and one.word=="Tu as mieux" and one.face=="none" and W.serves(L.parse(mockItem(old)))==false,slot.." "..one.word.." "..old.." "..new.." "..tostring(S.facts.required(L.parse(mockItem(new)))).." "..tostring(hold.gear[slot]));tried=tried+1 else assert(one.face=="up",slot.." "..one.word) end
  pack();mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);assert(answer(old,"Tank").face=="up","back")
 end
end
assert(tried>=2,tried)
-- A two-hander of the bags takes nothing from a sword that goes with a shield.
local swords=0
for _,at in ipairs({38,36,34,32,30,28}) do for turn=1,4 do
 local sword=best("tank",at,turn,1,true)[16];pack();mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000)
 if answer(sword,"Tank").face=="up" then swords=swords+1;pack({best("retribution",38,1,4)[16]});mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);assert(answer(sword,"Tank").face=="up",answer(sword,"Tank").word) end
end end
assert(swords>0,"no sword")
-- Two rings: one better in the bag leaves room for another gain, two of them do not.
local rings={};for _,at in ipairs({38,36,34,32,30}) do for turn=1,3 do local id=best("tank",at,turn,1,true)[11];if id then rings[id]=true end end end
local list={};for id in pairs(rings) do list[#list+1]={id=id,v=(function() local now=S.roles.now;S.roles.now=R.find("tank");local v=S.path.measure(id,nil,11);S.roles.now=now;return v end)()} end
table.sort(list,function(a,b) return a.v>b.v end)
if #list>=3 and answer(list[#list].id,"Tank").face=="up" then
 pack({list[1].id});mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);assert(answer(list[#list].id,"Tank").face=="up","one ring")
 pack({list[1].id,list[2].id});mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);assert(answer(list[#list].id,"Tank").owned,"two rings");two=true
end
-- Two pieces were sold, another one was replaced.
hold.gone={[hold.gear[5]]=true,[hold.gear[7]]=true};pack();mockEvent("EQUIPMENT_SETS_CHANGED")
open();E.navigate(4);E.settings=6;S.Draw();assert(not S.lastDrawError,S.lastDrawError);local rows=S.essentialModel().settings.rows
assert(rows[2].text=="Protection. 2 pièces manquent : réenregistre-la." and rows[1].text:find("Tu la portes",1,true),rows[2].text)
assert(line(good[1],"2 pièces manquent",true) and not line(good[1],"2 pièces manquent"),tip(good[1],true))
hold.gone=nil;worn[5]=good[5];pack();mockEvent("PLAYER_EQUIPMENT_CHANGED",5);reread()
rows=S.essentialModel().settings.rows;assert(rows[1].text:find("1 pièce a changé",1,true) and not rows[2].text:find("pièce",1,true),rows[1].text)
''',name="aged PALADIN")
    if ui.FONTS:
        vm.execute("hold.gone={[hold.gear[5]]=true,[hold.gear[7]]=true};pack();mockEvent('EQUIPMENT_SETS_CHANGED');S.Draw()")
        quests.bind(vm);ui.draw(None,"reglages-tenues-vieilles",strict=True,dry='--draw' not in sys.argv)
    rings=vm.eval("two or false")
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
-- A better mace of his bag, that nobody taught him to use, is nothing better than this axe.
local axe,mace,missing=9383,6327
local strike,hold={id=3,name="DPS",gear=best("retribution",24,1,4)},{id=5,name="Tank",gear=best("tank",24,1,1,true)}
worn=copy(hold.gear);saved({strike,hold});C_PlayerInfo=nil
C_SkillInfo={GetSkillLineInfoByID=function(id) if id~=missing then return {name="Arme",rank=190,maxRank=190,modifier=0} end end}
local function carry(list) mockEvent("SKILL_LINES_CHANGED");mockDrain(20000);pack(list);mockEvent("BAG_UPDATE_DELAYED");mockDrain(20000);reread() end
carry();assert(answer(axe,"DPS").face=="up");carry({mace});assert(answer(axe,"DPS").owned,answer(axe,"DPS").word)
carry();missing=160;carry({mace});assert(answer(axe,"DPS").face=="up",answer(axe,"DPS").word)
''',name="untaught PALADIN")
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
worn=best("retribution",36,1,4);pack({});reread();DeltaSimDB.hinted=99;S.state.told={role="holy",n=99}
local ids,turn={},0;for _,id in pairs(best("retribution",38,2,4)) do ids[#ids+1]=id end;table.sort(ids);assert(#ids>=12)
local function said()
 turn=turn%#ids+1;local link=mockItem(ids[turn])
 GameTooltip:hover(link);mockDrain(60000);GameTooltip:Hide();GameTooltip:hover(link);local text=GameTooltip:body();mockDrain(60000);assert(GameTooltip:body()==text,"it moved");GameTooltip:Hide()
 return text:find("Plusieurs rôles ?",1,true)~=nil
end
assert(not said() and not DeltaSimDB.outfits,"his talents speak");R.choose("holy");S.state.told={role="holy",n=99}
local n=0;for turn=1,12 do if said() then n=n+1 end end;assert(n==8,n)
DeltaSimDB.outfits=nil;assert(said() or said() or said(),"again");saved({{id=1,name="Soins",gear=copy(worn)}});R.choose("retribution")
for turn=1,3 do assert(not said(),W.told()) end
''',name="hint PALADIN")
    print("An old outfit: what he found since counts, when to save it again; a role chosen by hand tells of the outfits, eight times%s OK"%(", rings" if rings else ""))
def respent():
    """A Priest who gave up the shadows to heal: the role picked before his new talents goes with them, an outfit that he left does not speak
    for him any more, and a role picked against his talents says so, one click away from them."""
    vm=session("PRIEST",60)
    vm.execute('function settle() end\n'+beta.TREE+'''
now=60
local M=DeltaSimProfiles
-- What the client gives, a build of the class whole or its first points.
function trained(role,points)
 S.state.talentString=nil
 local want=DeltaSimCharacter.ParseTalentString(learn(role,points or 60))
 local own={};for n,v in pairs(byNode) do local r=want[v.key];if r and r>0 then own[n]=r end end
 sets[active]=own;reread()
end
local function is(role,why,what) R.sync();assert(R.now.key==role and R.why==why,what..": "..R.now.key.." "..R.why.." "..W.told()) end
local function line() S.Draw();for _,e in ipairs(S.tips.rows()) do if e.key=="tip/role" then return e end end end
trained("shadow");is("shadow","talents","before")
-- Picked for a while, with the same talents: it stays, and the page says it.
R.choose("holy");is("holy","chosen","picked")
local e=line();assert(e and e.name=="Rôle : Sacré" and e.caption=="Tes talents : Ombre",e and e.name)
trained("shadow",55);is("holy","chosen","fewer points of the same way")
trained("shadow");is("holy","chosen","read again")
e=line();e.go();is("shadow","talents","one click");assert(not line())
-- Another way to do the same thing needs no line.
R.choose("smite");assert(not line());R.choose(nil)
-- The trainer takes the points back, then he spends them one after the other: nothing is decided on the way.
R.choose("shadow");trained("holy",20);is("shadow","chosen","a few points")
trained("holy");is("holy","talents","new talents");assert(not line())
-- A build of the game that he followed the other way: it has no more say once he is another one, and it speaks again when he comes back to it.
local code;for _,b in ipairs(S.class.builds) do if b.role=="shadow" then code=code or b.code end end
trained("shadow");S.companion.choose({name="Ombre",code=code,role="shadow"});is("shadow","road","a build that he follows");assert(not line())
trained("holy");is("holy","talents","healing after it");assert(S.state.road and S.state.road.left)
trained("shadow");is("shadow","road","back to it")
-- Followed at level 60 before the talents: it speaks first, and the page says it, one click away from his talents.
S.companion.choose(nil);trained("holy");S.companion.choose({name="Ombre",code=code,role="shadow"});is("shadow","road","followed first")
e=line();assert(e and e.note:find("modèle",1,true),e and e.note);e.go();is("holy","talents","one click");S.companion.choose(nil)
-- New talents that the client tells in the middle of a fight are read once it is over.
trained("shadow");is("shadow","talents","before a fight")
local want=DeltaSimCharacter.ParseTalentString(learn("holy",60));local own={};for n,v in pairs(byNode) do local r=want[v.key];if r and r>0 then own[n]=r end end;sets[active]=own
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");mockEvent("TRAIT_CONFIG_UPDATED",active);is("shadow","talents","in the fight")
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000);is("holy","talents","after the fight")
-- An outfit to kill, left for clothes that he never saved.
local dark,light=best("shadow",60,1,4),best("holy",60,1,4)
trained("shadow")
strike={id=0,name="Ombre",gear=dark};worn=copy(dark);saved({strike});reread();is("shadow","outfit","worn")
trained("holy");is("shadow","outfit","still on him")
for slot=1,18 do worn[slot]=light[slot];pack();mockEvent("PLAYER_EQUIPMENT_CHANGED",slot) end
reread();assert(W.now and W.now.share<.5,W.now and W.now.share);is("holy","talents","another outfit, that he did not save")
wear(strike);is("shadow","outfit","put on again")
''',name="respent PRIEST")
    # The other way round: a tank who improves his outfit piece by piece stays one, though his talents are for blows.
    vm=session("PALADIN",38,"retribution")
    vm.execute('''
hold={id=0,name="Mon Tank",gear=best("tank",30,1,1,true)};worn=copy(hold.gear);saved({hold});reread()
R.sync();assert(R.now.key=="tank" and R.why=="outfit")
local finer,n=best("tank",38,1,1,true),0
for slot=1,18 do if finer[slot] and finer[slot]~=worn[slot] then worn[slot]=finer[slot];pack();mockEvent("PLAYER_EQUIPMENT_CHANGED",slot);n=n+1 end end
reread();R.sync();assert(W.now.share<.5,n.." "..W.now.share);assert(R.now.key=="tank" and R.why=="outfit",R.now.key.." "..R.why)
''',name="respent PALADIN")
    print("New talents undo a role picked before them, an outfit that was left does not speak any more, one that is improved still does OK")
def others():
    """A Rogue has no role: one line for each outfit all the same. And at level 60, where fights answer for what is worn."""
    vm=session("ROGUE",38)
    vm.execute('''
local a,b=best(nil,36,1,1),best(nil,28,1,1)
worn=copy(a);saved({{id=0,name="Une",gear=a},{id=1,name="Vieille",gear=b},{id=2,name="Pêche",gear=b}});reread()
assert(#W.others()==1 and R.now==nil)
local chest=best(nil,34,1,1)[5];assert(line(chest,"Vieille"),tip(chest))
open();E.navigate(4);E.settings=6;S.Draw();assert(not S.lastDrawError,S.lastDrawError);local rows=S.essentialModel().settings.rows
assert(#rows==3 and #rows[1].options==3 and rows[3].text=="Ignorée, d’après son nom.",rows[3].text)
rows[2].options[3].run();assert(#W.others()==0);S.essentialModel().settings.rows[2].options[1].run();assert(#W.others()==1)
-- Brought back by hand, then left to its name again.
S.essentialModel().settings.rows[3].options[2].run();assert(#W.others()==2);S.essentialModel().settings.rows[3].options[1].run();assert(#W.others()==1)
''',name="others ROGUE")
    vm=session("WARRIOR",60,"arms")
    vm.execute('''
strike,hold={id=3,name="Armes",gear=best("arms",58,1,4)},{id=5,name="Tank",gear=best("tank",50,1,1,true)}
worn=copy(strike.gear);saved({strike,hold});reread();mockDrain(400000)
assert(R.now.key=="arms" and S.engine)
local shield=best("tank",60,1,1,true)[17];assert(line(shield,"Tank") and line(shield,"Tank"):find("Mieux",1,true),#W.others().." "..W.told().." "..tip(shield))
local n=engineCalls;answer(best("tank",60,2,1,true)[5],"Tank");assert(engineCalls==n)
wear(hold);mockDrain(400000);assert(R.now.key=="tank" and S.engine and S.measure=="hold" and line(best("arms",60,2,4)[5],"Armes"),R.now.key)
wear(strike);mockDrain(400000);assert(R.now.key=="arms" and S.engine and not S.measure)
''',name="others WARRIOR 60")
    print("A Rogue without roles, a Warrior of level 60: the same line, and no fight for it OK")

if __name__=='__main__':
    names=[a for a in sys.argv[1:] if a in globals()]
    for test in [globals()[a] for a in names] or (paladin,pieces,names_,kept,banked,quiet,decide,bags,idle,aged,respent,others):test()
    print("Several outfits OK")
