"""The nine classes through the same pages. Warrior, Paladin, Warlock, Priest, Shaman and Druid are compared without a
fight, at levels 1, 12, 27, 45 and 60: the bags, every slot, the places, the road of the talents, a quest, a loot roll,
the card of a level, the points at 60. No fight, no DPS, no blank, no word of another class. The Warrior has fights at
level 60 for two of his roles, the Paladin (tests/combat_ui.py, tests/heals.py), the Priest (tests/priest.py), the Shaman (tests/shaman.py)
and the Druid (tests/druid.py) for one: only the others are walked there. The three roles of the Warlock fight: he is walked
before level 60 only (tests/warlock.py at 60). The Rogue, the Hunter and the Mage follow the same way before level 60, where
they have no fight either (tests/mage.py at 60). Add --zip <archive> to test a release, --draw to write the pictures in
apercus/.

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
FIGHTS={"WARRIOR":CLASSES["WARRIOR"][1],"PALADIN":CLASSES["PALADIN"][1],"PRIEST":CLASSES["PRIEST"][1],"SHAMAN":("elemental","enhancement"),"DRUID":("balance","cat","bear"),"WARLOCK":CLASSES["WARLOCK"][1]}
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
 for _,key in ipairs({"role.fightsLater","fact.limit","essential.levelTip","reason.level","reason.levelNext","context.score","context.blockedTip","origin.facts","history.howLevel","road.how","road.later","help.1Low",
  -- The beta that a class offers at the level of the character (tests/beta.py).
  "beta.try","beta.tryTip","beta.offer","beta.hint","set.beta","set.betaText"}) do allowed[#allowed+1]=DeltaSim.texts[key] end
 for _,first in ipairs({10,20}) do allowed[#allowed+1]=DeltaSim.texts["beta.soon"]:format(first) end
 for _,key in ipairs({"role.noFight","plain.fact.limit","plain.essential.levelTip","plain.reason.level","plain.origin.facts","plain.context.score","plain.fight.scoreNote"}) do
  allowed[#allowed+1]=(DeltaSim.texts[key]:gsub(DeltaSim.texts["role.ofClass"],DeltaSim.texts["role.ofRole"]))
 end
end
-- The real fights are open to every role: their door, on the page of the role. Last, because longer sentences name it too.
for _,key in ipairs({"real.view.low","real.view.real"}) do allowed[#allowed+1]=DeltaSim.texts[key] end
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
 -- What the two outfits get from their sets, counted here piece by piece.
 local gained={}
 for way,id in pairs({[1]=item.id,[-1]=S.live.gear[slot] or 0}) do
  local set=(DeltaSimCatalog.items[id] or {}).set
  local other=(DeltaSimCatalog.items[way==1 and S.live.gear[slot] or item.id] or {}).set
  if set and set~=other then
   local n=way==1 and 1 or 0
   for s,worn in pairs(S.live.gear) do if s~=slot and (DeltaSimCatalog.items[worn] or {}).set==set or s==slot and way==-1 then n=n+1 end end
   for key,v in pairs((DeltaSimCatalog.setGives[set] or {})[n] or {}) do gained[key]=(gained[key] or 0)+way*v end
  end
 end
 local out={}
 for _,key in ipairs(R.now.order) do
  if key~="dps" and key~="armorValue" then
   local d=sum(new,suffix,key)-sum(old,nil,key)+(gained[key] or 0)
   if math.abs(d)>1e-9 then out[key]=d end
  end
 end
 return out
end
'''
def session(token,level,saved=None,after=None):
    vm=display.session(token,first=saved is None,level=level,saved=saved,after=after)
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
    -- Two numbers in one, three with a form: their sum, a point of Strength being two of attack power, and all are told.
    if fact.parts then
     local sum,most,least=0,0,0
     for _,q in ipairs(fact.parts) do
      sum=sum+q[2]*(q[1]=="str" and 2 or 1);most,least=math.max(most,q[2]),math.min(least,q[2]);seen[q[1]]=true
      if row.slot~=16 then assert(math.abs(q[2]-(numbers[q[1]] or 0))<1e-6,e.name.." "..q[1]) end
     end
     assert(math.abs(sum-fact.delta)<1e-6 and #fact.parts<=3 and most>0 and least<0 and not fact.neutral,e.name)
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
    if role.force and math.abs(2*(numbers.str or 0)+(numbers.ap or 0)+(numbers.feral or 0))<1e-6 then seen.str,seen.ap,seen.feral=true,true,true end
    for key in pairs(numbers) do
     local twin=key=="heal" and "sp" or key=="sp" and "heal"
     assert(seen[key] or not role.count[key] and twin and (role.count[twin] or key=="heal") and seen[twin],e.name.." forgets "..key)
    end
   end
   -- Never more affirmative than the numbers: they all go the same way, or what rises clearly outweighs what falls (Path.lua). An
   -- effect nobody counts leaves the question open.
   local up,down=false,false
   for _,fact in ipairs(row.facts) do if fact.delta and not fact.neutral then if fact.delta>0 then up=true else down=true end end end
   local face=V.answer(row)
   local rises,falls=S.path.balance(row.facts)
   local weapon=DeltaSimCatalog.items[item.id].low
   if face=="up" then assert(up and not down or row.open=="guard" or row.weighed and (rises>=1.25*falls or weapon),e.name)
   elseif face=="down" then assert(down and not up or row.open=="guard" or row.weighed and (falls>=1.25*rises or weapon),e.name) end
   -- The bar never leaves the side of its answer, and is there for every answer that weighs something.
   local gap,low,high,half=V.scale(row)
   if gap then assert(half>0 and low<=gap+1e-9 and high>=gap-1e-9 and (face~="up" or low>=0 and gap>0) and (face~="down" or high<=0 and gap<0),e.name.." bar") end
   assert(gap or row.direction=="equal" or row.cause,e.name.." has no bar")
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
    -- What the caps take back of a rating, before and after: each step lowers what comes past it.
    for word,cap in pairs(R.weights().caps or {}) do
     local p=DeltaSimProfiles.build(S.loot.baseline(),DeltaSimDB)
     local now=p.granted[word]+(p.stats[word] or 0)/10
     local function taken(x) local t,w=0,weights[word];for _,step in ipairs(cap.steps) do t=t+(w-step[2])*10*math.max(0,x-step[1]);w=step[2] end;return t end
     sum=sum-taken(now+(numbers[word] or 0)/10)+taken(now)
    end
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
-- Or the beta that this role offers (tests/beta.py).
assert(all:find(S.beta.possible() and "Une bêta estime aussi ton DPS" or S.beta.hint() or points and "sans simuler de combat" or "simule pas de combat",1,true) and all:find(role.name,1,true),all)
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
  -- An advice raises what the role is there for, whatever it costs elsewhere, or fills an empty place.
  -- A tank who holds a two-hander is shown what frees a hand for his shield, and its cost.
  local f=o.value.facts
  if f and f.hands then assert(R.shield(R.now) and o.slot==16 and f.list[1].key=="freeHand" and f.open=="mixed" and not f.direction,o.name)
  elseif f then assert(S.path.useful(f,o.slot),o.name) else assert(o.value.delta>=1,o.name) end
  if R.shield(R.now) then assert(o.item.info.hand~=4,o.name.." leaves no hand for a shield") end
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
local v=S.essentialModel();assert(#v.items>=(level<12 and 3 or math.min(8,#mockBags[0])) and (roled and #v.contexts==#R.list or not roled and not v.contexts and not v.roles))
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
for _,cmd in ipairs({"dps","run","fresh","poison mh ip6"}) do printed={};SlashCmdList.DELTASIM(cmd);assert(heard("DeltaSim ne simule pas de combat"),cmd);assert(not S.busy and engineCalls==0) end
printed={};SlashCmdList.DELTASIM("points");assert(heard("Les points arrivent au niveau 60"))
printed={};SlashCmdList.DELTASIM("nimporte");assert(heard("/dsim, sacs"));for _,line in ipairs(printed) do honest(line:gsub("||","/"),"help") end
-- Whatever asks for a fight finds none.
S.simulate(false,true);S.planner.run();S.total();assert(not S.busy and not S.planner.running and engineCalls==0)
R.choose("restoration");assert(not pcall(S.makeSeries,{{}},10));R.choose(nil)
''',name="roles")
    # The role and the method come back with the saved file, and the last level brings the points.
    vm.execute('R.choose("bear");mockEvent("PLAYER_LOGOUT")')
    saved=vm.eval("serialize(DeltaSimDB)")
    again=session("DRUID",60,saved)
    again.execute('''
start();R=S.roles
assert(R.now.key=="bear" and R.why=="chosen" and S.engine=="mana" and not S.ep and S.unit=="survie" and not S.facts.available() and S.state.role=="bear")
R.choose("restoration");assert(not S.ep and S.facts.available() and S.unit=="")
R.choose("bear");printed={};SlashCmdList.DELTASIM("points");assert(S.ep and S.unit=="EP" and heard("Comparaison par points."))
R.method(true);assert(not S.ep and S.unit=="survie")
''',name="roles again")
    # A Priest: the points of the wand do not make a healer, nor do those that only raise Holy damage.
    vm=session("PRIEST",27)
    vm.execute('''
start();R=S.roles
for code,want in pairs({["02"]="shadow first",["02--005"]="shadow first",["025"]="disc talents",["025005"]="disc talents",["-0350500303"]="holy talents",
 ["5"]="smite talents",["5201"]="smite talents",["-00555000002"]="smite talents",["02--0055"]="shadow talents",["3--5055"]="shadow talents"}) do
 S.state.talentString=code;S.read()
 assert(M.validTalents(S.live.talents) and next(S.live.talents) and R.now.key.." "..R.why==want,code..": "..R.now.key.." "..R.why)
end
for _,b in ipairs(S.class.builds) do assert(R.guess(DeltaSimCharacter.ParseTalentString(b.code)).key==b.role,b.name) end
''',name="priest")
    # The levels: statistics, then the fights of a role that has none before, in the same session.
    up=session("DRUID",59)
    up.execute('''
-- The cat, his first role, has fights played in advance from level 50 on; the bear has none before level 60.
begin();R.choose("bear");settle();assert(not S.ep and S.facts.available() and R.now.key=="bear");local calls=engineCalls
levelUp(60);settle();assert(S.live.level==60 and S.engine=="mana" and S.unit=="survie" and not S.ep and not S.facts.available() and engineCalls>calls,engineCalls-calls)
''',name="level 60")
    # The Shaman who strikes, the first role of his class, has his fights there.
    up=session("SHAMAN",59)
    up.execute('''
begin();assert(not S.ep and S.facts.available() and R.now.key==S.class.first)
levelUp(60);settle();assert(S.live.level==60 and S.engine=="mana" and S.unit=="DPS" and not S.ep and not S.facts.available(),tostring(S.engine))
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
R.choose("tank");assert(S.engine=="rage" and S.ep and S.unit=="EP" and R.weights().key=="balanced",tostring(R.weights().key));R.choose("fury");S.state.gearProfile="fury2h";assert(R.weights().key=="fury2h" and S.state.gearProfile=="fury2h")
S.state.gearProfile=nil
-- From one weapon in each hand to a single one, the points say that they do not know.
local two=S.loot.parse(mockItem(pick(16,57,2,4)));S.loot.calculate(two,60)
local r=V.current(two).rows[1];assert(r.partial and V.answer(r)=="same" and r.warnings[1]:find("deux mains",1,true),serialize(r.warnings))
-- A tank holds a shield. The weapon that fills both hands is never plainly better, the one that frees his shield gives more than its number.
R.choose("tank");worn={[16]=pick(16,25,1,4)};reread();assert(S.ep and R.now.key=="tank")
local both,one=0,0
for _,hand in ipairs({4,2}) do for level=50,60 do for rank=1,2 do
 local id=pick(16,level,rank,hand)
 local item=id and S.loot.parse(mockItem(id))
 if item then S.loot.calculate(item,60) end
 local r=item and V.current(item).rows[1]
 if r and r.slot==16 and r.delta and r.delta>0 then
  if hand==4 then both=both+1;assert(V.answer(r)=="same" and r.partial and r.warnings[1]=="Sans bouclier avec elle" and V.beside(r)==r.warnings[1],serialize(r))
  elseif r.warnings[1]=="Libère une main pour un bouclier" then
   one=one+1;assert(V.answer(r)==(r.least and "up" or "same") and V.beside(r)==r.warnings[1],serialize(r))
  end
 end
end end end
assert(both>3 and one>3,both.." "..one)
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
skills={};mockEvent("PLAYER_ENTERING_WORLD")
-- The ways to level start with the wand and the free missiles of the Arcane tree: these talents do not say what he casts.
local function day(role,talent)
 for _,p in ipairs(S.class.roads) do if p.role==role then for j,step in ipairs(S.companion.steps(DeltaSimCharacter.ParseTalentString(p.code),{},p.order)) do if step.talent.key==talent then return j+9 end end end end
end
assert(#S.class.roads==3 and day("frost","missileBarrage")==15 and day("frost","iceLance")==27 and day("fire","ignite")==24 and day("arcane","arcaneBlast")==20 and day("arcane","arcanePower")==40)
local shared={wandSpecialization=2,improvedChanneling=3,missileBarrage=2}
local function with(talent) local t=DeltaSimProfiles.copy(shared);t[talent]=1;return R.guess(t).key end
assert(R.guess(shared)==nil and with("improvedFrostbolt")=="frost" and with("accelerant")=="fire" and with("arcaneBlast")=="arcane")
-- A step of a class quest in a dungeon counts for its own level: the library of the Scarlet Monastery, then Uldaman.
local W=S.path
assert(W.reach(263430)==10 and W.reach(7514)==35 and W.reach(9517)==39 and W.reach(20035)==50)
-- His school is worth nearly as much as spell damage, and Intellect more to who turns it into spell damage.
for _,role in ipairs(R.list) do R.choose(role.key);assert(W.weights()[role.key]==.9,role.key) end
R.choose("arcane");local mind=W.weights().int;R.choose("frost");assert(mind>W.weights().int)
-- Mana kills too: a ring that only gives Spirit is worth going for, when it clearly brings more than it takes.
for id,q in pairs({[931]={sta=3},[932]={spi=12},[933]={spi=2}}) do DeltaSimCatalog.items[id]={name="Ring "..id,kind=11,stats=q,ilvl=40,q=2,phase=1} end
worn={[11]=931};reread();assert(W.useful(row(932,11),11) and not W.useful(row(933,11),11))
-- What is good to know of a role fits in the six rows of its box, for every class and in both languages.
for _,lang in ipairs({"fr","en"}) do for key,text in pairs(S.language.list[lang]) do
 if key:find("^role%.%u+%.%a+%.tip%d*$") then assert(S.native.rows(text,14,284,99)<=6,lang.." "..key) end
end end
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
-- One point of Strength is two of attack power: a loss of one and a gain of the other are one number, both are told.
list=S.facts.diff({stats={ap=12},weapons={}},{stats={str=11},weapons={}});assert(#list==1 and list[1].key=="ap" and list[1].delta==10)
assert(S.facts.text(list[1])=="+10 puissance d’attaque   (+11 Force, -12 PA)",S.facts.text(list[1]))
list=S.facts.diff({stats={str=11},weapons={}},{stats={ap=12,feral=20},weapons={}});assert(#list==1 and list[1].delta==10 and #list[1].parts==3,serialize(list))
list=S.facts.diff({stats={str=6},weapons={}},{stats={ap=12},weapons={}});assert(#list==0)
list=S.facts.diff({stats={str=6},weapons={}},{stats={str=8,ap=12},weapons={}});assert(#list==2 and list[1].key=="str")
R.choose("balance");list=S.facts.diff({stats={ap=12},weapons={}},{stats={feral=30},weapons={}});assert(#list==2 and list[1].neutral and list[2].neutral)
R.choose("cat")
-- Claws have no type: a staff and a mace are compared by their blows alone.
local arms={}
for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and not next(i.stats) and not i.effects and i.low then arms[i.wt]=arms[i.wt] or id end end
worn={[16]=arms.Staff};reread();r=row(arms.Mace,16);assert(not fact(r,"weaponType") and not fact(r,"weaponSpeed") and r.direction and fact(r,"dps"))
-- Claws and spells do not use the skill of a weapon: the one that a weapon master teaches is worth going for, a polearm
-- from level 20 on. It stays an errand on its card, and it is no advice when the worn weapon has an effect nobody reads.
skills={[136]={"Bâtons",200}};mockEvent("PLAYER_ENTERING_WORLD")
local better={};for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and i.low and not next(i.stats) and not i.effects and (DeltaSimLevels[id] or 99)<=45 then local d=(i.low+i.high)/2/i.speed;if not better[i.wt] or d>better[i.wt][2] then better[i.wt]={id,d} end end end
for _,q in pairs(better) do cannot[q[1]]=true end
r=row(better.Mace[1],16);assert(r.open=="untrained" and r.once[1]=="gain" and R.useful(r) and not R.check(r))
local card=V.of(item(better.Mace[1]),{facts={level=45,rows={r}}}).rows[1]
assert(card.cause=="untrained" and card.learn and V.answer(card)=="none" and card.direction==nil)
assert(row(better.Polearm[1],16).once);S.live.level=19;assert(not row(better.Polearm[1],16).once and row(better.Mace[1],16).once);S.live.level=45
R.choose("balance");assert(row(better.Mace[1],16).once and not R.useful(row(better.Mace[1],16)));R.choose("cat")
-- A blow a little stronger than the one of the worn staff.
local function blow(i) return (i.low+i.high)/2/i.speed end
local near;for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and i.wt=="Mace" and i.low and not next(i.stats) and not i.effects then local much=blow(i)/blow(DeltaSimCatalog.items[arms.Staff]);if much>1.01 and much<1.15 and id<(near or 1e9) then near=id end end end
cannot[near]=true;DeltaSimCatalog.items[arms.Staff].effects=true;r=row(near,16);assert(r.open=="untrained" and not R.useful(r) and R.check(r) and r.beyond);DeltaSimCatalog.items[arms.Staff].effects=nil
skills,cannot={},{};mockEvent("PLAYER_ENTERING_WORLD");assert(row(better.Mace[1],16).direction=="gain")
-- What no statistic says of a role stands under what counts, with the words of the level.
local function tip(role,level) R.choose(role);S.live.level=level;local groups=S.fight.model().known.groups;S.live.level=45;local last=groups[#groups];return last.word==S.text("role.tip") and last.text or nil end
assert(tip("bear",45):find("4,6 fois.",1,true) and tip("bear",39):find("2,8 fois, et 4,6 fois à partir du niveau 40",1,true) and tip("bear",9):find("s’apprend au niveau 10",1,true))
assert(tip("cat",20):find("Ni sa vitesse",1,true) and tip("cat",19):find("le Félin au niveau 20",1,true) and tip("cat",9)==tip("cat",19) and tip("balance",45) and tip("restoration",45))
R.choose("cat")
-- An enchant or a stone adds its damage to every blow of a paw, whatever the speed of the weapon. A caster has no use for it.
worn={[16]=arms.Staff};reread();open()
local function stone(role,level)
 R.choose(role);S.live.level=level;S.essential.lab("pieces");S.workshop.rooms.pieces.pick(16,"stone");S.Draw();S.live.level=45
 for _,q in ipairs(S.workshop.rooms.pieces.shown) do if q.id==12643 then return q.change.list[1] end end
end
assert(stone("cat",45).delta==8 and stone("bear",45).delta==8/2.5 and not stone("cat",45).neutral and stone("balance",45)==nil) -- a stone is nothing to a spell
R.choose("cat");S.live.level=19;assert(R.pace({hand=4,speed=3})==2.5);S.live.level=45;assert(R.pace({hand=4,speed=3})==1 and R.pace({ranged=6})==nil)
S.workshop.rooms.pieces.pick(16,"item")
-- Leggings that burn a little more, a cloak that walks slower: better on every number, and still to be looked at.
worn={};reread();r=row(9509,7);assert(r.open=="effect" and r.beyond==S.text("limit.new") and R.check(r) and not S.path.useful(r,7))
worn={[7]=9509};reread();r=row(7282,7);assert(r.open=="effect" and r.seems=="loss" and r.beyond==S.text("limit.old"),serialize(r))
-- An idol only has an effect, that nobody counts.
for id,i in pairs(DeltaSimCatalog.items) do if i.ranged==6 then assert(row(id,18).open=="effect" and R.silent(id),i.name);break end end
-- The ones that help a role are shown in their order, each with a sentence, from the level of the quest on. To be looked
-- at: never an advice.
local W,G=S.path,S.goals
for _,id in ipairs({263411,22397,22398,249396,249441}) do assert(S.texts["relic."..id] and DeltaSimCatalog.items[id].effects and DeltaSimCatalog.items[id].ranged==6,id) end
assert(W.reach(263411)==16 and W.relic(22397)==2 and W.relic(22397,263411)==1 and not W.relic(263411,22397) and not W.relic(263411,263435) and W.relic(263411,249396)==1 and not W.relic(22398))
worn={};reread();S.essential.navigate(2);S.Draw();mockDrain(100000)
local shown=G.list(18);assert(#shown==1 and shown[1].row.item.id==263411 and not G.clear(shown[1].value) and not G.top(18),#shown)
S.essential.navigate(1);S.essential.pickSlot(18);local told=S.essentialModel().chart.selected.verdict
assert(told.view.note==S.texts["relic.263411"] and V.answer(told)=="same" and told.direction==nil)
-- Who casts with a staff reads the numbers of a weapon and of an object together, and where the object is.
R.choose("balance");worn={[16]=5201};reread();S.essential.navigate(2);S.Draw();mockDrain(100000)
local function sp(id) return DeltaSimCatalog.items[id].stats.sp or 0 end
local both,free
for _,one in ipairs(G.list(16)) do
 local v,hand=one.value,one.row.item.info.hand
 local mate=v.facts.mate
 -- A weapon that is better alone keeps its own numbers. The hand that it frees only moves it up the list.
 if v.spare then local up,down=W.balance(v.facts.list);free=one;assert(not mate and v.gap>up-down and hand~=4 and v.spare.place) end
 if mate then
  local other=DeltaSimCatalog.items[mate.id]
  both=both or one;assert(hand~=4 and M.fits(other,17) and not other.low and mate.place)
  local sum=sp(one.row.item.id)+sp(mate.id)-sp(5201)
  for _,f in ipairs(v.facts.list) do if f.key=="sp" then assert(f.delta==sum,one.row.item.name);sum=0 end end
  assert(sum==0)
 end
end
assert(both and free)
S.essential.navigate(1);S.essential.pickSlot(16,free.row.key);S.Draw()
local o=S.essentialModel().chart.selected;assert(o.id==free.row.item.id and not o.mate and o.hand:find("^Et une main libre pour ") and not S.lastDrawError,o.hand)
-- An object of the bags counts too, and has no place to go to.
mockBags[0]={mockItem(7685)};mockEvent("BAG_UPDATE_DELAYED");S.essential.navigate(2);S.Draw();mockDrain(100000)
local own;for _,one in ipairs(G.list(16)) do if one.value.facts.mate then own=one end end
assert(own and own.value.facts.mate.id==7685 and not own.value.facts.mate.place);S.essential.navigate(1);S.essential.pickSlot(16,own.row.key);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
assert(S.essentialModel().chart.selected.hand:find(": dans tes affaires",1,true),S.essentialModel().chart.selected.hand)
mockBags[0]={};mockEvent("BAG_UPDATE_DELAYED");S.essential.navigate(2);S.Draw();mockDrain(100000)
-- On trial, both are in hand. With an object in the other hand already, a weapon is only itself.
S.essential.navigate(1);S.essential.pickSlot(16,both.row.key);local v=S.essentialModel();assert(v.chart.selected.mate and v.chart.selected.hand:find("en main gauche",1,true))
v.action.run();assert(S.sheet.gear[16]==both.row.item.id and S.sheet.gear[17]==both.value.facts.mate.id and S.live.gear[16]==5201)
worn={[16]=both.row.item.id,[17]=both.value.facts.mate.id};reread();S.essential.navigate(2);S.Draw();mockDrain(100000)
local function single() for _,one in ipairs(G.list(16)) do assert(not one.value.facts.mate and not one.value.spare,one.row.item.name) end end
single();R.choose("cat");worn={[16]=5201};reread();S.Draw();mockDrain(100000);single()
''',name="rules druid")
    vm=session("SHAMAN",45)
    vm.execute('''
start();R,W=S.roles,S.path
function item(id) local i=S.loot.parse(mockItem(id));assert(i,id);return i end
function row(id,slot) local b=S.loot.baseline();return S.facts.row(b,S.facts.total(b),item(id),slot) end
function fact(r,key) for _,f in ipairs(r.list) do if f.key==key then return f end end end
-- The four rewards of the class quest are given at level 30, on both sides: their item level says 35.
for _,id in ipairs({280604,280605,280607,280696}) do assert(W.reach(id)==30 and DeltaSimCatalog.items[id].ilvl==40,id) end
-- Intellect strikes for who turns it into attack power, serves the spells of who throws lightning, and is the mana of who heals.
for role,side in pairs({enhancement="kill",elemental="kill",restoration="mana"}) do assert(R.find(role).sides.int==side,role) end
assert(R.find("enhancement").two and not R.blow(R.find("enhancement"),17) and R.find("restoration").count.sp)
-- Without its shield a two-hander leaves him less armor: a loss for who strikes, a grey number for who casts.
local shield,heavy=6694,7717
for role,neutral in pairs({enhancement=false,elemental=true,restoration=true}) do
 R.choose(role);worn={[16]=280605,[17]=shield};reread();local r=row(heavy,16)
 assert((fact(r,"armorValue").neutral or false)==neutral and select(3,W.balance({{key="armorValue",delta=100,neutral=true}}))>0,role)
end
-- A totem only has an effect: each has its sentence, the ones that help a role have their order, never an advice.
for _,id in ipairs({263412,249398,249443,22395,22345,23199,23200,228176,272431,272432,272433,279249,278963,278440}) do assert(S.texts["relic."..id] and DeltaSimCatalog.items[id].effects and DeltaSimCatalog.items[id].ranged==8,id) end
R.choose("enhancement");assert(W.reach(263412)==10 and W.relic(263412)==1 and W.relic(22395,263412)==2 and not W.relic(263412,22395) and not W.relic(22345) and not W.relic(263411))
R.choose("elemental");assert(W.relic(263412,249398)==1 and not W.relic(22395) and W.relic(23199,272433)==1)
R.choose("restoration");assert(W.relic(22345,263412)==1 and W.relic(249398,22345)==1)
worn={};reread();open();S.essential.navigate(2);S.Draw();mockDrain(100000)
local shown=S.goals.list(18);assert(#shown==1 and shown[1].row.item.id==263412 and not S.goals.clear(shown[1].value) and not S.goals.top(18),#shown)
-- The ways to level: Stormstrike, Water Shield and Riptide the day they open.
local function day(role,talent)
 for _,p in ipairs(S.class.roads) do if p.role==role then for j,step in ipairs(S.companion.steps(DeltaSimCharacter.ParseTalentString(p.code),{},p.order)) do if step.talent.key==talent then return j+9 end end end end
end
assert(day("enhancement","mentalDexterity")==15 and day("enhancement","stormstrike")==25 and day("enhancement","rageOfTheFarseer")==40)
assert(day("elemental","callOfThunder")==30 and day("restoration","waterShield")==20 and day("restoration","riptide")==40)
''',name="rules shaman")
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
-- Stamina alone is worth going for when nothing is worn there, and only then.
db.items[905]={name="Hearty ring",kind=11,stats={sta=6},ilvl=40,q=2,phase=1}
r=row(905,12);assert(r.bare and r.direction=="gain" and S.path.useful(r,12));worn[12]=worse;reread();r=row(905,12);assert(not r.bare and not S.path.useful(r,12));worn[12]=nil;reread()
-- The bonus of a set is one too, at the number of pieces the reference gives.
db.items[ring].set=1;db.items[904]={name="Other",kind=12,stats={},ilvl=40,q=2,phase=1,set=1}
worn[13]=904;reread();r=row(better,11);assert(r.open=="effect" and r.setChanges and r.setChanges[1]:find("bonus à 2 pièces perdu",1,true),serialize(r))
db.items[ring].set=nil
-- Plate asks to be worn once, or the word of the client.
local plate;for id,i in pairs(db.items) do if DeltaSimHeavyArmor[id]==4 and i.kind==5 and (DeltaSimLevels[id] or 99)<=45 then plate=id;break end end
worn={};reread();cannot[plate]=true;assert(row(plate,5).armor==4 and row(plate,5).open=="armor");cannot[plate]=nil;assert(row(plate,5).armor==nil)
-- Strength against attack power is one number for who strikes. A tank blocks with his Strength too.
for role,n in pairs({arms=1,fury=1,tank=2}) do R.choose(role);assert(#S.facts.diff({stats={ap=12},weapons={}},{stats={str=11},weapons={}})==n,role) end
R.choose("arms")
-- Whoever strikes with the weapon itself has a skill to raise first: only what brings much more than his own weapon is worth
-- it. Its page says what the first hour costs, and it is never a plain gain.
skills={[55]={"Épées à deux mains",5*mockLevel}};mockEvent("PLAYER_ENTERING_WORLD")
do
 local own,level=nil,mockLevel
 for id,i in pairs(db.items) do if i.wt=="Sword" and i.hand==4 and i.low and not i.effects and S.path.reach(id)<=level-12 and (not own or i.ilvl>db.items[own].ilvl) then own=id end end
 worn={[16]=own};reread()
 local much,little=0,0
 for id,i in pairs(db.items) do if i.wt=="Mace" and i.hand==4 and i.low and not S.path.given(id) and S.path.reach(id)<=level and S.path.reach(id)>level-20 then
  cannot[id]=true;local r=row(id,16)
  assert(r.open=="untrained" and r.direction==nil and (r.once~=nil)==(r.errand==true),i.name)
  local up,down=S.path.balance(r.list)
  local gain=up-down+S.path.extra(id,16,true)-S.path.extra(own,16,true)
  assert((r.errand==true)==(gain>=S.path.measure(own,nil,16)/7),i.name.." "..gain)
  local cost;for _,fact in ipairs(r.list) do if fact.key=="unskilled" then cost=fact end end
  if r.errand then much=much+1;assert(cost and cost.rank==1 and cost.max==5*level and math.abs(cost.delta+(5*level-1)*.04)<1e-9,i.name) else little=little+1;assert(not cost and not R.useful(r),i.name) end
 end end
 assert(much>3 and little>3,much.." "..little)
end
skills,cannot,worn={},{},{};mockEvent("PLAYER_ENTERING_WORLD");reread()
assert(not S.path.relic(263411))
-- A word of advice for each role, another one before the level that changes it.
local function tip() for _,group in ipairs(S.fight.model().known.groups) do if group.word==S.text("role.tip") then return group.text end end end
assert(tip():find("Heurtoir",1,true));R.choose("tank");assert(tip():find("bouclier",1,true) and not tip():find("Heurtoir",1,true));R.choose("arms")
-- A set gives statistics: they count with those of its pieces, and the line says what they are. It gives an effect: that stays
-- open. The Gladiator has twenty attack power at three pieces, a chance to strike faster at four.
do
 local own=worn;worn={[1]=11729,[5]=11726};reread()
 local boots=row(11731,8);local ap,here=0,(db.items[11731].stats.str or 0)*2+(db.items[11731].stats.ap or 0)
 local before,after=S.facts.total(S.live).stats,S.facts.total({gear={[1]=11729,[5]=11726,[8]=11731},ench={},suffix={}}).stats
 assert(((after.ap or 0)-(before.ap or 0))+2*((after.str or 0)-(before.str or 0))==here+20,"twenty attack power")
 assert(boots.open~="effect" and boots.setChanges[1]:find("bonus à 3 pièces gagné",1,true) and boots.setChanges[1]:find("+20",1,true),boots.setChanges[1])
 worn[8]=11731;reread()
 local hands=row(11730,10);assert(R.beyond(S.live.gear,{[1]=11729,[5]=11726,[8]=11731,[10]=11730})=="limit.setNew" and hands.setChanges[1]:find("Effet spécial",1,true),hands.setChanges[1])
 -- One that goes takes its statistics away.
 local bare=S.facts.total({gear={[5]=11726,[8]=11731},ench={},suffix={}}).stats;local full=S.facts.total(S.live).stats
 assert((full.ap or 0)-(bare.ap or 0)==20+(db.items[11729].stats.ap or 0))
 worn=own;reread()
end
-- A worn weapon with an effect that nobody reads: what strikes a fifth harder is better all the same, not a tenth.
local W=S.path
local function arm(id,q) q.kind,q.hand,q.wt,q.ilvl,q.q,q.phase,q.stats,q.speed=13,q.hand or 4,q.wt or "Axe",45,3,1,q.stats or {},q.speed or 3.4;q.name="Arm "..id;db.items[id]=q;return id end
arm(911,{low=90,high=110,effects=true});arm(912,{low=98,high=120});arm(913,{low=110,high=132});arm(914,{low=60,high=80,hand=2,speed=2.4,stats={sta=3}});arm(915,{low=0,high=0,hand=3,wt="Shield"})
db.items[915].low,db.items[915].high,db.items[915].speed=nil,nil,nil;DeltaSimArmor[915]=1200
R.choose("arms");worn={[16]=911};reread();assert(row(912,16).open=="effect" and row(913,16).direction=="gain" and not row(913,16).open)
-- Armor is grey for who strikes, and counts from a twentieth of all that is worn.
db.items[921]={name="Chest 1",kind=5,stats={str=5},ilvl=40,q=2,phase=1};db.items[922]={name="Chest 2",kind=5,stats={str=5},ilvl=40,q=2,phase=1};db.items[923]={name="Chest 3",kind=5,stats={str=5},ilvl=40,q=2,phase=1}
DeltaSimArmor[921],DeltaSimArmor[922],DeltaSimArmor[923]=200,205,400;worn={[5]=921,[16]=912};reread()
local function armor(id) for _,f in ipairs(row(id,5).list) do if f.key=="armorValue" then return f end end end
assert(armor(922).neutral and not armor(923).neutral and row(923,5).direction=="gain")
-- The order of a list: a slow two-hander for Arms, not for Fury. Neither shows it.
arm(916,{low=52,high=64,speed=2});assert(W.extra(916,16)<0 and W.extra(912,16)==0);R.choose("fury");assert(W.extra(916,16)==0)
-- The damage of an effect, where the reference gives it, for half of what a blow is worth.
-- What the reference knows of an effect is told beside the numbers, never in them. It has to be passed by a quarter for the
-- answer to stand, on both sides.
local role,held=R.now.key,worn
db.items[911].proc=2;R.choose("arms");worn={[16]=911};reread()
local v=row(912,16);assert(v.direction=="gain" and v.told==S.text("effect.mine","2") and #v.list==1,v.told)
worn={[16]=912};reread();v=row(911,16);assert(v.direction=="loss" and v.told==S.text("effect.only","2"))
-- Four points a second against two and a half less on the blows: its worth is known, for half or for all, and nothing prevails.
db.items[911].proc=4;v=row(911,16);assert(v.open=="mixed" and v.tilt.low<0 and v.tilt.high>0 and v.told==S.text("effect.only","4"))
local shown=S.verdict.of(item(911),{facts={level=45,rows={v}}},{method="facts"}).rows[1];assert(shown.trait=="effet ≈ 4 dég./s" and shown.warnings[1]==shown.told)
db.items[911].unrated=true;v=row(911,16);assert(not v.told and v.beyond==S.text("limit.new"))
shown=S.verdict.of(item(911),{facts={level=45,rows={v}}},{method="facts"}).rows[1];assert(shown.trait=="+ un effet" and shown.told==v.beyond)
db.items[911].proc,db.items[911].unrated=nil,nil;worn=held;reread();R.choose(role)
db.items[912].proc=4;local w,one=W.weights();assert(math.abs(W.extra(912,16)-2*w.mh/one)<1e-9 and W.measure(912,nil,16)>W.measure(912,nil,17));db.items[912].proc=nil
-- A one-handed weapon weighs what the hand gives it.
assert(W.measure(914,nil,16)>2*W.measure(914,nil,17))
-- What each hand is for. A tank who holds a two-hander sees what frees a hand for his shield, and what it costs.
assert(R.shield(R.find("tank")) and not R.shield(R.find("arms")) and not R.shield(R.find("fury")) and R.blow(R.find("fury"),17) and not R.blow(R.find("arms"),17))
worn={[16]=912};reread();R.choose("tank");local v=row(914,16)
assert(v.hands and v.open=="mixed" and not v.direction and v.list[1].key=="freeHand" and S.facts.text(v.list[1])=="main gauche libre pour un bouclier" and S.facts.cell(v.list[1]).tone=="gain")
local shown=S.verdict.of(item(914),{facts={level=45,rows={v}}},{method="facts"}).rows[1]
assert(S.verdict.sides(shown)=="Libère une main pour un bouclier" and select(2,S.verdict.answer(shown))=="Incertain")
assert(row(915,17).code=="hands");R.choose("arms");assert(not row(914,16).hands)
for id=911,923 do db.items[id]=nil;DeltaSimArmor[id]=nil end
-- Plate is worn at 40, a polearm at 20, and a class quest is given when it is given.
for id,i in pairs(db.items) do local at=W.reach(id);assert(not at or DeltaSimHeavyArmor[id]~=4 or at>=40 or i.ilvl<=1,i.name);assert(not at or i.wt~="Polearm" or at>=20,i.name) end
assert(W.reach(6976)==30 and W.reach(20521)==50 and W.reach(6970)==20)
assert(R.pace({hand=4,speed=3.4})==3.4)
-- Two weapons ask for Dual Wield. A bow only calls the enemy.
canDual=false;assert(row(pick(17,42,1,2),17).code=="dual");canDual=true
local bow=pick(18,42,1);local dps;for _,f in ipairs(row(bow,18).list) do if f.key=="dps" then dps=f end end;assert(dps and dps.neutral)
''',name="rules warrior")
    print("Rules: schools, wand, ways to level and class quests of a Mage, healing once, sides, armor of a tank, claws, effects, sets, plate, hands, two weapons OK")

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
 -- What the player climbs down a tree for comes the day it opens: the thirty-first point, at level 40.
 local foot=0;for _,t in ipairs(DeltaSimData.talentTrees[steps[1].tree].talents) do foot=math.max(foot,t.row) end
 for j,s in ipairs(steps) do if s.tree==steps[1].tree and s.talent.row==foot then assert(j==31,b.name.." "..s.talent.name.." "..j);break end end
 local now={};for _,s in ipairs(steps) do now[s.talent.key]=s.rank;assert(DeltaSimProfiles.validTalents(now),b.name) end
 E.lab("talents");screen("road "..b.name);S.workshop.rooms.talents.view="list";screen("destinations");S.workshop.rooms.talents.view="trees"
end
''',name="talents "+token)
        drawn(vm,"%s-27-talents"%token.lower())
    print("Talents: every known build of these classes is legal, reached point by point, and gives its role OK")

def both():
    """The Paladin fights in his three roles at level 60, with two engines (Stage.lua): from one to another and back, statistics for all of them
    before, points that no longer hide a statistic, and files from before his roles. What each role answers has its suite: combat_ui.py,
    paladin_holy.py, paladin_tank.py. Then a Shaman, for a role that no engine plays beside one that fights."""
    def session(level,saved=None,token="PALADIN"):
        vm=display.session(token,first=saved is None,level=level,saved=saved)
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
-- So many points of a known build, one after the other: its place in the list, or its role.
function points(build,n)
 local have={}
 for j=#S.class.builds,1,-1 do if S.class.builds[j].role==build then build=j end end
 for j,step in ipairs((H.steps(DeltaSimCharacter.ParseTalentString(S.class.builds[build].code),{}))) do if j<=n then have[step.talent.key]=step.rank end end
 return DeltaSimCharacter.TalentString(have)
end
''',name="both client")
        return vm
    # Level 39, most points in the Holy tree: he heals, until he says that he fights.
    young=session(39)
    young.execute('''
start();R=S.roles;gear(37);S.state.talentString=points("holy",30);reread();open()
assert(R.now.key=="holy" and R.why=="talents" and not S.engine and S.facts.available())
E.navigate(1);assert(bar()=="Vindicte *Sacré Protection",bar())
press("Vindicte");assert(R.now.key=="retribution" and R.why=="chosen" and S.state.role=="retribution" and bar()=="*Vindicte Sacré Protection",bar())
press("Protection");assert(R.now.key=="tank" and bar()=="Vindicte Sacré *Protection")
E.navigate(4);E.settings=2;S.Draw();press("Auto");assert(R.now.key=="holy" and not S.state.role and R.why=="talents")
SlashCmdList.DELTASIM("role vindicte");assert(R.now.key=="retribution" and heard("Ton rôle : Vindicte."));SlashCmdList.DELTASIM("role auto");assert(R.now.key=="holy")
-- What he learns decides, and before the tenth level nothing does.
S.state.talentString=points("tank",30);S.read();assert(R.now.key=="tank" and R.why=="talents")
S.state.talentString=points("retribution",30);S.read();assert(R.now.key=="retribution" and R.why=="talents")
S.state.talentString=points(3,51);S.read();assert(R.now.key=="retribution","Holy Shock is a way to fight")
S.state.talentString=nil;S.read();assert(R.now.key=="retribution" and R.why=="first")
-- The road says it too.
for name,role in pairs({["Vindicte, pour monter de niveau"]="retribution",["Vindicte, Horion sacré"]="retribution",["Sacré, pour monter de niveau"]="holy",["Protection"]="tank"}) do
 local found;for _,b in ipairs(H.builds()) do if b.name==name then found=b end end
 assert(found and found.role==role,name);H.choose(found);assert(R.now.key==role and R.why=="road",name)
end
-- The known builds of who fights are those of the way he plays.
assert(#H.builds()==4);for role,n in pairs({retribution=2,holy=1,tank=1}) do R.choose(role);assert(#H.builds(true)==n,role.." "..#H.builds(true)) end
-- What each role is said to look at: words that a player knows, each once.
local seen={}
for _,role in ipairs(R.list) do
 R.choose(role.key);E.navigate(3);S.Draw()
 local k=S.essentialModel().fight.known
 local text="";for _,g in ipairs(k.groups) do text=text..g.word..": "..g.text.."\\n" end
 seen[role.key]=text;assert(not text:find("%%",1,true),text)
end
assert(seen.holy:find("Pour soigner: Soins, critique, hâte",1,true) and seen.holy:find("Pour la mana: Intelligence",1,true) and seen.holy:find("Pour tuer: Dégâts des sorts, dégâts du Sacré",1,true) and seen.holy:find("mana / 5 s",1,true),seen.holy)
assert(seen.tank:find("Pour tenir: Endurance, armure, défense, esquive, parade, blocage",1,true) and seen.tank:find("dégâts des sorts",1,true),seen.tank)
assert(seen.retribution:find("Pour tuer: Dégâts de l’arme, Force, Agilité, puissance d’attaque, dégâts des sorts, dégâts du Sacré",1,true),seen.retribution)
-- A shield is no wrong piece for who holds a two-hander: it says what stands in its way.
R.choose("tank");assert(DeltaSimCatalog.items[S.live.gear[16]].hand==4 and not S.live.gear[17])
local shield=S.loot.parse(mockItem(7726));S.loot.calculate(shield,60);local v=S.verdict.current(shield)
assert(v.cause=="hands" and v.status=="unusable" and S.verdict.label(v)=="Mains déjà prises" and v.reasons[1]=="Retire ta deux-mains d’abord.",S.verdict.label(v))
''',name="both, level 39")
    low=session(52)
    low.execute('''
start();R=S.roles;gear(50);S.state.talentString=S.class.builds[1].code;reread()
assert(R.now.key=="retribution" and R.why=="talents" and R.fights() and not S.engine and not S.mana and S.facts.available() and S.unit=="",R.why)
E.navigate(3);local text=all()
assert(text:find("Une bêta estime aussi ton DPS à ton niveau.",1,true) and text:find("Au niveau 60, DeltaSim simule tes combats",1,true) and text:find("Ton vrai DPS se lit dans « Mes vrais combats ».",1,true),text)
assert(#S.essentialModel().contexts==3 and S.essentialModel().offer)
-- The answer for later: only for the role that will have its fights.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
H.choose(H.builds()[1]);settle();assert(R.why=="road" and H.applies() and H.now and H.now.ref and not H.now.ref.error,tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60")
H.choose(nil)
-- Who heals and who holds have theirs there, and nothing of them before (PaladinHeal.lua, PaladinTank.lua).
for _,name in ipairs({"holy","tank"}) do
 R.choose(name);assert(not H.applies() and R.fights() and not S.engine and S.unit=="")
 for _,item in ipairs(S.loot.bags) do assert(not S.verdict.current(item).ahead) end
 E.navigate(3);text=all();assert(text:find("À ton niveau, DeltaSim ne simule pas de combat pour ce rôle",1,true) and text:find("Au niveau 60, DeltaSim simule tes combats",1,true) and not text:find("Au niveau 60 aussi",1,true),name.." "..text)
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
-- The settings change the role: another engine takes its place, or the other side of the same one, with its number and its preparation. What
-- he had comes back as it was, whatever he looked at in between.
local plan={retribution={"mana","DPS"},holy={"caster","HPS"},tank={"mana","survie"}}
local place={retribution=2,holy=3,tank=4}
local function sheet() return serialize({S.sheet.consumes,S.sheet.buffs,S.sheet.stones,S.sheet.options}) end
local function fought(seed) S.simulate(false,true,true);mockDrain(100000);assert(S.results and not S.results.error,S.lastError);return S.results.dps end
local first={retribution={sheet()}}
for _,name in ipairs({"holy","tank","retribution","tank","holy","retribution"}) do
 E.navigate(4);E.settings=2;S.essentialModel().settings.rows[1].options[place[name]].run();mockDrain(100000)
 assert(R.now.key==name and S.engine==plan[name][1] and S.unit==plan[name][2] and S.mana==S.class.combat and not S.ep and not S.facts.available(),name.." "..tostring(S.engine).." "..tostring(S.unit))
 assert(S.sheet.engine==S.engine and S.sheet.autoRaid and next(S.sheet.consumes) and not S.profile().error,name)
 assert((S.class.combat.heals==true)==(name=="holy") and (DeltaSimFoe.on()==(name=="tank")),name)
 local now=sheet();first[name]=first[name] or {now};assert(first[name][1]==now,name.." is not prepared as before "..first[name][1].." "..now)
 local found=fought();first[name][2]=first[name][2] or found;assert(first[name][2]==found,name.." does not fight as before")
 for page=1,5 do E.navigate(page);mockDrain(60000);all() end
end
assert(first.retribution[1]~=first.tank[1] and first.tank[1]~=first.holy[1])
-- Other talents learned while the page of a slot is open: the same, without a word from the player.
E.enter(1);E.pickSlot(5);S.Draw();mockDrain(100000)
R.choose(nil);local code=S.state.talentString
for _,name in ipairs({"holy","tank","retribution"}) do
 S.state.talentString=code
 for _,b in ipairs(name~="retribution" and S.class.builds or {}) do if b.role==name then S.state.talentString=b.code;break end end
 S.read();S.Draw();mockDrain(100000);S.Draw()
 assert(R.now.key==name and S.engine==plan[name][1] and S.unit==plan[name][2] and S.sheet.autoRaid and not S.lastDrawError,S.lastDrawError)
end
-- With the points of its own weights beside the fights, the bar holds the roles again.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.state.useEP and #S.fight.model().contexts==2 and bar()=="*Vindicte Sacré Protection",bar())
-- A percentage is worth its rating, shared between the blows and the spells. The list of what pays most tells the rating alone.
local w=R.weights().weights;assert(w.hr==6.726 and math.abs(w.hit+w.sh-67.26)<1e-9 and w.holyHit==3.93 and w.rhit==1.89)
for _,row in ipairs(S.fight.model().weights.rows) do assert(not row.name:find("%%"),row.name) end
E.navigate(3);text=all();assert(text:find("Tout dans l’arbre Vindicte.",1,true) and text:find("Avec le talent Horion sacré.",1,true));press("Horion");assert(R.weights().key=="HolyShock" and S.state.gearProfile=="HolyShock")
E.enter(1);E.pickSlot(5);assert(all():find("Plus haut : plus de points",1,true))
S.toggleMode(false);assert(not S.ep and S.unit=="DPS")
SlashCmdList.DELTASIM("role");assert(E.page==4 and E.settings==2)
SlashCmdList.DELTASIM("role sacré");mockEvent("PLAYER_LOGOUT")
''',name="both, at 60")
    again=session(60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('''
start();R=S.roles;assert(R.now.key=="holy" and R.why=="chosen" and S.engine=="caster" and S.unit=="HPS")
S.roles.choose(nil);mockDrain(60000);assert(S.engine=="mana" and S.unit=="DPS")
''',name="both, next session")
    print("Paladin: role by his talents, his choice from the bar, the settings and the chat, fights for three roles with two engines, statistics before 60, points OK")
    # A role that the engines leave out, beside one that fights.
    low=session(52,token="SHAMAN")
    low.execute('''
start();R=S.roles;gear(50);reread();R.choose("restoration");assert(not H.applies() and not R.fights())
for _,item in ipairs(S.loot.bags) do assert(not S.verdict.current(item).ahead,"level 60 for a role without fights") end
E.navigate(3);local text=all();assert(text:find("DeltaSim ne simule pas de combat pour ce rôle",1,true) and text:find("Au niveau 60 aussi, DeltaSim comparera les statistiques",1,true) and not text:find("pour ta classe",1,true),text)
assert(S.text("fact.limit")=="DeltaSim compare les statistiques. Il ne simule pas de combat pour ce rôle.",S.text("fact.limit"))
R.choose("enhancement");assert(S.text("fact.limit")==S.texts["fact.limit"])
''',name="aside, before 60")
    vm=session(60,token="SHAMAN")
    vm.execute('''
start();R=S.roles;gear(60);for _,b in ipairs(S.class.builds) do if b.role=="enhancement" then S.state.talentString=b.code;break end end;reread();open()
assert(R.now.key=="enhancement" and S.engine=="mana" and S.unit=="DPS")
local function answered() for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then return row end end end end
-- Its statistics, its page, no DPS anywhere.
E.navigate(4);E.settings=2;local own=0;for j,role in ipairs(R.list) do if role.key=="restoration" then own=1+j end end
S.essentialModel().settings.rows[1].options[own].run();mockDrain(100000)
assert(R.now.key=="restoration" and not S.engine and not S.mana and S.facts.available() and S.unit=="" and not S.sheet.engine and not S.sheet.autoRaid and not S.results)
for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do assert(not row.margin and not row.delta) end end
for page=1,5 do E.navigate(page);mockDrain(60000);local text=all();assert(not text:find("DPS",1,true),page.." "..text) end
E.navigate(3);local text=all();assert(not text:find("DPS",1,true) and text:find("pour ce rôle",1,true))
assert(bar():find("*"..R.now.name,1,true),bar())
E.navigate(4);E.settings=4;assert(#S.essentialModel().settings.rows==1,"no method to choose")
S.simulate(false,true,true);assert(not S.busy);S.toggleMode(true);assert(not S.ep)
printed={};SlashCmdList.DELTASIM("dps");assert(heard("pour ce rôle"));printed={};SlashCmdList.DELTASIM("points");assert(heard("Ce rôle n’a pas de note globale"))
-- Back in one click of the bar, from the page of a slot: what it offered to him leaves with him.
E.enter(1);E.pickSlot(5);S.Draw();mockDrain(100000);assert(S.goals.facts and #S.goals.list(5)>0 and S.essentialModel().chart.facts)
press(R.find("enhancement").name);assert(not S.lastDrawError and #S.goals.list(5)==0 and not S.essentialModel().chart.facts,S.lastDrawError);mockDrain(100000)
assert(S.engine=="mana" and S.sheet.autoRaid and S.unit=="DPS" and answered())
-- Other talents learned while that page is open: the same, without a word from the player.
R.choose(nil);local code=S.state.talentString;for _,b in ipairs(S.class.roads) do if b.role=="restoration" then S.state.talentString=b.code;break end end;S.read();S.Draw();mockDrain(100000);S.Draw()
assert(R.now.key=="restoration" and #S.goals.list(5)>0 and S.essentialModel().chart.facts and not S.lastDrawError)
S.state.talentString=code;S.read();S.Draw();assert(R.now.key=="enhancement" and S.engine=="mana" and S.sheet.autoRaid and not S.lastDrawError,S.lastDrawError)
''',name="aside, at 60")
    print("Shaman: who heals without fights beside who strikes, statistics without a DPS on any page, and back OK")

# What a client may answer to a text of code: no such function, an error, nothing, or a text that does not run.
def other():
    """A choice that cannot be taken back, a reward or a roll, says when the piece serves a role that is not played today. So
    do the bags, on their page and in the tooltip: that is where a piece is sold."""
    vm=session("PRIEST",30)
    vm.execute('''
begin();R.choose("shadow");mockDrain(60000)
worn={[16]=6691,[17]=273027,[5]=2292,[1]=7691};reread();S.frame:Hide()
local Q=S.quests
-- A staff of a healer, for somebody who kills: a trade-off for him, worth a look for his other role.
turnIn({{id=6689},{id=118}})
local e=Q.entries[1]
assert(e.also=="heal" and e.direction~="gain" and has("Pour soigner, regarde aussi Wind Spirit Staff."),texts())
assert(R.now.key=="shadow" and R.why=="chosen","asking changes nothing")
leave()
-- Nothing better today: the vendor price decides, but not when another role would wear one of them.
worn[17]=nil;reread();S.frame:Hide()
prices[2816],prices[6903],prices[1935]=9000,1,2
turnIn({{id=2816},{id=1935}})
local s=Q.state();assert(s.status=="none" and not s.sell and Q.entries[1].direction=="loss" and has("Pour soigner, regarde aussi Death Speaker Scepter.") and not has("À vendre"),texts());leave()
turnIn({{id=1935},{id=118}});s=Q.state();assert(s.sell and has("À vendre"),texts());leave()
-- What is better for him needs no second word.
worn[16],worn[17]=5201,nil;reread();S.frame:Hide()
turnIn({{id=2549},{id=118}});assert(Q.entries[1].direction=="gain" and not Q.entries[1].also and has("Clique sur une récompense pour la choisir."),texts());leave()
-- The same on a roll, and nothing once he is a healer: that is what he plays.
worn[16],worn[17]=6691,273027;reread();S.frame:Hide()
local function roll(n,id) mockStart(n,mockItem(id),40);for i=1,400 do advance() end;local t=read(S.rollLayout(S.loot.active),S.rollSize[1],S.rollSize[2]);mockEnd(n);S.loot.active=nil;return t end
-- Two of his roles heal: none of them is named.
assert(roll(1,6689):find("Elle peut servir pour soigner.",1,true))
-- In the bags: on the page of the piece that is read, and in its tooltip. Not on what he should wear today.
local E,word=S.essential,"Elle peut servir pour soigner."
mockBags[0]={mockItem(6689),mockItem(2549),mockItem(118)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
local function read_(id)
 SlashCmdList.DELTASIM("");S.frame:Show();E.navigate(1)
 for _,e in ipairs(S.essentialModel().items) do if e.id==id then e.open() end end
 S.Draw();assert(S.essentialModel().selected.id==id and not S.lastDrawError,S.lastDrawError)
 local item=S.loot.parse(mockItem(id))
 local shown=false;for _,c in pairs(S.layout()) do if type(c.text)=="string" and c.text:find(word,1,true) then shown=true end end
 return shown,table.concat(S.verdict.lines(item,S.verdict.current(item),"stats"),string.char(10)):find(word,1,true)~=nil
end
local page,tip=read_(6689);assert(page and tip,tostring(page).." "..tostring(tip))
page,tip=read_(2549);assert(not page and not tip,tostring(page).." "..tostring(tip))
mockBags[0]={};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);S.frame:Hide()
R.choose("holy");mockDrain(60000);S.frame:Hide()
assert(not roll(2,6689):find("Elle peut servir",1,true))
assert(engineCalls==0)
''',name="other PRIEST")
    # A Warrior who kills keeps the plate of a tank. Three ways to kill are one side only: a Mage has no other.
    vm=session("WARRIOR",40)
    vm.execute('''
begin();R.choose("arms");mockDrain(60000);worn[5]=273035;reread()
local tank=S.loot.parse(mockItem(274428));assert(R.other(tank)=="hold" and select(3,R.other(tank))=="à ton rôle Protection",tostring(R.other(tank)));assert(R.now.key=="arms")
-- His two-handed weapon leaves no hand for a shield. It serves the tank all the same, with another weapon.
worn[16]=2205;reread();local shield=S.loot.parse(mockItem(6970))
assert(select(2,S.loot.swap(S.loot.baseline(),{id=6970,info=shield.info},17))=="hands" and R.other(shield)=="hold",tostring(R.other(shield)));assert(S.live.gear[16]==2205 and R.now.key=="arms");worn[16]=nil;reread()
R.choose("tank");assert(R.other(tank)~="hold")
''',name="other WARRIOR")
    vm=session("MAGE",30)
    vm.execute('begin();for id in pairs(DeltaSimCatalog.items) do if id%37==0 then local item=S.loot.parse(mockItem(id));assert(not (item and R.other(item))) end end',name="other MAGE")
    # A Rogue and a Hunter have no role: the same two windows, without a word more and without an error.
    for token in ("ROGUE","HUNTER"):
        vm=session(token,27)
        vm.execute('''
start();dress(27);reread();turnIn({{id=4768},{id=2064},{id=720}})
local n=0;for _,e in ipairs(S.quests.entries) do if e.asked then n=n+1;assert(S.roles.other(e.item)==nil) end;assert(not e.also) end
assert(n>0 and not S.questError and has("Clique sur une récompense pour la choisir."),n.." "..tostring(S.questError)..texts());leave()
mockStart(1,mockItem(4768),40);for i=1,400 do advance() end
assert(S.loot.active and not S.rollError and #read(S.rollLayout(S.loot.active),S.rollSize[1],S.rollSize[2])>20)
''',name="other "+token)
    print("Another role: a reward and a roll say it, nothing is sold, nothing changes, one side for the three Mages, none for a Rogue OK")

def hands():
    """Beside a staff, a one-handed weapon leaves a hand free: with an object of the bags both are read together, without one the
    answer stays open when the weapon is worth half of the staff. The weapon of a class quest is worth a weapon master. Quests
    show their second reward of a place when it is worth half of the first one."""
    vm=session("PRIEST",30)
    vm.execute('''
begin();R.choose("holy");mockDrain(60000)
worn={[16]=6689,[5]=2292,[1]=7691};mockBags[0]={};reread();S.frame:Hide()
local F,V=S.facts,S.verdict
local function row(id) local item=S.loot.parse(mockItem(id));return F.plan(S.live,item).rows[1],item end
local function said(r) local t={};for _,fact in ipairs(r.list) do t[#t+1]=F.text(fact) end;return table.concat(t,", ") end
-- Nothing in the bags. A good weapon is no loss, one far behind is.
local shank,item=row(6691)
assert(shank.open=="mixed" and shank.hands=="object" and not shank.mate and said(shank):find("main gauche libre pour un objet",1,true),said(shank))
local v=V.of(item,{facts=F.plan(S.live,item)});assert(V.label(v.rows[1])=="Libère ta main gauche pour un objet",V.label(v.rows[1]))
assert(row(285212).direction=="loss" and not said(row(285212)):find("main gauche",1,true))
local alone=S.auto.inputs()
-- With an object: both, by name. The answer kept from before is no longer the right one.
mockBags[0]={mockItem(273027),mockItem(6691)};mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
assert(F.company(S.live).id==273027 and not S.same(alone,S.auto.inputs()))
shank=row(6691);assert(shank.mate.id==273027 and not shank.hands and said(shank):find("avec Raptor's Gaze en main gauche",1,true),said(shank))
local before,after=F.total(S.live),{}
for _,fact in ipairs(shank.list) do if fact.delta and not fact.parts then after[fact.key]=fact.delta end end
local db=DeltaSimCatalog.items
for _,word in ipairs({"int","sta","spi","heal"}) do
 local d=(db[6691].stats[word] or 0)+(db[273027].stats[word] or 0)-(db[6689].stats[word] or 0)
 assert((after[word] or 0)==d,word.." "..tostring(after[word]).." "..d)
end
-- On trial, both are on.
SlashCmdList.DELTASIM("");S.frame:Show();S.essential.navigate(1)
for _,e in ipairs(S.essentialModel().items) do if e.id==6691 then e.open() end end;S.Draw()
S.essentialModel().action.run();mockDrain(60000);S.Draw();assert(not S.lastDrawError and S.sheet.gear[16]==6691 and S.sheet.gear[17]==273027,tostring(S.lastDrawError).." "..tostring(S.sheet.gear[17]))
-- A two-handed weapon, and somebody who strikes, are read as before.
S.workshop.reset();mockDrain(60000);S.frame:Hide()
assert(F.company(S.live,S.loot.parse(mockItem(6689)))==nil)
worn[16],worn[17]=2816,nil;reread();assert(F.company(S.live)==nil and not row(6691).mate)
''',name="hands PRIEST")
    vm=session("SHAMAN",30)
    vm.execute('''
-- He holds an axe and never learned maces.
C_SkillInfo={GetSkillLineInfoByID=function(id) if id==44 or id==172 then return {name="Haches",rank=150,maxRank=150,modifier=0} end end}
C_PlayerInfo={CanUseItem=function() return nil end}
begin();R.choose("enhancement");mockDrain(60000)
local axe;for id,i in pairs(DeltaSimCatalog.items) do if i.wt=="Axe" and i.hand==4 and S.path.reach(id)==20 and (not axe or id<axe) then axe=id end end
worn={[16]=assert(axe),[5]=2292};mockBags[0]={};reread()
local G=S.goals;SlashCmdList.DELTASIM("");S.essential.navigate(1);S.essential.pickSlot(16);S.Draw();mockDrain(60000);S.Draw()
local found,others
others=0
for _,one in ipairs(G.list(16)) do
 local f=one.value.facts
 if one.row.item.id==280604 then found=one
 -- Any other weapon to learn brings much more than his own, can be held today, and is there to be looked at.
 elseif f.untrained then others=others+1;assert(f.errand and one.value.check and not one.value.later and G.top(16)~=one,one.row.item.info.name) end
end
assert(found and found.value.facts.untrained and not found.value.facts.errand and not found.value.check and found.place.key=="quests","the weapon of his quest is an advice")
local shown=0;for _,o in ipairs(S.essentialModel().chart.options) do if o.verdict and o.verdict.errand then shown=shown+1 end end
assert(shown<=1 and (others==0 or shown==1),"one lesson at most on the page: "..shown.." of "..others)
''',name="hands SHAMAN")
    vm=session("WARRIOR",32)
    vm.execute('''
begin();R.choose("arms");mockDrain(60000);worn={[16]=1935,[5]=2041};mockBags[0]={};reread()
SlashCmdList.DELTASIM("");S.essential.navigate(2);S.Draw();mockDrain(60000)
local G=S.goals
local pairs_,lonely,stages=0,0,0
for _,slot in ipairs(DeltaSimProfiles.slots) do
 local many={}
 for _,one in ipairs(G.list(slot)) do
  local f=one.value.facts
  local key=one.place.key..(one.value.later and "/later" or "")
  if not f.mate and not one.value.check then many[key]=many[key] or {};table.insert(many[key],one) end
 end
 for key,list in pairs(many) do
  local place=key:match("^%w+")
  local several=place=="quests" or place=="party" or place=="craft"
  -- A dungeon says what its quest gives, then its boss, then its ordinary monsters, the less sure one only when it gives more.
  assert(#list<=(several and 2 or list[1].place.zone and 3 or 1),slot.." "..key.." "..#list)
  if not several then for j=2,#list do assert(list[j].value.gap>list[j-1].value.gap and not list[j-1].luck and list[j-1].row.key~=list[j].row.key,slot.." "..key);stages=stages+1 end end
  local function quest(one) local n=one.src[1]==5 and one.src[5];return type(n)=="table" and n[1] or n end
  if several and #list==2 then pairs_=pairs_+1;assert(not quest(list[1]) or quest(list[1])~=quest(list[2]),"one quest gives one piece");assert(list[2].value.gap>=.5*list[1].value.gap and list[1].value.gap>=list[2].value.gap and list[1].row.key~=list[2].row.key) else lonely=lonely+1 end
 end
end
assert(pairs_>=4 and lonely>10 and stages>0,pairs_.." "..lonely.." "..stages)
''',name="hands WARRIOR")
    print("Hands: a weapon beside a staff with the object that goes with it, the errand of a class quest, a second reward OK")

def caps():
    """Points stop where a rating does: past 8% of hit no blow misses, past 17% no spell. The part that talents and a people
    give counts, and what the lines of a comparison say adds up to its total. The proof that this part is read well: the
    raid outfits of the reference stand right on these steps."""
    import modules
    for token in ("SHAMAN","PRIEST","DRUID","WARRIOR","PALADIN","HUNTER"):
        vm=modules.load(token);g=vm.globals();g.token=token
        vm.execute('''
local M,class,S=DeltaSimProfiles,DeltaSimClasses.active,DeltaSim
local ep,R=class.ep,S.roles
local settings={target=M.copy(M.target),duration=180,durationVariation=5}
local function close(a,b,why) assert(math.abs(a-b)<1e-6*math.max(1,math.abs(b)),why.." "..tostring(a).." "..tostring(b)) end
said,hits={},{}
local count=0
for _,b in ipairs(class.builds) do for _,profile in ipairs(class.profiles) do if (not b.role or profile.role==b.role) and next(b.gear or {}) then
 local talents=DeltaSimCharacter.ParseTalentString(b.code)
 S.live={level=60,gear=b.gear,talents=talents};S.state={gearProfile=profile.key,role=b.role,useEP=true};S.ep=ep
 if R.find then R.now=R.find(b.role) end
 local z={gear=M.copy(b.gear),ench=M.copy(b.ench or {}),suffix={},talents=talents,race="Human",level=60,buffs={},consumes={},stones={},options={},poisons={}}
 local p=M.build(z,settings)
 local sum,plain,part=0,0,{}
 for _,q in ipairs(ep.parts(p)) do sum=sum+q.value;part[q.key]=q end
 for word,weight in pairs(profile.weights) do plain=plain+(p.stats[word] or 0)*weight end
 close(sum,p.score,"the parts of a score");assert(p.score<=plain+1e-6)
 for word,cap in pairs(profile.caps or {}) do
  local q=assert(part[word],word);count=count+1
  local under=q.now<=cap.steps[1][1]+1e-6
  assert(under or q.value<q.amount*q.full,"past the cap at full price")
  if under then close(q.value,q.amount*q.full,word) end
  if word=="hr" and b.tier=="bis" and b.name:find(profile.key,1,true) then hits[#hits+1]={token.."."..profile.key,q.now,cap.steps[1][1]} end
  -- One more point after another: never worth more than the first one, never less than nothing, and nothing at the end.
  local before,last=p.score,q.full
  for n=1,400 do
   local more={stats=M.copy(p.stats),granted=p.granted};more.stats[word]=(more.stats[word] or 0)+n
   local total=0;for _,r in ipairs(ep.parts(more)) do total=total+r.value end
   local gain=total-before;assert(gain<=last+1e-6 and gain>=-1e-6,word.." "..n);before,last=total,gain
  end
  assert(last<1e-6,"a cap that never ends")
  -- A talent and a Dwarf bring it nearer.
  for talent,ranks in pairs(cap.from or {}) do
   local other=M.copy(z);other.talents[talent]=nil;local bare=M.build(other,settings).granted[word]
   other.talents[talent]=#ranks;close(M.build(other,settings).granted[word]-bare,ranks[#ranks],talent)
  end
  local dwarf=M.copy(z);dwarf.race="Dwarf";close(M.build(dwarf,settings).granted[word]-p.granted[word],word=="hr" and 1 or 0,"a Dwarf")
 end
 -- What the lines of a comparison say is what the total says.
 for _,slot in ipairs(M.slots) do if b.gear[slot] and slot~=16 and slot~=17 then
  local other=M.copy(z);other.gear[slot],other.ench[slot]=nil,nil
  local after=M.build(other,settings);local old,moved={},0
  for _,q in ipairs(ep.parts(p)) do old[q.key]=q.value end
  for _,q in ipairs(ep.parts(after)) do moved=moved+q.value-old[q.key] end
  close(moved,after.score-p.score,"slot "..slot)
  assert(math.abs(moved)<.01 or #ep.explain(p,after)>0,"slot "..slot)
 end end
end end end
assert(count>0,"no cap at all")
counted=count
''',name="caps "+token)
        for name,now,cap in [tuple(x.values()) for x in g.hits.values()]:
            # Within a piece or two of the step: what the reference chose with the same numbers.
            # The Shaman of its page is a Dwarf, and his outfit counts on the 1 % of his people since 23 December 2026.
            if name=="SHAMAN.enhancement":now+=1
            if name in ("SHAMAN.enhancement","SHAMAN.elemental","WARRIOR.arms","WARRIOR.fury"):assert cap-.2<=now<=cap+.2,(name,now,cap)
        print("Caps %s: %d counted, %s"%(token,g.counted,', '.join('%s %.1f%% of %g'%(n.split('.')[1],a,c) for n,a,c in [tuple(x.values()) for x in g.hits.values()])))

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

def coats():
    """What to put on a bare weapon, class by class: what its role counts, on a weapon that takes it, at a level that can use it.
    The numbers and the levels are those of the reference (tools/gear.py)."""
    WIZARD,LESSER,FULL,MANA,MORE=20744,20746,20750,20745,20747
    SHARP,WEIGHT={5:2863,15:2871,25:7964,35:12404},{5:3240,15:3241,25:7965,35:12643}
    staff,axe,mace,sword,single=6689,7717,2816,13042,10823
    said=[]
    for token,role,rows in (
        ("MAGE","frost",((4,staff,0,0),(5,staff,0,WIZARD),(29,staff,0,WIZARD),(30,staff,0,LESSER),(40,staff,0,FULL),(60,staff,0,0))),
        ("PRIEST","holy",((19,staff,0,WIZARD),(20,staff,0,MANA),(60,staff,0,0))), # his fights answer at level 60
        ("DRUID","restoration",((21,staff,0,MANA),(60,staff,0,(FULL,MORE)))),("DRUID","balance",((36,staff,0,LESSER),)),
        # A paw strikes once a second: no oil is worth the stone to a cat, on a staff too.
        ("DRUID","cat",((12,staff,0,WEIGHT[5]),(36,staff,0,WEIGHT[35]))),("DRUID","bear",((26,staff,0,WEIGHT[25]),)),
        ("WARRIOR","arms",((16,axe,0,SHARP[15]),(49,sword,0,SHARP[35]))),("WARRIOR","fury",((26,axe,axe,(SHARP[25],"both")),(26,mace,mace,(WEIGHT[25],"both")))),
        # A stone strikes, an oil serves his shield and his Consecration.
        ("PALADIN","retribution",((36,sword,0,SHARP[35]),)),("PALADIN","tank",((36,mace,0,LESSER),)),
        ("SHAMAN","enhancement",((30,axe,0,SHARP[25]),)),("SHAMAN","elemental",((30,staff,0,LESSER),)),("SHAMAN","restoration",((22,staff,0,MANA),(30,staff,0,(LESSER,MANA)))),
        ("ROGUE",None,((15,mace,mace,(WEIGHT[15],"both")),(20,mace,mace,(WEIGHT[15],"both")),(28,mace,0,WEIGHT[25]),(36,mace,mace,(WEIGHT[35],"both")))),("HUNTER",None,((40,sword,0,0),)),
        # Who shoots has no use for one. Who strikes with Survival has a stone on each blade, or on his staff, and never an oil.
        ("HUNTER","sv_melee",((40,single,single,(SHARP[35],"both")),)),("HUNTER","sv_weave",((24,staff,0,WEIGHT[15]),(40,staff,0,WEIGHT[35])))):
        for level,main,off,want in rows:
            vm=session(token,level);g=vm.globals();g.token,g.role,g.main,g.off=token,role,main,off or None
            vm.execute('''
start()
if role and token~="HUNTER" then S.roles.choose(role) end
for _,b in ipairs(token=="HUNTER" and role and S.companion.builds() or {}) do if b.options and b.options.style==role then S.companion.choose(b);break end end
worn={[16]=main,[17]=off};reread()
coat=S.tips.coat();local rows=S.tips.rows()
local shown;for _,e in ipairs(rows) do if e.key=="tip/coat" then shown=e end end
assert((shown~=nil)==(coat~=nil));if coat then assert(shown.caption==coat.gain and coat.gain~="" and coat.level<=S.live.level,coat.gain) end
''')
            got=g.coat and (g.coat.id,"both") if g.coat and g.coat.both else (g.coat.id if g.coat else 0)
            assert got==want or isinstance(want,tuple) and got in want,(token,role,level,got,want)
            said.append(got)
    # What a Warlock makes out of a shard has its place beside the oil: two answers, the oil first, the stone of his school
    # next. For Affliction the fire is grey: the first Firestone is worth its critical strikes alone, and is not told at 28.
    FIRE,SPELL={28:1254,36:13699,46:13700,56:13701},{36:5522,48:13602,60:13603}
    pairs=((27,"destruction",WIZARD,0),(28,"destruction",WIZARD,FIRE[28]),(28,"affliction",WIZARD,0),(36,"affliction",LESSER,SPELL[36]),(40,"destruction",FULL,FIRE[36]),
        (46,"destruction",FULL,FIRE[46]),(47,"demonology",FULL,SPELL[36]),(48,"demonology",FULL,SPELL[48]),(59,"affliction",FULL,SPELL[48]),(59,"destruction",FULL,FIRE[56]))
    for level,role,oil,own in pairs:
        vm=session("WARLOCK",level);g=vm.globals();g.role,g.main,g.oil,g.own=role,staff,oil,own or None
        vm.execute('''
start();S.roles.choose(role);worn={[16]=main};reread()
local function said() local list={};for _,e in ipairs(S.tips.rows()) do if e.enchant and e.key~="tip/bare" then list[#list+1]=e.key..e.enchant.product end end;return table.concat(list," ") end
local both="tip/coat"..oil..(own and " tip/own"..own or "")
local a,b=S.tips.coat(),S.tips.coat(nil,true)
assert(a.id==oil and (b and b.id)==own and said()==both,said())
if b then assert(b.by=="own" and b.gain~="" and not b.both and b.level<=level or level==nil,b.gain) end
-- The client may name one thing out of two: with anything on the weapon, neither is told. Refused, the stone alone leaves.
function GetWeaponEnchantInfo() return true,60000,0,1823 end;assert(said()=="",said());GetWeaponEnchantInfo=nil
if own then S.tips.refuse(own);assert(said()=="tip/coat"..oil,said()) end
''')
    # At level 60 his fights count the oil and the stone: they are chosen with the raid preparation, and no line of statistics tells them.
    vm=session("WARLOCK",60);vm.globals().main=staff
    vm.execute('start();S.roles.choose("affliction");worn={[16]=main};reread();assert(S.engine and not S.tips.coat() and not S.tips.coat(nil,true))')
    # A Rogue reads his poisons first, from the day of the quest on, then the stone: a poison and a stone go together.
    blades=((19,mace,mace,0,None),(20,mace,mace,6947,"both"),(28,mace,0,6949,None),(33,mace,mace,2892,"pair"),(54,mace,mace,8985,"pair"),(60,mace,mace,0,None))
    for level,main,off,own,how in blades:
        vm=session("ROGUE",level);g=vm.globals();g.main,g.off,g.own,g.how=main,off or None,own or None,how
        vm.execute('''
start();worn={[16]=main,[17]=off};reread()
local one,rows=S.tips.coat(nil,true),S.tips.rows()
assert((one and one.id)==own and (not one or one.by=="rogue" and one.level<=level or level==nil),tostring(one and one.id))
if own then assert(rows[1].key=="tip/own" and rows[1].name==one.name and (one.both or false)==(how=="both") and (one.pair~=nil)==(how=="pair") and rows[2].key=="tip/coat",rows[1].key) end
''')
    vm=session("MAGE",40);vm.globals().main=staff
    vm.execute('start();worn={[16]=main};reread();assert(S.tips.coat() and S.tips.coat(nil,true)==nil)')
    print("Oils and stones: %d characters, the one that serves the role, none for who has his own, %d Warlocks with their stone beside it, %d Rogues with their poisons OK"%(len(said),len(pairs),len(blades)))

def greens():
    """The suffix to look for at the auction house, slot by slot: the one that this role wants most, on the pieces that carry the
    most points at this level, with the numbers that the piece really has. An offer like another, never the advice: nobody
    knows what is for sale today."""
    said=[]
    for token,role,level,gear in (("WARLOCK","affliction",40,"{[16]=6689,[5]=2292}"),("WARRIOR","arms",36,"{[16]=13042,[5]=2292}"),("DRUID","cat",28,"{[16]=6689,[5]=2292}"),("PRIEST","holy",22,"{}"),
        ("PALADIN","tank",45,"{[16]=7717}"),("ROGUE",None,33,"{[16]=1935,[17]=14151}"),("HUNTER",None,52,"{}"),("SHAMAN","elemental",18,"{}")):
        vm=session(token,level);g=vm.globals();g.role=role
        vm.execute('''
start();if role then S.roles.choose(role) end;worn=%s;reread()
local G,W,F,I,M,db=S.goals,S.path,S.facts,S.insights,DeltaSimProfiles,DeltaSimCatalog
SlashCmdList.DELTASIM("");E.pickPlace("auction");E.all=true;S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError and not G.error,S.lastDrawError or G.error)
local p=assert(G.place("auction"));assert(#p.pieces>=5 and p.reach and p.gain>=5 and p.tier==1,#p.pieces)
local base=S.loot.baseline()
count=0
for _,row in ipairs(p.rows) do
 local id,sid,i=row.item.id,row.item.suffix,row.item.info
 assert(sid and i.suffix and I.traded(id) and W.reach(id)<=S.live.level and (not i.faction or i.faction==W.faction()),i.name)
 local mine=false;for _,n in ipairs(i.suffix) do mine=mine or n==sid end;assert(mine,"a suffix of another piece")
 local slot=row.item.slots[1]
 -- No other suffix is better, on no other piece of this slot that the auction house can have.
 local v=W.measure(id,sid,slot)
 for other,o in pairs(db.items) do if o.suffix and o.points and o.kind and (o.hand==4)==(i.hand==4) and I.traded(other) and (W.reach(other) or 99)<=S.live.level and (not o.faction or o.faction==W.faction()) then
  local first;for _,q in ipairs(M.slots) do if M.fits(o,q) then first=q;break end end
  if first==slot then for _,n in ipairs(o.suffix) do assert(W.measure(other,n,slot)<=v+1e-6,o.name.." "..n.." over "..i.name.." "..sid) end end
 end end
 for at,v in pairs(row.values) do
  -- What the page tells is what the piece gives, against what is worn there.
  -- A tank who holds a two-hander reads his shields against the empty hand that he would then have (Goals.lua).
  local r=G.free and at>15 and v.facts or F.row(base,F.total(base),row.item,at)
  assert(r.list and v.facts.list,i.name.." "..at.." "..tostring(r.error))
  for _,fact in ipairs(v.facts.list) do for _,other in ipairs(r.list) do if fact.key==other.key and not v.facts.mate then assert(fact.delta==other.delta,fact.key) end end end
  count=count+1
 end
end
assert(count>=5,count)
-- Never where to start, never the weak point, never the piece chosen for the player.
assert(G.recommended~="auction");local weak=G.weakest();assert(not weak or weak.place.key~="auction")
for _,slot in ipairs({1,3,7,8,10}) do
 E.pickSlot(slot);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local c=S.essentialModel().chart
 assert(not c.selected or not c.selected.item or not c.selected.item.suffix,slot)
 for _,o in ipairs(c.options) do if o.place and o.place.key=="auction" then
  assert(o.name:sub(1,3)=="…" and o.from:find("^Par exemple ") and o.luck and o.where=="Hôtel des ventes",o.name.." "..o.from)
  -- Tried on, it comes with its suffix.
  if not tried then tried=true;E.choice=o.key;S.Draw();local v=S.essentialModel();assert(v.chart.selected.key==o.key);v.action.run();S.Draw();assert(S.sheet.gear[slot]==o.id and S.sheet.suffix[slot]==o.item.suffix and not S.lastDrawError) end
 end end
end
assert(tried)
-- Followed, each line says the suffix too.
E.pickPlace("auction");S.Draw();S.essentialModel().action.run();S.Draw();local goal=assert(G.tracked());assert(#goal.lines>0)
for j,line in ipairs(goal.lines) do local found;for _,row in ipairs(p.pieces) do found=found or line.text==S.names.suffixed(row.item.id,row.item.suffix) end;assert(found,line.text) end
'''%gear)
        said.append(int(g.count))
    print("Greens: %d offers for %d characters, the best suffix of each slot, with its own numbers, never the advice OK"%(sum(said),len(said)))

def choice():
    """Three rewards of one quest are not three goals: the page says that one is taken, on each of them and on nothing else."""
    vm=session("MAGE",50)
    vm.execute('''
start();S.roles.choose("frost");worn={[16]=6689,[5]=2292};reread()
SlashCmdList.DELTASIM("");E.pickPlace("quests");E.all=true;S.Draw();mockDrain(100000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
local function number(row) local n=row.where.quests[5];return type(n)=="table" and n[1] or n end
local times,shared={},0
local p=S.goals.place("quests");for _,row in ipairs(p.pieces) do local n=number(row);times[n]=(times[n] or 0)+1 end
for _,o in ipairs(S.essentialModel().map.selected.pieces) do
 local same=times[number(o.row)]>1
 assert((o.choice=="une au choix")==same,o.name);if same then shared=shared+1 end
end
assert(times[8253]==2 and shared>=2 and shared<#p.pieces,shared)
local lines=0;for _,c in ipairs(S.layout()) do if c.k=="label" and c.text:find("Une récompense au choix",1,true) then lines=lines+1 end end
assert(lines>=2 and lines<=shared,lines)
''')
    print("Rewards of one quest: said to be a choice, on each of them OK")

if __name__=="__main__":
    jobs=[(n,()) for n in ("roles","rules","other","hands","caps","coats","greens","choice","proficiencies","talents","both","refused")]+[("walk",(token,level)) for level in LEVELS for token in CLASSES if level<60 or set(CLASSES[token][1])-set(FIGHTS.get(token,()))]+[("known",(token,level)) for level in LEVELS[:-1] for token in KNOWN]
    wanted=[a for a in sys.argv[1:] if not a.startswith('-') and not a.endswith('.zip')]
    if wanted:jobs=[j for j in jobs if j[0] in wanted or any(str(a) in wanted for a in j[1])]
    import parallel
    parallel.run("classes",jobs)
    print("The nine classes OK")
