"""The nine classes through the same pages. Warrior, Paladin, Warlock, Priest, Shaman and Druid are compared without a
fight, at levels 1, 12, 27, 45 and 60: the bags, every slot, the places, the road of the talents, a quest, a loot roll,
the card of a level, the points at 60. No fight, no DPS, no blank, no word of another class. The Warrior has fights at
level 60 for two of his roles and the Paladin for one (tests/combat_ui.py): only the others are walked there. The Rogue,
the Hunter and the Mage follow the same way before level 60, where they have no fight either (tests/mage.py at 60). Add
--zip <archive> to test a release, --draw to write the pictures in apercus/.

What a class may wear is checked here by hand, and against the reference in tests/modules.py."""
import sys
import display,leveling,quests,ui

LEVELS=(1,12,27,45,60)
CLASSES={
 # name, roles in order, ranged slot, words that belong to the class alone
 "WARRIOR":("Guerrier",("arms","fury","tank"),"Distance"),
 "PALADIN":("Paladin",("retribution","holy","tank"),"Libram"),
 "WARLOCK":("Démoniste",("affliction","demonology","destruction"),"Baguette"),
 "PRIEST":("Prêtre",("shadow","smite","disc","holy"),"Baguette"),
 "SHAMAN":("Chaman",("elemental","enhancement","restoration"),"Totem"),
 "DRUID":("Druide",("balance","cat","bear","restoration"),"Idole"),
}
# The roles that an engine plays at level 60.
FIGHTS={"WARRIOR":("arms","fury"),"PALADIN":("retribution",)}
HEARD='function heard(text) return said(text)>0 end\n'
CLIENT=leveling.CLIENT+quests.QUEST+HEARD+'''
engineCalls=0
function UnitName()return "Élara" end
-- The number that the game writes on the character sheet, for the way of a character (History.lua).
function GetAverageItemLevel() return mockLevel+2,mockLevel+1,mockLevel+1 end
local run=DeltaSimEngine.Run
DeltaSimEngine.Run=function(...) engineCalls=engineCalls+1;return run(...) end
C_Item.GetItemInfo=function(link)
 local id=tonumber(tostring(link):match("item:(%d+)")) or tonumber(link)
 return "x",link,2,10,DeltaSimLevels[id] or 0,"","",1,"INVTYPE_HAND",0,100
end
-- A believable outfit: for each place, a piece of a known origin, of about this level, that the present role would keep.
-- turn moves the choice down the list. weapon says which hands are wanted.
function pick(slot,level,turn,weapon)
 local db,D,M=DeltaSimCatalog,DeltaSimSources,DeltaSimProfiles
 local list={}
 for id,i in pairs(db.items) do
  local at=math.max(DeltaSimLevels[id] or 0,(i.ilvl or 99)-5)
  if M.fits(i,slot) and D.items[id] and i.q<=(level<60 and 3 or 4) and not i.suffix and i.phase==1 and (i.faction or 1)==1 and at<=level and at>=(level<12 and 0 or level-9)
     and not (level<40 and DeltaSimHeavyArmor[id]==((S.class.key=="WARRIOR" or S.class.key=="PALADIN") and 4 or 3)) and (not weapon or i.hand==weapon) and M.canEquip(worn,slot,id) then
   list[#list+1]={id=id,worth=S.class.ep and S.class.ep.priority({id=id,info=i},slot) or i.ilvl}
  end
 end
 table.sort(list,function(a,b) if a.worth~=b.worth then return a.worth>b.worth end return a.id<b.id end)
 local one=list[math.min(#list,turn or 1)]
 return one and one.id
end
function dress(level)
 worn={}
 local late={[1]=true,[2]=true,[3]=true,[11]=true,[12]=true,[13]=true,[14]=true}
 for _,slot in ipairs(DeltaSimProfiles.slots) do
  if not (level<12 and late[slot]) and (slot~=17 or (DeltaSimCatalog.items[worn[16]] or {}).hand~=4) then worn[slot]=pick(slot,math.max(1,level-3),3) end
 end
 local bag,seen={},{}
 for _,id in pairs(worn) do seen[id]=true end
 for _,q in ipairs({{5,1},{7,1},{10,6},{16,1},{9,2},{6,12},{18,1},{11,2},{13,2},{3,30},{8,1,true}}) do
  local id=pick(q[1],level+(q[3] and level<60 and 3 or 0),q[2])
  if id and not seen[id] then seen[id]=true;bag[#bag+1]=mockItem(id) end
 end
 mockBags[0]=bag
end
-- The talents of a known build of this role, one point a level from the tenth on.
function learn(role,level)
 for _,b in ipairs(S.class.builds) do
  if b.role==role then
   local have={}
   for j,step in ipairs((H.steps(DeltaSimCharacter.ParseTalentString(b.code),{}))) do if j<=level-9 then have[step.talent.key]=step.rank end end
   return DeltaSimCharacter.TalentString(have)
  end
 end
end
function reread() mockEvent("PLAYER_EQUIPMENT_CHANGED");mockDrain(60000);S.read(true);S.auto.collect();mockDrain(100000) end
function begin()
 start();R=S.roles
 for id in pairs(DeltaSimCatalog.items) do assert(type(id)=="number") end
 local role=usual or S.class.first
 if usual then R.choose(usual);mockDrain(60000);engineCalls=0 end
 S.state.talentString=level>=10 and learn(role,level) or nil
 dress(level);reread();open()
end
-- ---- what must never be read by a class that has no engine
local allowed={}
for _,key in ipairs({"role.noFight","plain.fact.limit","plain.essential.levelTip","plain.reason.level","plain.origin.facts","plain.context.score","plain.fight.scoreNote"}) do allowed[#allowed+1]=DeltaSim.texts[key] end
-- A class whose engine waits for level 60, or leaves a role out, says so.
if DeltaSim.class.engine then
 for key,text in pairs(DeltaSim.texts) do if key:find("^later%.") then allowed[#allowed+1]=text end end
 for _,key in ipairs({"role.fightsLater","fact.limit","essential.levelTip","reason.level","reason.levelNext","context.score","context.blockedTip","origin.facts","history.howLevel","road.how","road.later","help.1Low"}) do allowed[#allowed+1]=DeltaSim.texts[key] end
 for _,key in ipairs({"role.noFight","plain.fact.limit","plain.essential.levelTip","plain.reason.level","plain.origin.facts","plain.context.score","plain.fight.scoreNote"}) do
  allowed[#allowed+1]=(DeltaSim.texts[key]:gsub(DeltaSim.texts["role.ofClass"],DeltaSim.texts["role.ofRole"]))
 end
end
local function strip(text)
 text=text:gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
 for _,sentence in ipairs(allowed) do
  local at,to=text:find(sentence,1,true)
  while at do text=text:sub(1,at-1)..text:sub(to+1);at,to=text:find(sentence,1,true) end
 end
 return text
end
-- Not a word of a fight in the sentences written for them, in either language.
for _,texts in pairs(DeltaSim.language.list) do for key,text in pairs(texts) do if key:find("^plain%.") or key:find("^role%.") or key:find("^points%.") then assert(not text:find("DPS"),key) end end end
local banned={"DPS","[Ss]imul","[^%a]EP[^%a]","combats","Voleur","Chasseur","Paladin","pernicieuse","sournoise","Embuscade","Débiter","Estropier","camouflage","points de combo","[Ff]amilier","Vindicte","Précision","dague en main droite","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
-- His own name and the name of a role are not words of another class.
if token=="PALADIN" then for j=#banned,1,-1 do if banned[j]=="Paladin" or banned[j]=="Vindicte" then table.remove(banned,j) end end end
foreign={}
for key,text in pairs(DeltaSim.texts) do
 local other=key:match("^role%.(%u+)%.%w+$") or key:match("^tree%.(%u+)%.%d$")
 if other and other~=token then foreign[text]=other end
end
for key,text in pairs(DeltaSim.texts) do
 local mine=key:match("^role%.(%u+)%.%w+$") or key:match("^tree%.(%u+)%.%d$")
 if mine==token then foreign[text]=nil end
end
function honest(text,where)
 text=" "..strip(tostring(text)).." "
 for _,word in ipairs(banned) do assert(not text:find(word),where..": "..word.." in "..text) end
 -- A key that has no sentence shows itself.
 for word in text:gmatch("[%a%d]+%.[%a%d%.]+") do assert(DeltaSim.texts[word]==nil and not word:find("^%l+%.%l+$"),where..": the key "..word) end
end
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local words=0
 for _,c in ipairs(S.layout()) do
  if c.k=="label" then words=words+1;assert(c.text~="" or c.w,where);honest(c.text,where);assert(not foreign[c.text],where..": "..c.text.." belongs to "..tostring(foreign[c.text])) end
  if c.k=="hit" then honest(c.tip or "",where.." tip");honest(c.nativeTip or "",where.." tip") end
 end
 assert(words>=12,where..": "..words.." words")
 assert(engineCalls==0 or mayFight,where..": a fight")
 for _,q in ipairs({S.goals.error,S.auto.lastError,S.auto.lastTipError,S.bench.error,S.companion.lastError,S.reminders.error,S.questError,S.rollError,S.fight.lastError}) do error(where..": "..tostring(q)) end
end
-- The numbers of a comparison, from the rows of the catalogue alone.
function expected(item,slot)
 local new,old=item.info,DeltaSimCatalog.items[S.live.gear[slot]] or {stats={}}
 local suffix=item.suffix and DeltaSimCatalog.suffixes[item.suffix]
 local function sum(i,sfx,key)
  local v=i.stats[key] or 0
  if sfx then v=v+math.floor((sfx.stats[key] or 0)*i.points/10000+.5)+(sfx.extra[key] or 0) end
  return v
 end
 local out={}
 for _,key in ipairs(R.now.order) do
  if key~="dps" and key~="armorValue" then
   local d=sum(new,suffix,key)-sum(old,nil,key)
   if math.abs(d)>1e-9 then out[key]=d end
  end
 end
 return out
end
'''
def session(token,level,saved=None):
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    vm.execute(CLIENT.replace("local run=DeltaSimEngine.Run","local token=\"%s\"\nlocal run=DeltaSimEngine.Run"%token),name="classes client")
    vm.execute("level=%d"%level)
    return vm
def drawn(vm,name):
    """The window as it stands: nothing out of its box, no click over another."""
    commands=display.checked_layout(vm,name)
    if ui.FONTS:
        quests.bind(vm)
        ui.draw(None,"classe-"+name,strict=True,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)

def walk(token,level):
    """Everything a player of this class opens at this level, role after role."""
    vm=session(token,level)
    name,roles,ranged=CLASSES[token];known=len(roles)
    if level==60:roles=[r for r in roles if r not in FIGHTS.get(token,())]
    if len(roles)<known:vm.execute('usual="%s"'%roles[0])
    vm.execute('''
begin()
assert(S.text("class."..S.class.key)=="%s" and S.live.level==level and S.roles.now and not S.engine and not S.mana and DeltaSimProfiles.slotNames[18]=="%s")
assert(#R.list==%d and #S.loot.bags>=(level<12 and 3 or 8),#S.loot.bags)
'''%(name,ranged,known))
    for role in roles:
        vm.execute('R.choose("%s");mockDrain(100000);assert(R.now.key=="%s" and R.why=="chosen")'%(role,role))
        vm.execute('''
local role=R.now
local points=S.ep~=nil
assert(points==(level==60 and #role.profiles>0) and S.facts.available()==not points)
E.navigate(1);screen("bags")
local v=S.essentialModel()
assert(#v.contexts==#R.list and v.roles and #v.items>=(level<12 and 3 or 8))
for _,c in ipairs(v.contexts) do assert(c.on==(c.label==role.name)) end
for _,e in ipairs(v.items) do
 e.open();mockDrain(60000);screen("bags "..e.name)
 -- What needs no new piece has no item to compare (Tips.lua).
 if e.free then honest(e.name..". "..e.caption..". "..(e.note or ""),e.key) else
 local item,verdict=e.item,V.current(e.item)
 honest(tooltip(e.link),"tooltip "..e.name)
 IsShiftKeyDown=function() return true end;honest(tooltip(e.link),"details "..e.name);IsShiftKeyDown=nil
 for j,row in ipairs(verdict.rows) do
  -- The sentence for the chat says no more than the page.
  local shared=S.share.piece(row,e)
  if shared then honest(shared,"shared "..e.name);assert(#S.share.visible(shared)<=S.share.LIMIT) else assert(V.answer(row)=="none",e.name) end
  local numbers=expected(item,row.slot)
  if row.facts then
   assert(verdict.method=="facts" and not row.delta)
   -- What counts is what the role counts, its numbers are those of the two pieces, and nothing is left out.
   local seen={}
   for _,fact in ipairs(row.facts) do
    -- Two numbers in one: their sum, and both are told.
    if fact.parts then
     local sum=0
     for _,q in ipairs(fact.parts) do sum=sum+q[2];seen[q[1]]=true;if row.slot~=16 then assert(math.abs(q[2]-(numbers[q[1]] or 0))<1e-6,e.name.." "..q[1]) end end
     assert(math.abs(sum-fact.delta)<1e-6 and #fact.parts==2 and fact.parts[1][2]*fact.parts[2][2]<0 and not fact.neutral,e.name)
    elseif fact.delta and fact.key~="dps" and fact.key~="unskilled" and fact.key~="armorValue" then
     seen[fact.key]=true
     -- A two-handed weapon also empties the other hand.
     if row.slot~=16 then assert(math.abs(fact.delta-(numbers[fact.key] or 0))<1e-6,e.name.." "..fact.key) end
     assert((not fact.neutral)==(role.count[fact.key] or false),e.name.." "..fact.key)
    elseif fact.key=="dps" then assert((not fact.neutral)==(R.blow(role,fact.slot) or false),e.name.." dps") end
   end
   if row.slot~=16 then
    -- Two numbers that cancel each other leave nothing to say.
    local pair=role.pair
    if pair and math.abs((numbers[pair[1]] or 0)+(numbers[pair[2]] or 0))<1e-6 then seen[pair[1]],seen[pair[2]]=true,true end
    for key in pairs(numbers) do
     local twin=key=="heal" and "sp" or key=="sp" and "heal"
     assert(seen[key] or not role.count[key] and twin and (role.count[twin] or key=="heal") and seen[twin],e.name.." forgets "..key)
    end
   end
   -- Never more affirmative than the numbers, and an effect nobody counts leaves the question open.
   local up,down=false,false
   for _,fact in ipairs(row.facts) do if fact.delta and not fact.neutral then if fact.delta>0 then up=true else down=true end end end
   local face=V.answer(row)
   if face=="up" then assert(up and not down or row.open=="guard",e.name) elseif face=="down" then assert(down and not up or row.open=="guard",e.name) end
   if R.silent(S.live.gear[row.slot]) and row.slot~=16 then assert(face~="up",e.name.." hides an effect of the worn piece") end
   if R.silent(item.id) then assert(face~="down",e.name.." hides an effect") end
  elseif row.delta then
   assert(points and row.unit=="pts" and not row.margin)
   local weights,sum=R.weights().weights,0
   if row.slot~=16 and row.slot~=17 then
    for key,d in pairs(numbers) do sum=sum+(weights[key] or 0)*d end
    -- Printed armor, and the armor that a ring gives.
    local function armor(id) return (DeltaSimArmor[id] or 0)+((DeltaSimCatalog.items[id] or {stats={}}).stats.armorValue or 0) end
    sum=sum+(weights.armorValue or 0)*(armor(item.id)-armor(S.live.gear[row.slot]))
    assert(math.abs(sum-row.delta)<1e-6,e.name.." "..sum.." "..row.delta)
   end
   local face=V.answer(row)
   if face=="up" then assert(row.delta>=1 and not R.silent(S.live.gear[row.slot]),e.name) elseif face=="down" then assert(row.delta<=-1 and not R.silent(item.id),e.name) end
  else assert(row.error or row.cause or #row.reasons>0,e.name) end
 end
 end
end
-- The page of the role says what counts, and that nothing is simulated.
E.navigate(3);screen("role")
local all={};for _,c in ipairs(S.layout()) do if c.k=="label" then all[#all+1]=c.text end end;all=table.concat(all," ")
assert(all:find("simule pas de combat",1,true) and all:find(role.name,1,true),all)
-- The way of the character: the level of its pieces while it grows, and nothing at level 60, where the way is a DPS.
local way=S.history.kind()
assert(way==(level>=10 and level<60 and "level" or nil) and (S.essentialModel().more~=nil)==(way~=nil))
if way then
 S.history.level();assert(not S.history.lastError and S.state.levels[level],S.history.lastError)
 if level>11 then S.state.levels[level-1]={i=level-1,o=S.state.levels[level].o} end
 E.face("past");screen("way");E.face();S.state.levels[level-1]=nil
end
''',name="walk %s %d %s"%(token,level,role))
        drawn(vm,"%s-%d-role-%s"%(token.lower(),level,role))
        vm.execute('E.navigate(2);mockDrain(100000);screen("places")')
        drawn(vm,"%s-%d-lieux-%s"%(token.lower(),level,role))
        vm.execute('''
local v=S.essentialModel()
assert(G.ready and not G.blocked and (level<12 or #v.map.places>1),"no place for "..R.now.key)
for _,p in ipairs(v.map.places) do
 E.pickPlace(p.key);local now=S.essentialModel().map.selected
 assert(now.key==p.key and now.why~="" and #now.pieces>0)
 for _,o in ipairs(now.pieces) do
  -- An advice raises what the role is there for, whatever it costs elsewhere.
  if o.value.facts then assert(R.useful(o.value.facts,o.slot),o.name) else assert(o.value.delta>=1,o.name) end
 end
end
''',name="places %s %d %s"%(token,level,role))
    # The rest does not depend on the role: the usual one of the class.
    vm.execute('''
if usual then R.choose(usual) else R.choose(nil);mockDrain(100000);assert(R.why==(level<10 and "first" or "talents") and R.now.key==S.class.first,R.why) end
E.navigate(1)
for _,slot in ipairs(DeltaSimProfiles.slots) do E.enter(1);E.pickSlot(slot);mockDrain(60000);screen("slot "..slot) end
E.enter(1)
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- The workshop: only the rooms that answer.
local W=S.workshop
E.navigate(5);local rooms={}
for _,room in ipairs(S.essentialModel().rooms) do rooms[#rooms+1]=room.key;room.run();mockDrain(60000);screen("room "..room.key) end
assert(table.concat(rooms," ")==(S.ep and "pieces talents sets" or "pieces talents"),table.concat(rooms," "))
W.enter("pieces")
for _,slot in ipairs({5,16,18}) do for _,aspect in ipairs({"item","enchant"}) do W.rooms.pieces.pick(slot,aspect);mockDrain(60000);screen("pieces "..slot.." "..aspect) end end
W.rooms.pieces.pick(5,"item")
if W.rooms.pieces.shown and W.rooms.pieces.shown[2] then
 local gear=DeltaSimProfiles.copy(S.live.gear)
 S.Draw();for _,row in ipairs(W.rooms.pieces.shown) do if not row.fixed then W.change(row.apply);break end end
 screen("trial");assert(W.trying() and S.same(S.live.gear,gear));W.reset();assert(not W.trying())
end
if S.ep then
 W.enter("sets");W.rooms.sets.models=true;mockDrain(60000);screen("sets")
 -- The outfit of another player, by points as the rest of the room.
 local other={gear=DeltaSimProfiles.copy(S.live.gear),ench={},suffix={},miss={[1]=true},read=9,bare=1,name="Kaelis",guid="Player-2"}
 other.gear[5]=pick(5,level,1);S.inspect.seen={other};W.rooms.sets.meet(other);mockDrain(60000);screen("outfit of another")
 local row=W.rooms.sets.picked;assert(row.seen==other and row.value and not row.value.margin);honest(S.share.outfit(row) or "","shared outfit")
 S.inspect.seen={};W.rooms.sets.key=nil
end
''',name="rooms %s %d"%(token,level))
    vm.execute("E.navigate(1);S.Draw()");drawn(vm,"%s-%d-sacs"%(token.lower(),level))
    vm.execute("E.pickSlot(5);mockDrain(60000)");drawn(vm,"%s-%d-torse"%(token.lower(),level))
    for i in (2,4):
        vm.execute("E.navigate(4);E.settings=%d"%i);drawn(vm,"%s-%d-reglages-%d"%(token.lower(),level,i))
    small(vm,token,level)
    print("%s level %d: %d roles, bags, tooltips, slots, places, rooms, settings, quest, roll%s, no fight OK"%(token,level,len(roles),"" if level==60 else ", card of the level"))

KNOWN={"ROGUE":"Voleur","HUNTER":"Chasseur","MAGE":"Mage"}
def known(token,level):
    """The classes that have their fights, before the level of the fights. Those that have roles too go through each of them."""
    vm=session(token,level)
    vm.execute('''
-- Their pages speak of fights to come: what they must not hold is a number of one, a role, or a word of another class.
local words={"Guerrier","Démoniste","Prêtre","Chaman","Druide","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local roled=DeltaSim.class.roles~=nil
for _,w in ipairs(roled and {} or {"ton rôle","Je joue en","pas de combat pour"}) do words[#words+1]=w end
for key,name in pairs({ROGUE="Voleur",HUNTER="Chasseur",PALADIN="Paladin"}) do if key~=S_token then words[#words+1]=name end end
if S_token~="ROGUE" then for _,w in ipairs({"pernicieuse","sournoise","Embuscade","Débiter","Estropier","camouflage","points de combo","dague en main droite"}) do words[#words+1]=w end end
function honest(text,where)
 text=" "..tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","").." "
 for _,word in ipairs(words) do assert(not text:find(word),where..": "..word.." in "..text) end
 assert(not text:find("%d%s*DPS"),where..": "..text)
 for word in text:gmatch("[%a%d]+%.[%a%d%.]+") do assert(DeltaSim.texts[word]==nil and not word:find("^%l+%.%l+$"),where..": the key "..word) end
end
-- The name of a tree of the Rogue is also the name of a page.
foreign.Combat=nil
start();R=S.roles
if level>=10 then
 local have={};for j,step in ipairs((H.steps(H.builds()[1].talents,{}))) do if j<=level-9 then have[step.talent.key]=step.rank end end
 S.state.talentString=DeltaSimCharacter.TalentString(have)
end
dress(level);reread();open()
assert(S.text("class."..S.class.key)==S_name and S.live.level==level and S.facts.available())
assert(roled and R.now and #R.list==#S.class.roles and not S.engine and not S.mana and R.fights() or not roled and not R.now and not R.list and S.engine)
for _,role in ipairs(R.list or {{}}) do
if roled then R.choose(role.key);mockDrain(100000);assert(R.now.key==role.key and R.why=="chosen") end
E.navigate(1);screen("bags")
local v=S.essentialModel();assert(#v.items>=(level<12 and 3 or 8) and (roled and #v.contexts==#R.list or not roled and not v.contexts and not v.roles))
for _,e in ipairs(v.items) do
 e.open();mockDrain(60000);screen("bags "..e.name)
 -- What needs no new piece has no item to compare (Tips.lua).
 if e.free then honest(e.name..". "..e.caption..". "..(e.note or ""),e.key) else
 honest(tooltip(e.link),"tooltip "..e.name)
 for _,row in ipairs(V.current(e.item).rows) do assert(row.facts and not row.delta or row.error or row.cause or #row.reasons>0,e.name) end
 end
end
for _,slot in ipairs(DeltaSimProfiles.slots) do E.enter(1);E.pickSlot(slot);mockDrain(60000);screen("slot "..slot) end
E.enter(1)
E.navigate(2);mockDrain(100000);screen("places");assert(G.ready and not G.blocked and (level<12 or #S.essentialModel().map.places>1))
E.navigate(3);screen("fight")
E.navigate(5);for _,room in ipairs(S.essentialModel().rooms) do room.run();mockDrain(60000);screen("room "..room.key) end
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
end
'''.replace("S_token",'"%s"'%token).replace("S_name",'"%s"'%KNOWN[token]),name="known %s %d"%(token,level))
    small(vm,token,level)
    print("%s level %d: bags, tooltips, slots, places, rooms, settings, quest, roll, card of the level, no fight OK"%(token,level))

def small(vm,token,level):
    """The windows that open by themselves: the reward of a quest, a loot roll, the card of a level."""
    vm.execute('''
local list={}
for _,q in ipairs({{10,1},{10,12},{7,2}}) do local id=pick(q[1],level,q[2]);if id then list[#list+1]={id=id} end end
turnIn(list)
if #list>1 then
 honest(texts(),"quest")
 local state=S.quests.state()
 for _,e in ipairs(S.quests.entries) do assert(e.row,"no answer for a reward") end
 if state.pick and (state.status=="best" or state.status=="only") then assert(S.quests.entries[state.pick].direction=="gain") end
end
leave()
''',name="small %s %d"%(token,level))
    if level<60:vm.execute('''
-- One more level: what it brings, for this class.
free=level>=10 and 1 or 0
taught[level+1]={900001};spells[900001]={"Une technique","Rang 2"}
reminding=true
levelUp(level+1);settle()
if shown() then
 local t={}
 for _,c in ipairs(S.reminderLayout(S.reminders.rows)) do if c.k=="label" then t[#t+1]=c.text end;if c.k=="hit" then honest(c.tip or "","card") end end
 honest(table.concat(t,"\\n"),"card")
end
assert(shown() and #S.reminders.lines>0 and engineCalls==0,"no card")
''',name="card %s %d"%(token,level))
    # An open roll keeps its clock running: nothing waits for silence after it.
    vm.execute('''
-- A loot roll. The roll itself belongs to the player.
for _,name in ipairs({"RollOnLoot","ConfirmLootRoll"}) do _G[name]=function() error(name.." called by the addon") end end
local id=pick(5,level,1)
mockStart(1,mockItem(id),40);for i=1,400 do advance() end
local L=S.loot
assert(L.active and S.rollFrame and S.rollFrame:IsShown() and not S.rollError,tostring(S.rollError))
honest(read(S.rollLayout(L.active),S.rollSize[1],S.rollSize[2]),"roll")
assert(engineCalls==0)
''',name="roll %s %d"%(token,level))

def roles():
    """Which role: the choice of the player, else the destination of the talents, else the talents, else the usual one."""
    vm=session("DRUID",45)
    vm.execute('''
start();R=S.roles
assert(R.now.key=="cat" and R.why=="first" and R.now.side=="kill")
local function talents(code) S.state.talentString=code;S.read();return R.now.key.." "..R.why end
-- The tree with the most points. Cat and bear share one: the known build that is closer decides.
assert(talents("5532220115")=="balance talents" and talents("--555")=="restoration talents")
assert(talents("050021-53200032123012125001")=="cat talents",R.now.key)
assert(talents("-50230332123110125511-05")=="bear talents",R.now.key)
-- The destination says how the player wants to play. A choice made afterwards wins, whatever the talents.
for _,b in ipairs(H.builds()) do if b.role=="balance" then H.choose(b) end end
assert(R.now.key=="balance" and R.why=="road" and S.state.road.role=="balance")
R.choose("restoration");assert(R.now.key=="restoration" and R.why=="chosen" and S.state.role=="restoration")
S.read();assert(R.now.key=="restoration")
-- Another destination is a newer choice. One point moved in it is not.
for _,b in ipairs(H.builds()) do if b.role=="cat" then H.choose(b);break end end
assert(R.now.key=="cat" and R.why=="road" and not S.state.role)
R.choose("bear");assert(not H.edit(DeltaSimData.talentTrees[3].talents[3],-1) and R.now.key=="bear" and S.state.road.role=="cat")
R.choose(nil);assert(R.now.key=="cat" and R.why=="road")
H.choose(nil);assert(R.now.key=="bear" and R.why=="talents")
-- A destination that the player typed has no name: its talents speak.
H.choose({name="x",code="--555"});assert(R.now.key=="restoration" and R.why=="road")
H.choose(nil)
-- The commands of the chat.
SlashCmdList.DELTASIM("role chat");assert(R.now.key=="cat" and heard("Ton rôle : Chat."))
SlashCmdList.DELTASIM("role auto");assert(R.now.key=="bear" and not S.state.role)
SlashCmdList.DELTASIM("role");assert(E.page==3 and S.frame:IsShown())
for _,cmd in ipairs({"dps","run","fresh","poison mh ip6"}) do printed={};SlashCmdList.DELTASIM(cmd);assert(heard("Je ne simule pas de combat"),cmd);assert(not S.busy and engineCalls==0) end
printed={};SlashCmdList.DELTASIM("points");assert(heard("Les points arrivent au niveau 60"))
printed={};SlashCmdList.DELTASIM("nimporte");assert(heard("/dsim, sacs"));for _,line in ipairs(printed) do honest(line:gsub("||","/"),"help") end
-- Whatever asks for a fight finds none.
S.simulate(false,true);S.planner.run();S.total();assert(not S.busy and not S.planner.running and engineCalls==0)
assert(not pcall(S.makeSeries,{{}},10))
''',name="roles")
    # The role and the method come back with the saved file, and the last level brings the points.
    vm.execute('R.choose("bear");mockEvent("PLAYER_LOGOUT")')
    saved=vm.eval("serialize(DeltaSimDB)")
    again=session("DRUID",60,saved)
    again.execute('''
start();R=S.roles
assert(R.now.key=="bear" and R.why=="chosen" and S.ep and S.unit=="pts" and not S.facts.available() and S.state.role=="bear")
R.choose("restoration");assert(not S.ep and S.facts.available() and S.unit=="")
R.choose("bear");R.method(true);assert(not S.ep and S.state.plain);printed={};SlashCmdList.DELTASIM("points");assert(S.ep and heard("Comparaison par points.") and not S.state.plain)
SlashCmdList.DELTASIM("stats");assert(not S.ep);R.method(false)
''',name="roles again")
    # The levels: statistics, then points, in the same session.
    up=session("SHAMAN",59)
    up.execute('''
begin();assert(not S.ep and S.facts.available() and R.now.key==S.class.first)
levelUp(60);settle();assert(S.live.level==60 and S.ep and not S.facts.available() and engineCalls==0,tostring(S.ep))
''',name="level 60")
    up=session("WARRIOR",59)
    up.execute('''
-- From level 50 on, the fights of level 60 are played in advance (Companion.lua).
begin();assert(not S.ep and not S.engine and S.facts.available() and R.now.key=="arms" and engineCalls>0)
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
levelUp(60);settle();assert(S.live.level==60 and S.engine=="rage" and S.unit=="DPS" and not S.ep and not S.facts.available(),tostring(S.engine))
assert(S.sheet.engine=="rage" and not next(S.sheet.buffs),"a raid prepared behind the player")
-- Points beside the fights. A Fury Warrior: the weapon in hand chooses the weights, unless the player did.
R.choose("fury");S.toggleMode(true);assert(S.ep and S.unit=="EP")
local function hold(two) worn[16]=pick(16,57,1,two and 4 or 2);worn[17]=not two and pick(17,57,1,2) or nil;reread() end
hold(true);assert(R.weights().key=="fury2h");hold(false);assert(R.weights().key=="fury")
R.choose("tank");E.navigate(3);local v=S.essentialModel();assert(not S.engine and #v.fight.rules==2 and v.fight.rulesTitle);R.choose("fury");S.state.gearProfile="fury2h";assert(R.weights().key=="fury2h" and S.state.gearProfile=="fury2h")
S.state.gearProfile=nil
-- From one weapon in each hand to a single one, the points say that they do not know.
local two=S.loot.parse(mockItem(pick(16,57,2,4)));S.loot.calculate(two,60)
local r=V.current(two).rows[1];assert(r.partial and V.answer(r)=="same" and r.warnings[1]:find("deux mains",1,true),serialize(r.warnings))
''',name="level 60")
    print("Roles: choice, destination, talents, usual one; commands, saved file, level 60, two sets of weights OK")

def rules():
    """What each role reads: school of magic, healing, wand, armor of a tank, unread effects, sets, weapons."""
    vm=session("MAGE",45)
    vm.execute('''
start();R=S.roles
function item(id) local i=S.loot.parse(mockItem(id));assert(i,id);return i end
function row(id,slot) local b=S.loot.baseline();return S.facts.row(b,S.facts.total(b),item(id),slot) end
function fact(r,key,slot) for _,f in ipairs(r.list) do if f.key==key and (not slot or f.slot==slot) then return f end end end
-- One piece for each school: it counts for its own tree and is grey for the others.
local by={}
for id,i in pairs(DeltaSimCatalog.items) do for _,school in ipairs({"arcane","fire","frost"}) do if i.stats[school] and i.kind==5 and not i.effects and not i.suffix then by[school]=by[school] or id end end end
worn={};reread()
for _,role in ipairs(R.list) do
 R.choose(role.key)
 for school,id in pairs(by) do local f=fact(row(id,5),school);assert(f and (not f.neutral)==(school==role.key),school.." "..role.key) end
end
assert(by.fire and by.frost)
-- A wand is a weapon until level 60. A staff never is, and neither its speed nor its type is written.
local wands,staves={},{}
for id,i in pairs(DeltaSimCatalog.items) do
 if i.ranged==5 and not next(i.stats) and not i.effects and i.low then wands[#wands+1]=id end
 if i.wt=="Staff" and not next(i.stats) and not i.effects and i.low then staves[#staves+1]=id end
end
local function blow(id) local i=DeltaSimCatalog.items[id];return (i.low+i.high)/2/i.speed end
table.sort(wands,function(a,b) return blow(a)<blow(b) end);table.sort(staves,function(a,b) return blow(a)<blow(b) end)
worn={[18]=wands[1],[16]=staves[1]};reread()
local r=row(wands[#wands],18);assert(r.direction=="gain" and not fact(r,"dps").neutral and not fact(r,"weaponSpeed"),serialize(r.list))
r=row(staves[#staves],16);assert(r.direction==nil and r.open=="aside" and fact(r,"dps").neutral and not fact(r,"weaponSpeed") and not fact(r,"weaponType"),serialize(r.list))
-- The client says that wands are not learned.
skills={[136]={"Bâtons",100}};mockEvent("PLAYER_ENTERING_WORLD");r=row(wands[#wands],18)
assert(r.open=="untrained" and r.untrained=="Tu n’as pas appris à te servir des baguettes.")
''',name="rules mage")
    vm=session("PRIEST",45)
    vm.execute('''
start();R=S.roles
local function trial(before,after,role)
 R.choose(role)
 local function total(stats) return {stats=stats,weapons={}} end
 local list=S.facts.diff(total(before),total(after))
 local direction,open=S.facts.direction(list)
 return {facts=list,direction=direction,open=open},list
end
local function keys(list) local t={};for _,f in ipairs(list) do t[#t+1]=f.key..(f.neutral and "-" or "") end;return table.concat(t," ") end
-- "+20 to damage and healing" is written once, and only says what the role does.
local v,list=trial({},{heal=20,sp=20},"shadow");assert(keys(list)=="sp" and v.direction=="gain")
v,list=trial({},{heal=20,sp=20},"holy");assert(keys(list)=="heal" and v.direction=="gain")
v,list=trial({},{heal=44},"shadow");assert(keys(list)=="heal-" and v.open=="aside")
v,list=trial({},{sp=12},"holy");assert(keys(list)=="sp-" and v.open=="aside")
v,list=trial({},{str=9,resFire=10},"holy");assert(keys(list)=="str- resFire-" and v.open=="aside")
-- The spells of a Shadow priest take both numbers: only their sum decides, and both are told. Two schools stay apart.
v,list=trial({sp=14},{shadow=21},"shadow");assert(keys(list)=="shadow" and list[1].delta==7 and v.direction=="gain")
assert(S.facts.text(list[1])=="+7 dégâts d’Ombre   (-14 aux sorts, +21 Ombre)",S.facts.text(list[1]))
v,list=trial({shadow=30,int=2},{sp=20,int=9},"shadow");assert(keys(list)=="shadow int" and list[1].delta==-10 and v.open=="mixed")
v,list=trial({sp=14},{shadow=14},"shadow");assert(#list==0 and v.direction=="equal")
v,list=trial({},{sp=14,shadow=6},"shadow");assert(keys(list)=="sp shadow" and v.direction=="gain")
v,list=trial({sp=14},{shadow=21},"smite");assert(keys(list)=="sp shadow" and v.open=="mixed")
-- A healer heals, then holds.
v=trial({sta=10},{heal=20},"holy");assert(v.open=="mixed" and V.sides(v)=="Mieux pour soigner, moins bien pour tenir")
v=trial({heal=20},{sta=10},"disc");assert(V.sides(v)=="Mieux pour tenir, moins bien pour soigner")
v=trial({sta=10},{sp=20},"shadow");assert(V.sides(v)=="Mieux pour tuer, moins bien pour tenir")
v=trial({spi=10},{int=20},"holy");assert(v.open=="mixed" and V.sides(v)==nil and V.answer(v)=="same")
local parts=S.path.parted(trial({sta=10,str=3},{heal=20,mp5=2},"holy"))
local t={};for _,g in ipairs(parts) do t[#t+1]=S.path.word(g.name)..":"..keys(g.facts) end
assert(table.concat(t," ")=="Pour soigner:heal Pour tenir:sta Pour la mana:mp5 Le reste:str-",table.concat(t," "))
-- Two rewards for one place, one heals better, the other holds longer: the cards say it in the words of a healer.
local function offer(role,...)
 local entries={}
 for j,stats in ipairs({...}) do local v,list=trial({},stats,role);entries[j]={kind="read",slot=5,list=list,direction=v.direction,open=v.open} end
 return S.quests.decide(entries),entries
end
local out=offer("holy",{heal=20,str=2},{sta=12,str=9});assert(out.status=="several" and out.sides and out.sides[1]=="heal" and out.sides[2]=="hold",serialize(out))
out=offer("shadow",{sta=12},{sp=20});assert(out.sides[1]=="hold" and out.sides[2]=="kill")
assert(S.text("quest.side.heal")==", pour soigner")
out=offer("shadow",{sp=20},{shadow=21});assert(out.status=="best" and out.pick==2)
-- Nothing but unread effects: something to check, and no price to sell by.
local _,entries=offer("holy",{},{});for _,e in ipairs(entries) do e.direction,e.open,e.price=nil,"effect",100 end
out=S.quests.decide(entries);assert(out.status=="trade" and out.check and not out.sell)
entries[1].open="mixed";out=S.quests.decide(entries);assert(out.status=="trade" and not out.check)
''',name="rules priest")
    vm=session("DRUID",45)
    vm.execute('''
start();R=S.roles;R.choose("bear")
function item(id) local i=S.loot.parse(mockItem(id));assert(i,id);return i end
function row(id,slot) local b=S.loot.baseline();return S.facts.row(b,S.facts.total(b),item(id),slot) end
function fact(r,key) for _,f in ipairs(r.list) do if f.key==key then return f end end end
-- Armor counts for a bear from a twentieth of the piece on, and never for a cat.
local plain={}
for id,i in pairs(DeltaSimCatalog.items) do if i.kind==5 and not next(i.stats) and not i.effects and not i.suffix and not i.set and DeltaSimArmor[id] then plain[#plain+1]=id end end
table.sort(plain,function(a,b) if DeltaSimArmor[a]~=DeltaSimArmor[b] then return DeltaSimArmor[a]<DeltaSimArmor[b] end return a<b end)
worn={[5]=plain[1]};reread()
local r=row(plain[#plain],5);assert(not fact(r,"armorValue").neutral and r.direction=="gain" and r.open==nil)
for j=2,#plain do if DeltaSimArmor[plain[j]]>DeltaSimArmor[plain[1]] and DeltaSimArmor[plain[j]]-DeltaSimArmor[plain[1]]<.05*DeltaSimArmor[plain[j]] then assert(fact(row(plain[j],5),"armorValue").neutral);break end end
R.choose("cat");r=row(plain[#plain],5);assert(fact(r,"armorValue").neutral and r.open=="guard")
-- The attack power of a form and the other one strike with the same paw.
local list=S.facts.diff({stats={ap=12},weapons={}},{stats={feral=30},weapons={}});assert(#list==1 and list[1].key=="feral" and list[1].delta==18 and #list[1].parts==2)
R.choose("balance");list=S.facts.diff({stats={ap=12},weapons={}},{stats={feral=30},weapons={}});assert(#list==2 and list[1].neutral and list[2].neutral)
R.choose("cat")
-- Claws have no type: a staff and a mace are compared by their blows alone.
local arms={}
for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and not next(i.stats) and not i.effects and i.low then arms[i.wt]=arms[i.wt] or id end end
worn={[16]=arms.Staff};reread();r=row(arms.Mace,16);assert(not fact(r,"weaponType") and not fact(r,"weaponSpeed") and r.direction and fact(r,"dps"))
-- An idol only has an effect, that nobody counts.
for id,i in pairs(DeltaSimCatalog.items) do if i.ranged==6 then assert(row(id,18).open=="effect" and R.silent(id),i.name);break end end
''',name="rules druid")
    vm=session("WARRIOR",45)
    vm.execute('''
start();R=S.roles
function item(id) local i=S.loot.parse(mockItem(id));assert(i,id);return i end
function row(id,slot) local b=S.loot.baseline();return S.facts.row(b,S.facts.total(b),item(id),slot) end
-- An effect can only help its owner: it leaves an answer that goes its way, and opens the others.
local db=DeltaSimCatalog
local ring,better,worse=901,902,903
for id,q in pairs({[ring]={str=5},[better]={str=9},[worse]={str=2}}) do db.items[id]={name="Ring "..id,kind=11,stats=q,ilvl=40,q=2,phase=1} end
worn={[11]=ring};reread()
assert(row(better,11).direction=="gain" and row(worse,11).direction=="loss")
db.items[better].effects=true;local r=row(better,11);assert(r.direction=="gain" and r.least and r.beyond=="Un effet de cette pièce n’est pas compté")
db.items[worse].effects=true;r=row(worse,11);assert(r.direction==nil and r.open=="effect" and not r.least)
db.items[better].effects,db.items[worse].effects=nil,nil;db.items[ring].effects=true
r=row(better,11);assert(r.direction==nil and r.open=="effect" and r.beyond=="Un effet de ta pièce n’est pas compté");assert(row(worse,11).direction=="loss" and row(worse,11).least)
-- A resistance to fire in one zone, told by the places, is not such an effect. A skill is one.
db.items[ring].stated=true;assert(row(better,11).direction=="gain");db.items[ring].skills={[1]=5};assert(row(better,11).open=="effect")
db.items[ring].effects,db.items[ring].stated,db.items[ring].skills=nil,nil,nil
-- The bonus of a set is one too, at the number of pieces the reference gives.
db.items[ring].set,db.setSteps[1]=1,{2};db.items[904]={name="Other",kind=12,stats={},ilvl=40,q=2,phase=1,set=1}
worn[13]=904;reread();r=row(better,11);assert(r.open=="effect" and r.setChanges and r.setChanges[1]:find("bonus à 2 pièces perdu",1,true),serialize(r))
db.items[ring].set=nil
-- Plate asks to be worn once, or the word of the client.
local plate;for id,i in pairs(db.items) do if DeltaSimHeavyArmor[id]==4 and i.kind==5 and (DeltaSimLevels[id] or 99)<=45 then plate=id;break end end
worn={};reread();cannot[plate]=true;assert(row(plate,5).armor==4 and row(plate,5).open=="armor");cannot[plate]=nil;assert(row(plate,5).armor==nil)
-- Two weapons ask for Dual Wield. A bow only calls the enemy.
canDual=false;assert(row(pick(17,42,1,2),17).code=="dual");canDual=true
local bow=pick(18,42,1);local dps;for _,f in ipairs(row(bow,18).list) do if f.key=="dps" then dps=f end end;assert(dps and dps.neutral)
''',name="rules warrior")
    print("Rules: schools, wand, healing once, sides, armor of a tank, claws, effects, sets, plate, two weapons OK")

def proficiencies():
    """What each class can hold, as the character creation of the game would say it."""
    able={ # weapon types: with one hand, with two hands, then the ranged types, the heaviest armor, two weapons
     "WARRIOR":("Axe Dagger Fist Mace Sword","Axe Mace Polearm Staff Sword","1 2 3 4",4,True,"Shield OffHand"),
     "MAGE":("Dagger Sword","Staff","5",None,False,"OffHand"),"WARLOCK":("Dagger Sword","Staff","5",None,False,"OffHand"),
     "PRIEST":("Dagger Mace","Staff","5",None,False,"OffHand"),
     "PALADIN":("Axe Mace Sword","Axe Mace Polearm Sword","7",4,False,"Shield OffHand"),
     "SHAMAN":("Axe Dagger Fist Mace","Axe Mace Staff","8",3,False,"Shield OffHand"),
     "DRUID":("Dagger Fist Mace","Mace Polearm Staff","6",None,False,"OffHand"),
    }
    for token,(single,double,ranged,heavy,dual,other) in able.items():
        vm=session(token,45)
        vm.execute('''
start()
local single,double,ranged,other,heavy,second={},{},{},{},0,false
for id,i in pairs(DeltaSimCatalog.items) do
 if i.kind==13 then
  if i.wt=="Shield" or i.wt=="OffHand" then other[i.wt]=true elseif i.hand==4 then double[i.wt]=true else single[i.wt]=true end
  if i.hand==3 and i.low then second=true end
 elseif i.kind==14 then ranged[tostring(i.ranged)]=true end
 heavy=math.max(heavy,DeltaSimHeavyArmor[id] or 0)
end
local function words(t) local l={};for k in pairs(t) do l[#l+1]=k end;table.sort(l);return table.concat(l," ") end
local function sorted(text) local t={};for w in text:gmatch("%%S+") do t[w]=true end;return words(t) end
assert(words(single)==sorted("%s"),words(single));assert(words(double)==sorted("%s"),words(double));assert(words(ranged)==sorted("%s"),words(ranged))
assert(words(other)==sorted("%s"),words(other))
assert(heavy==%d and second==%s and (S.class.dual or false)==%s,heavy)
'''%(single,double,ranged,other,heavy or 0,str(dual).lower(),str(dual).lower()),name="proficiencies "+token)
    print("Proficiencies of the seven classes: weapons, hands, ranged slot, heaviest armor, two weapons OK")

def talents():
    """The road of the talents with the known builds: legal steps, role that follows, trees with the names of the class."""
    for token in CLASSES:
        vm=session(token,27)
        vm.execute('''
begin()
local list=H.builds();assert(#list>=3 and S.text("tree."..S.class.key..".3")~="tree."..S.class.key..".3")
local seen={}
for _,b in ipairs(list) do
 assert(not b.name:find("%.") and not seen[b.name] and DeltaSimProfiles.points(b.talents)==51,b.name.." "..DeltaSimProfiles.points(b.talents));seen[b.name]=true
 H.choose(b);assert(R.now.key==b.role and R.why=="road",b.name)
 local road=H.road();assert(road and road.target.name==b.name)
 local steps=H.steps(b.talents,{});assert(#steps==51 and steps[51])
 local now={};for _,s in ipairs(steps) do now[s.talent.key]=s.rank;assert(DeltaSimProfiles.validTalents(now),b.name) end
 E.lab("talents");screen("road "..b.name);S.workshop.rooms.talents.view="list";screen("destinations");S.workshop.rooms.talents.view="trees"
end
''',name="talents "+token)
        drawn(vm,"%s-27-talents"%token.lower())
    print("Talents: every known build of these classes is legal, reached point by point, and gives its role OK")

def both():
    """The Paladin has an engine for one of his three roles: fights at level 60 for Retribution, statistics for the two others,
    points that no longer hide a statistic, and files from before his roles."""
    def session(level,saved=None):
        vm=display.session("PALADIN",first=saved is None,level=level,saved=saved)
        vm.execute(leveling.CLIENT+quests.QUEST+HEARD,name="classes client");vm.execute("level=%d;R=DeltaSim.roles"%level)
        vm.execute('''
function all() S.Draw();assert(not S.lastDrawError,S.lastDrawError);local t={};for _,c in ipairs(S.layout()) do t[#t+1]=c.text or "";t[#t+1]=c.tip or "" end;return table.concat(t," ") end
function bar() local t={};for _,c in ipairs(S.essentialModel().contexts or {}) do t[#t+1]=(c.on and "*" or "")..c.label end;return table.concat(t," ") end
function gear(at)
 local db,M=DeltaSimCatalog,DeltaSimProfiles
 worn={};mockBags[0]={}
 for _,slot in ipairs(M.slots) do
  local list={}
  for id,i in pairs(db.items) do if slot~=17 and M.fits(i,slot) and not i.suffix and i.phase==1 and not i.faction and (DeltaSimLevels[id] or 60)<=at and (DeltaSimLevels[id] or 60)>=at-12 and (at>=40 or DeltaSimHeavyArmor[id]~=4) and (slot~=16 or i.hand==4) then list[#list+1]=id end end
  table.sort(list);worn[slot]=list[1]
  for j=2,#list,math.max(1,math.floor(#list/2)) do if #mockBags[0]<12 then table.insert(mockBags[0],mockItem(list[j])) end end
 end
end
function reread() mockEvent("PLAYER_EQUIPMENT_CHANGED");mockDrain(60000);S.read(true);S.auto.collect();mockDrain(100000) end
-- So many points of a known build, one after the other.
function points(build,n)
 local have={}
 for j,step in ipairs((H.steps(DeltaSimCharacter.ParseTalentString(S.class.builds[build].code),{}))) do if j<=n then have[step.talent.key]=step.rank end end
 return DeltaSimCharacter.TalentString(have)
end
''',name="both client")
        return vm
    # Level 39, most points in the Holy tree: he heals, until he says that he fights.
    young=session(39)
    young.execute('''
start();R=S.roles;gear(37);S.state.talentString=points(4,30);reread();open()
assert(R.now.key=="holy" and R.why=="talents" and not S.engine and S.facts.available())
E.navigate(1);assert(bar()=="Vindicte *Sacré Protection",bar())
press("Vindicte");assert(R.now.key=="retribution" and R.why=="chosen" and S.state.role=="retribution" and bar()=="*Vindicte Sacré Protection",bar())
press("Protection");assert(R.now.key=="tank" and bar()=="Vindicte Sacré *Protection")
E.navigate(4);E.settings=2;S.Draw();press("Auto");assert(R.now.key=="holy" and not S.state.role and R.why=="talents")
SlashCmdList.DELTASIM("role vindicte");assert(R.now.key=="retribution" and heard("Ton rôle : Vindicte."));SlashCmdList.DELTASIM("role auto");assert(R.now.key=="holy")
-- What he learns decides, and before the tenth level nothing does.
S.state.talentString=points(5,30);S.read();assert(R.now.key=="tank" and R.why=="talents")
S.state.talentString=points(1,30);S.read();assert(R.now.key=="retribution" and R.why=="talents")
S.state.talentString=points(3,51);S.read();assert(R.now.key=="retribution","Holy Shock is a way to fight")
S.state.talentString=nil;S.read();assert(R.now.key=="retribution" and R.why=="first")
-- The road says it too.
for name,role in pairs({["Vindicte"]="retribution",["Vindicte, Horion sacré"]="retribution",["Sacré"]="holy",["Protection"]="tank"}) do
 local found;for _,b in ipairs(H.builds()) do if b.name==name then found=b end end
 assert(found and found.role==role,name);H.choose(found);assert(R.now.key==role and R.why=="road",name)
end
assert(#H.builds()==4 and #H.builds(true)==2)
-- What each role is said to look at: words that a player knows, each once.
local seen={}
for _,role in ipairs(R.list) do
 R.choose(role.key);E.navigate(3);S.Draw()
 local k=S.essentialModel().fight.known
 local text="";for _,g in ipairs(k.groups) do text=text..g.word..": "..g.text.."\\n" end
 seen[role.key]=text;assert(not text:find("%%",1,true),text)
end
assert(seen.holy:find("Pour soigner: Soins, Intelligence, critique, hâte",1,true) and seen.holy:find("Pour tuer: Dégâts des sorts, dégâts du Sacré",1,true) and seen.holy:find("mana / 5 s",1,true),seen.holy)
assert(seen.tank:find("Pour tenir: Endurance, armure, défense, esquive, parade, blocage",1,true) and seen.tank:find("dégâts des sorts",1,true),seen.tank)
assert(seen.retribution:find("Pour tuer: Dégâts de l’arme, Force, Agilité, puissance d’attaque, dégâts des sorts, dégâts du Sacré",1,true),seen.retribution)
-- A shield is no wrong piece for who holds a two-hander: it says what stands in its way.
R.choose("tank");assert(DeltaSimCatalog.items[S.live.gear[16]].hand==4 and not S.live.gear[17])
local shield=S.loot.parse(mockItem(7726));S.loot.calculate(shield,60);local v=S.verdict.current(shield)
assert(v.cause=="hands" and v.status=="unusable" and S.verdict.label(v)=="Mains déjà prises" and v.reasons[1]=="Remplace d’abord l’arme à deux mains.",S.verdict.label(v))
''',name="both, level 39")
    low=session(52)
    low.execute('''
start();R=S.roles;gear(50);S.state.talentString=S.class.builds[1].code;reread()
assert(R.now.key=="retribution" and R.why=="talents" and R.fights() and not S.engine and not S.mana and S.facts.available() and S.unit=="",R.why)
E.navigate(3);local text=all()
assert(text:find("Avant le niveau 60, je ne simule pas de combat",1,true) and text:find("Au niveau 60, je simule tes combats",1,true) and not text:find("pour ta classe",1,true),text)
assert(#S.essentialModel().contexts==3)
-- The answer for later: only for the role that will have its fights.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
H.choose(H.builds()[1]);settle();assert(R.why=="road" and H.applies() and H.now and H.now.ref and not H.now.ref.error,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60")
H.choose(nil)
for _,name in ipairs({"holy","tank"}) do
 R.choose(name);assert(not H.applies() and not R.fights())
 for _,item in ipairs(S.loot.bags) do assert(not S.verdict.current(item).ahead,"level 60 for a role without fights") end
 E.navigate(3);text=all();assert(text:find("Je ne simule pas de combat pour ce rôle",1,true) and text:find("WoWSims ne donne pas de poids pour ce rôle : au niveau 60 aussi",1,true) and not text:find("pour ta classe",1,true),text)
 assert(S.text("fact.limit")=="DeltaSim compare les statistiques. Il ne simule pas de combat pour ce rôle.",S.text("fact.limit"))
end
R.choose(nil);assert(S.text("fact.limit")==S.texts["fact.limit"])
-- The last level: the fights begin with the sheet he had. No raid is prepared behind his back (tests/progression.py).
local held=S.sheet.gear[16];assert(held and not next(S.sheet.buffs))
levelUp(60);settle()
assert(S.engine=="mana" and S.mana and S.unit=="DPS" and not S.facts.available() and S.sheet.engine=="mana" and S.sheet.options.style~=nil and not S.profile().error,tostring(S.engine))
assert(S.sheet.gear[16]==held and not S.sheet.autoRaid and not next(S.sheet.buffs) and not next(S.sheet.consumes))
''',name="both, before 60")
    vm=session(60)
    vm.execute('''
start();R=S.roles;gear(60);S.state.talentString=S.class.builds[1].code;reread();open()
assert(S.engine=="mana" and S.mana==S.class.combat and S.unit=="DPS" and not S.ep and R.now.key=="retribution")
assert(S.text("fact.limit")==S.texts["fact.limit"] and S.text("tab.fight")==S.texts["tab.fight"])
E.navigate(1);local text=all();assert(text:find("DPS",1,true) and bar()=="Solo Donjon *Raid" and not S.essentialModel().roles,bar())
local function answered() for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then return row end end end end
assert(answered() and answered().unit=="DPS")
S.simulate(false,true,true);mockDrain(100000);assert(S.results and S.results.dps>50)
-- The role stands in the bar beside the fights, one click away from the others: they are in the settings, above the fight.
S.Draw();press("Vindicte");assert(E.page==4 and E.settings==2);local rows=S.essentialModel().settings.rows
assert(rows[1].key=="role" and rows[2].key=="context" and #rows[1].options==4 and rows[1].options[1].on)
-- A role that the engine leaves out: its statistics, its page, no DPS anywhere.
for k,name in ipairs({"holy","tank"}) do
 S.essentialModel().settings.rows[1].options[2+k].run();mockDrain(100000)
 assert(R.now.key==name and not S.engine and not S.mana and S.facts.available() and S.unit=="" and not S.sheet.engine and not S.sheet.autoRaid and not S.results)
 for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do assert(not row.margin and not row.delta) end end
 for page=1,5 do E.navigate(page);mockDrain(60000);text=all();assert(not text:find("DPS",1,true),page.." "..text) end
 E.navigate(3);text=all();assert(not text:find("DPS",1,true) and text:find("pour ce rôle",1,true))
 assert(bar()==(name=="holy" and "Vindicte *Sacré Protection" or "Vindicte Sacré *Protection"),bar())
 E.navigate(4);E.settings=4;assert(#S.essentialModel().settings.rows==1,"no method to choose")
 S.simulate(false,true,true);assert(not S.busy);S.toggleMode(true);assert(not S.ep)
 printed={};SlashCmdList.DELTASIM("dps");assert(heard("pour ce rôle"));printed={};SlashCmdList.DELTASIM("points");assert(heard("WoWSims ne donne pas de poids pour ce rôle"))
 E.navigate(4);E.settings=2
end
-- Back in one click of the bar, from the page of a slot: what it offered to a tank leaves with him.
E.enter(1);E.pickSlot(5);S.Draw();mockDrain(100000);assert(S.goals.facts and #S.goals.list(5)>0 and S.essentialModel().chart.facts)
press("Vindicte");assert(not S.lastDrawError and #S.goals.list(5)==0 and not S.essentialModel().chart.facts,S.lastDrawError);mockDrain(100000)
assert(S.engine=="mana" and S.sheet.autoRaid and S.unit=="DPS" and answered())
-- Other talents learned while that page is open: the same, without a word from the player.
R.choose(nil);local code=S.state.talentString;S.state.talentString=S.class.builds[5].code;S.read();S.Draw();mockDrain(100000);S.Draw()
assert(R.now.key=="tank" and #S.goals.list(5)>0 and S.essentialModel().chart.facts and not S.lastDrawError)
S.state.talentString=code;S.read();S.Draw();assert(R.now.key=="retribution" and S.engine=="mana" and S.sheet.autoRaid and not S.lastDrawError,S.lastDrawError);mockDrain(100000)
-- With the points of its own weights beside the fights, the bar holds the roles again.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.state.useEP and #S.fight.model().contexts==2 and bar()=="*Vindicte Sacré Protection",bar())
-- A percentage is worth its rating, shared between the blows and the spells. The list of what pays most tells the rating alone.
local w=R.weights().weights;assert(w.hr==7.76 and math.abs(w.hit+w.sh-77.6)<1e-9 and w.holyHit==5.1 and w.rhit==2.5)
for _,row in ipairs(S.fight.model().weights.rows) do assert(not row.name:find("%%"),row.name) end
E.navigate(3);text=all();assert(text:find("Tout dans l’arbre Vindicte.",1,true) and text:find("Avec le talent Horion sacré.",1,true));press("Horion");assert(R.weights().key=="HolyShock" and S.state.gearProfile=="HolyShock")
E.enter(1);E.pickSlot(5);assert(all():find("Plus haut : plus de points",1,true))
S.toggleMode(false);assert(not S.ep and S.unit=="DPS")
SlashCmdList.DELTASIM("role");assert(E.page==4 and E.settings==2)
SlashCmdList.DELTASIM("role protection");mockEvent("PLAYER_LOGOUT")
''',name="both, at 60")
    again=session(60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('''
start();R=S.roles;assert(R.now.key=="tank" and R.why=="chosen" and not S.engine and S.facts.available())
S.roles.choose(nil);mockDrain(60000);assert(S.engine=="mana" and S.unit=="DPS")
''',name="both, next session")
    print("Paladin: role by his talents, his choice from the bar, the settings and the chat, fights for one role, statistics for two and before 60, points OK")

# What a client may answer to a text of code: no such function, an error, nothing, or a text that does not run.
REFUSALS={"missing":"loadstring=nil","forbidden":"loadstring=function() error('forbidden') end","empty":"loadstring=function() return nil,'refused' end",
 "broken":"local real=loadstring;loadstring=function() return real('error(\\'x\\')') end"}
def refused():
    """The pieces are texts that the addon compiles (Armory.lua). A client that would refuse them gets one sentence, never a Lua error."""
    vm=session("MAGE",27);vm.execute('begin();S.roles.choose("fire");mockEvent("PLAYER_LOGOUT")')
    saved=vm.eval("serialize(DeltaSimDB)")
    for token in (*KNOWN,*CLASSES):
        for name,code in REFUSALS.items():
            vm=display.session(token,first=True,level=27,saved=saved,after={"Classes.lua":code})
            vm.execute(quests.QUEST+'''
engineCalls=0;local run=DeltaSimEngine.Run;DeltaSimEngine.Run=function(...) engineCalls=engineCalls+1;return run(...) end
local kept=serialize(DeltaSimDB.characters)
mockBags[0]={mockItem(17068),mockItem(118),mockItem(720)};printed={}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain(1000)
local S=DeltaSim
assert(#printed==1 and printed[1]:find("Le jeu refuse d’ouvrir la liste d’objets de DeltaSim",1,true),table.concat(printed," | "))
assert(not S.class and not S.supported() and not S.live and not next(DeltaSimCatalog.items) and DeltaSimGear==nil)
-- The game goes on: every event that the addon listens to, a tooltip, a roll, a reward, the menu.
for _,e in ipairs({"BAG_UPDATE_DELAYED","BAG_NEW_ITEMS_UPDATED","PLAYER_EQUIPMENT_CHANGED","PLAYER_TALENT_UPDATE","TRAIT_CONFIG_UPDATED","TRAIT_CONFIG_LIST_UPDATED","UNIT_INVENTORY_CHANGED","ITEM_DATA_LOAD_RESULT",
 "BANKFRAME_OPENED","BANK_TABS_CHANGED","PLAYER_ACCOUNT_BANK_TAB_SLOTS_CHANGED","BANKFRAME_CLOSED","LOOT_READY","LOOT_OPENED","GET_ITEM_INFO_RECEIVED","SKILL_LINES_CHANGED","MODIFIER_STATE_CHANGED",
 "PLAYER_REGEN_DISABLED","UNIT_SPELLCAST_SUCCEEDED","ENCOUNTER_START","ENCOUNTER_END","PLAYER_REGEN_ENABLED","DAMAGE_METER_RESET","ZONE_CHANGED_NEW_AREA","PLAYER_TARGET_CHANGED","PLAYER_ENTERING_WORLD",
 "QUEST_GREETING","QUEST_DETAIL","QUEST_PROGRESS","QUEST_COMPLETE","QUEST_ITEM_UPDATE","QUEST_DATA_LOAD_RESULT","QUEST_FINISHED","QUEST_TURNED_IN"}) do mockEvent(e,1,1) end
mockLevel=28;mockEvent("PLAYER_LEVEL_UP",28)
GameTooltip:hover(mockItem(17068));GameTooltip:Hide()
mockStart(1,mockItem(17068),40);for i=1,30 do advance() end;mockEnd(1)
local tip=GameTooltip;GameTooltip=setmetatable({},{__index=function() return function() end end})
DeltaSim_OnAddonMenuEnter(nil,{});DeltaSim_OnAddonMenuLeave();GameTooltip=tip
assert(#printed==1,"told more than once")
-- Asked, from the menu or from the chat, it says the same thing again. Nothing is drawn and nothing is written.
for _,button in ipairs({"LeftButton","RightButton"}) do printed={};DeltaSim_OnAddonMenu(nil,button);assert(#printed==1 and printed[1]:find("Le jeu refuse",1,true)) end
for _,word in ipairs({"","sacs","role","points","run","atelier"}) do
 printed={};SlashCmdList.DELTASIM(word)
 for _,line in ipairs(printed) do assert(line:find("Le jeu refuse",1,true),word..": "..line) end
 assert(#printed>=1,word)
end
mockEvent("PLAYER_LOGOUT")
assert(not S.frame and engineCalls==0 and serialize(DeltaSimDB.characters)==kept)
''',name="refused %s %s"%(token,name))
    # One group of texts only, the one of the levels before 60: the pieces of the catalogue still answer.
    vm=session("MAGE",27)
    vm.execute('''
local n=0;for _ in pairs(DeltaSimCatalog.items) do n=n+1 end
loadstring=nil;DeltaSimArmory.extend();local m=0;for _ in pairs(DeltaSimCatalog.items) do m=m+1 end
assert(n==m and n>2000 and not DeltaSimArmory.refused);start();dress(27);reread();assert(S.live and #S.loot.bags>0)
''',name="refused late")
    print("Pieces refused by the client: one sentence for the nine classes, no Lua error, the saved file untouched OK")

if __name__=="__main__":
    jobs=[(n,()) for n in ("roles","rules","proficiencies","talents","both","refused")]+[("walk",(token,level)) for level in LEVELS for token in CLASSES]+[("known",(token,level)) for level in LEVELS[:-1] for token in KNOWN]
    wanted=[a for a in sys.argv[1:] if not a.startswith('-') and not a.endswith('.zip')]
    if wanted:jobs=[j for j in jobs if j[0] in wanted or any(str(a) in wanted for a in j[1])]
    import parallel
    parallel.run("classes",jobs)
    print("The nine classes OK")
