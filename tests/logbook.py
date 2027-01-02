"""The real fights at every level and the logbook: off until it is asked for, no name in it, the numbers of the meter to the
letter, a player never written down, the text to copy read again by tools/measures.py. Add --zip <archive>."""
import re,sys
from pathlib import Path
import classes,display,quests,ui
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import measures

# The meter of the client, its secret values and its target, as Blizzard's documentation describes them.
CLIENT='''
S,M,Rv,Log=DeltaSim,DeltaSimProfiles,DeltaSim.review,DeltaSim.logbook
T=S.texts
timers={}
C_Timer={After=function(delay,fn) timers[#timers+1]={at=mockTime+delay,fn=fn} end}
function wait(seconds)
 mockTime=mockTime+seconds
 local due=timers;timers={}
 for _,t in ipairs(due) do if t.at<=mockTime then t.fn() else timers[#timers+1]=t end end
end
sessions={};calls=0
Enum.DamageMeterType=Enum.DamageMeterType or {DamageDone=0,HealingDone=2}
-- One session, two readings: what was struck, and what was healed. Nothing in it says what fell on somebody already healed.
local function part(s,kind) assert(kind==0 or kind==2,kind);return kind==2 and s.heals or kind==0 and s or {spells={},total=0} end
C_DamageMeter={
 IsDamageMeterAvailable=function() return true,"" end,
 GetAvailableCombatSessions=function() local out={};for _,s in ipairs(sessions) do out[#out+1]={sessionID=s.id,name="x",durationSeconds=s.duration} end;return out end,
 GetCombatSessionFromID=function(id,kind) assert(not mockCombat);calls=calls+1
  for _,s in ipairs(sessions) do if s.id==id then
   return {combatSources={{isLocalPlayer=false,name="Coéquipière",totalAmount=99999},{isLocalPlayer=true,name="Moi",sourceGUID="Mock-1",totalAmount=part(s,kind).total}},durationSeconds=s.duration}
  end end
 end,
 GetCombatSessionSourceFromID=function(id,kind) for _,s in ipairs(sessions) do if s.id==id then return {combatSpells=part(s,kind).spells,totalAmount=part(s,kind).total} end end end,
}
-- Who is in front: nobody, a creature, or another player.
target=nil
-- A friend looks at somebody too: target.target.
local function who(u) if u=="target" then return target elseif u=="targettarget" then return target and target.target end end
function UnitExists(u) return who(u)~=nil end
function UnitIsPlayer(u) local w=who(u);return w and w.player or false end
function UnitPlayerControlled(u) local w=who(u);return w and (w.player or w.pet) or false end
function UnitCanAttack(a,u) local w=who(u);return w~=nil and not w.friend end
local level=UnitLevel
function UnitLevel(u) local w=who(u);if w or u:find("target") then return w and w.level end return level(u) end
function UnitClassification(u) local w=who(u);return w and w.rank or "normal" end
local name,guid=UnitName,UnitGUID
function UnitName(u) local w=who(u);if w or u:find("target") then return w and w.name end return name(u) end
function UnitGUID(u) local w=who(u);if w or u:find("target") then return w and (w.player and "Player-77-0BADF00D" or "Creature-0-1234-0-12-"..w.id.."-"..(w.copy or "000136DF91")) end return guid(u) end
-- The character sheet of the client.
function UnitStat(_,i) local v=({41,87,52,24,30})[i];return v-5,v,5,0 end
function UnitAttackPower() return 180,22,-2 end
function UnitRangedAttackPower() return 150,0,0 end
function GetCritChance() return 12.3456 end
function GetRangedCritChance() return 11 end
function GetHitModifier() return 1 end
function GetOffhandHitModifier() return 1 end
function GetRangedHitModifier() return 0 end
function GetSpellHitModifier() return 0 end
function GetCombatRatingBonus(rating) return rating==6 and 2.5 or 0 end
function GetExpertise() return 0 end
function GetSpellBonusDamage(school) return school==3 and 14 or 0 end
function GetSpellBonusHealing() return 61 end
function GetSpellCritChance() return 4.5 end
function UnitDamage() return 31.5,48.25,18,29,0,0,1 end
function UnitAttackSpeed() return 2.4,1.7 end
function UnitRangedDamage() return 0,0,0 end
function UnitPowerMax() return 100 end
function UnitPower() return mana or 100 end
function IsInRaid() return raided or false end
function IsInInstance() return arena~=nil,arena or "none" end
function GetWeaponEnchantInfo() return true,1000,20,323,false end
function GetShapeshiftFormID() return shape end
function IsInGroup() return grouped or false end
function GetNumGroupMembers() return 5 end
number=0
-- One fight: who is there, how long, what the meter says, what was used and how the weapons struck. What he does goes from one end of the fight to the
-- other; late: how long somebody else fought before him, early: how long the fight went on without him.
function battle(f)
 target=f.target
 for _,id in ipairs(f.opener or {}) do mockEvent("UNIT_SPELLCAST_SUCCEEDED","player","x",id) end
 mockTime=mockTime+(f.gap or 0)
 mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
 local began,acts=mockTime,{}
 local function put(n,share,from,to) for j=1,n do acts[#acts+1]={from+(to-from)*(j-.5+share)/n,#acts,function() if share==0 then mockEvent("UNIT_SPELLCAST_SUCCEEDED","player","x",f.casts[j]) else mockEvent("PLAYER_SWING",f.speed or 2.4,math.floor(share*10+.5)-1) end end} end end
 local from,to=f.late or 0,f.seconds-(f.early or 0)
 put(#(f.casts or {}),0,from,to)
 for hand,n in pairs(f.swings or {}) do put(n,(hand+1)/10,from,to) end
 for j,id in ipairs(f.pet or {}) do acts[#acts+1]={f.seconds*(j-.5)/#f.pet,#acts,function() mockEvent("UNIT_SPELLCAST_SUCCEEDED","pet","x",id) end} end
 table.sort(acts,function(a,b) if a[1]~=b[1] then return a[1]<b[1] end return a[2]<b[2] end)
 for _,one in ipairs(acts) do mockTime=began+math.min(one[1],f.seconds);one[3]() end
 if f.during then f.during() end
 mockTime=began
 mockEvent("UNIT_SPELLCAST_SUCCEEDED","party1","x",116)
 for _,other in ipairs(f.next or {}) do target=other;mockEvent("PLAYER_TARGET_CHANGED") end
 number=number+1
 local function sum(list) local total=0;for _,s in ipairs(list or {}) do total=total+s.totalAmount end return {spells=list or {},total=total} end
 local one=sum(f.spells);one.id,one.duration,one.heals=number,f.seconds,sum(f.heals);sessions[#sessions+1]=one
 wait(f.seconds);mana=f.mana
 mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");wait(f.quick and .3 or .7)
 target=nil
end
function dealt(list) local out={};for id,total in pairs(list) do out[#out+1]={spellID=id,totalAmount=total} end;table.sort(out,function(a,b) return a.spellID<b.spellID end);return out end
-- The language of the window, as the settings change it.
function speak(key) DeltaSimDB.language=key;S.language.speak();S.language.again();T=S.texts end
boar={level=22,id=1190,name="Sanglier bleu"}
function real() SlashCmdList.DELTASIM("bilan");mockDrain(2000);S.Draw();assert(S.essential.page==3 and S.essential.real and not S.lastDrawError,S.lastDrawError) end
function texts() local t={};for _,c in pairs(S.layout()) do if c.text then t[#t+1]=c.text end;if c.value then t[#t+1]=tostring(c.value) end end;return table.concat(t,"\\n") end
function button(label) for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn then for _,o in ipairs(S.layout()) do if o.text==label and o.x>=c.x-1 and o.x<c.x+c.w and o.y>=c.y-8 and o.y<c.y+c.h then return c end end end end end
function press(label) local c=button(label);assert(c,"no button "..label);c.fn();S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
'''
def session(token,level,role=None):
    vm=classes.session(token,level)
    vm.execute(CLIENT,name="logbook client")
    vm.execute("start()");vm.execute("dress(level);reread();open()")
    if role:vm.execute('S.roles.choose("%s");mockDrain(100000)'%role)
    return vm
def drawn(vm,name):
    commands=display.checked_layout(vm,name)
    if ui.FONTS:
        quests.bind(vm)
        ui.draw(None,"carnet-"+name,strict=True,commands=commands,dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)
def every(vm):return [str(v) for v in vm.eval('(function() local b=S.state.log or {};local t={};for _,v in pairs(b.sheets or {}) do t[#t+1]=v end;for _,v in ipairs(b.rows or {}) do t[#t+1]=v end;return t end)()').values()]

def low():
    """Level 23: the list of the last fights works, the logbook waits to be asked, and a DPS is only what the meter gave."""
    for token,role in (("ROGUE",None),("DRUID","cat"),("PRIEST","holy"),("HUNTER",None)):
        vm=session(token,23,role)
        vm.execute('''
real();assert(texts():find(T["real.view.real"],1,true) and texts():find(T["real.how1Low"],1,true) and not texts():find(T["real.dps"],1,true) and not Log.on() and Log.count()==0)
battle{target=boar,seconds=20,casts={1752,1752,1752,2098},swings={[0]=8,[1]=11},spells=dealt{[6603]=400,[1752]=212.5,[2098]=90}}
assert(#S.state.reviews==1 and not S.state.log and Log.count()==0,"nothing is kept before it is asked for")
-- The list itself holds the line of this fight, for the text of the diagnosis: the same as in the book.
assert(Log.text()=="" and Log.recent():find("^DeltaSim%-carnet%-1;[%d%.]+;"..S.class.key..";%a*;1 T1;23;.* C1;22;normal;1190;1;1;20;702%.5;0=400,1752=212%.5/3,2098=90/1;8/11/0"),Log.recent())
local r=S.state.reviews[1]
assert(r.label=="Sanglier bleu" and math.abs(r.dps-702.5/20)<1e-9 and not r.snapshot and r.swings[0]==8 and r.casts[1752]==3)
S.Draw();local rows=Rv.techniques(r)
assert(#rows==3 and rows[1].id==0 and rows[1].times==19 and math.abs(rows[1].each-400/19)<1e-9 and rows[2].id==1752 and rows[2].times==3 and math.abs(rows[2].each-212.5/3)<1e-9)
assert(texts():find("35",1,true) and texts():find(T["real.low"]:sub(1,40),1,true) and not texts():find(T["real.compare"],1,true))
Rv.compare();assert(not S.busy and not r.model)''')
        drawn(vm,"%s-un-combat"%token.lower())
        vm.execute('''
press(T["log.off"]:sub(1,0)=="" and T["log.title"] or "");assert(Log.on() and S.state.log.on)''')
        drawn(vm,"%s-allume"%token.lower())
        print(token,"level 23: one fight read, nothing kept before it is asked for, no simulation OK")

def book():
    """What a line holds, what it never holds, the sum of a level, and the same numbers read again out of the game."""
    vm=session("ROGUE",23)
    vm.execute('''
real();Log.set(true)
-- The stroke that opens the fight leaves before it. The one of the fight before does not count.
battle{target=boar,opener={8676},gap=.4,seconds=20,casts={1752,1752,1752,2098,1784},swings={[0]=8,[1]=11},spells=dealt{[6603]=400,[1752]=212.5,[2098]=90,[8676]=120}}
battle{target=boar,opener={1752},gap=9,seconds=10,casts={1752},swings={[0]=4,[1]=6},spells=dealt{[6603]=210,[1752]=61},next={{level=23,id=1190,copy="00FF",name="Sanglier bleu"},{level=24,id=1191,rank="elite",name="Vieux sanglier"}}}
assert(Log.count()==2 and #S.state.reviews==2 and Log.recent()==Log.text())
local a,b=Log.read(S.state.log.rows[1]),Log.read(S.state.log.rows[2])
assert(a.level==22 and a.rank=="normal" and a.creature==1190 and a.count==1 and a.group==1 and a.duration==20 and a.total==822.5)
assert(a.spells[0]==400 and a.casts[1752]==3 and a.casts[8676]==1 and a.spells[8676]==120 and a.spells[1784]==0 and a.casts[1784]==1 and a.swings[0]==8 and a.swings[1]==11)
assert(b.count==3 and b.casts[1752]==1 and a.sheet==b.sheet)
local sheet=S.state.log.sheets[a.sheet]
assert(sheet:find("^23;") and sheet:find("16=",1,true) and sheet:find("ap=200",1,true) and sheet:find("agi=87",1,true) and sheet:find("crit=12.35",1,true) and sheet:find("hit=3.5,ohit=3.5",1,true) and not sheet:find("sh=",1,true) and sheet:find("mh=31.5-48.25/2.4",1,true)
 and sheet:find("oh=18-29/1.7",1,true) and sheet:find("sp=0/14/0/0/0/0",1,true) and sheet:find("323/",1,true) and not sheet:find("bow=",1,true),sheet)
local sum=Log.level(23)
assert(sum.fights==2 and sum.duration==30 and math.abs(sum.dps-(822.5+271)/30)<1e-9 and sum.spells[1752]==273.5 and sum.casts[1752]==4 and sum.swings[1]==17 and Log.level(22)==nil)
real();press(T["log.level"]:format(23));assert(Rv.whole and texts():find("36",1,true) and texts():find(T["real.fights"]:format(2,"30 s"),1,true),texts())
''')
    drawn(vm,"niveau")
    # A player is never written down, neither is a short fight; what is hidden by the client is left out.
    vm.execute('''
battle{target={player=true,level=23,name="Kaelis",id=0},seconds=15,casts={1752},swings={[0]=5},spells=dealt{[6603]=100,[1752]=60}}
battle{target=boar,seconds=15,casts={1752},swings={[0]=5},spells=dealt{[6603]=100,[1752]=60},next={{player=true,level=23,name="Kaelis",id=0}}}
battle{target={pet=true,level=23,name="Mina",id=12},seconds=15,casts={1752},swings={[0]=5},spells=dealt{[6603]=100,[1752]=60}}
battle{target=boar,seconds=3,casts={1752},swings={[0]=1},spells=dealt{[6603]=30}}
assert(Log.count()==2,"a player, the pet of one, three seconds")
for _,r in ipairs(S.state.reviews) do assert(r.label~="Kaelis","a name in the list") end
-- Two fights in a row: the stroke that opens the second leaves while the first still waits for its meter.
battle{target=boar,seconds=9,casts={1752},swings={[0]=3},spells=dealt{[6603]=90,[1752]=60},quick=true}
shape=17;battle{target=boar,opener={8676},gap=.1,seconds=11,casts={1752},swings={[0]=4},spells=dealt{[6603]=100,[1752]=60,[8676]=130}};shape=nil
local last=Log.read(S.state.log.rows[#S.state.log.rows]);assert(last.casts[8676]==1 and last.casts[1752]==1 and last.total==290 and S.state.log.sheets[last.sheet]:find("form=17",1,true))
S.state.log.rows[4],S.state.log.rows[3]=nil,nil;Log.known=nil
-- The switch of the list and the one of the logbook are two questions.
S.state.noReview=true;local before=#S.state.reviews
grouped=true;battle{target=boar,seconds=12,casts={1752,1752},swings={[0]=5,[1]=7},spells=dealt{[6603]=180,[1752]=130}};grouped=nil
assert(Log.count()==3 and #S.state.reviews==before and Log.read(S.state.log.rows[3]).group==5)
S.state.noReview=nil;Log.set(false)
battle{target=boar,seconds=12,casts={1752},swings={[0]=5},spells=dealt{[6603]=180}};assert(Log.count()==3 and not Log.lastError)
Log.set(true)
-- The meter puts the blows of a pet among those of its master: they are told apart, and its name is not kept.
local own=dealt{[6603]=150,[1752]=90};own[3]={spellID=6603,totalAmount=70,creatureName="Mina"};own[4]={spellID=17253,totalAmount=44,creatureName="Mina"}
battle{target=boar,seconds=10,casts={1752},swings={[0]=4,[1]=3},spells=own,pet={17253,17253}}
local r=Log.read(S.state.log.rows[4]);assert(r.total==354 and r.spells[0]==150 and r.pet[0]==70 and r.pet[17253]==44 and r.petCasts[17253]==2 and not r.casts[17253],S.state.log.rows[4])
local rows=Rv.techniques(S.state.reviews[1]);assert(#rows==4 and rows[1].times==7 and rows[3].pet and rows[3].id==0 and not rows[3].times and rows[4].each==22)
real();assert(texts():find(T["real.ofPet"]:format(T["review.swings"]),1,true),texts())
-- The coats of his weapons through the function of today, without the old one: the same sheet, nothing written twice.
GetWeaponEnchantInfo=nil;C_PaperDollInfo={GetTemporaryEnchantmentInfo=function(slot) return slot==16 and {enchantID=323} or nil end}
battle{target=boar,seconds=10,casts={1752},swings={[0]=4},spells=dealt{[6603]=150}}
assert(Log.read(S.state.log.rows[5]).sheet==r.sheet and S.state.log.sheets[r.sheet]:find("323/",1,true));table.remove(S.state.log.rows)
table.remove(S.state.log.rows);Log.known=nil
''')
    # Nobody's name, no realm, no identifier, no date.
    held=" ".join(every(vm))+" "+vm.eval("(Log.text())")
    for word in ("Mock","Moi","Kaelis","Mina","Sanglier","Player-","Creature-","Coéquip","00FF"):assert word not in held,word
    assert not re.search(r"\d{9,}",held),held
    # The tool reads the text to copy, and the saved file, to the same numbers.
    text=vm.eval("(Log.text())")
    assert "\n" not in text and text.startswith("DeltaSim-carnet-1;"),text[:80]
    one=measures.parse(text)
    assert one["class"]=="ROGUE" and len(one["fights"])==3 and one["fights"][0]["total"]==822.5 and one["fights"][0]["sheet"]["numbers"]["ap"]==200
    saved=measures.saved(vm.eval('(function() local function w(v) if type(v)=="table" then local t={};for k,x in pairs(v) do t[#t+1]="["..(type(k)=="number" and k or string.format("%q",k)).."]="..w(x) end;return "{"..table.concat(t,",").."}" end;return type(v)=="string" and string.format("%q",v) or tostring(v) end;return "DeltaSimDB="..w(DeltaSimDB) end)()'))
    assert len(saved)==1 and [f["total"] for f in saved[0]["fights"]]==[f["total"] for f in one["fights"]],saved
    table=measures.spells(one["fights"])
    assert abs(table[1752]["each"]-(212.5+61+130)/6)<1e-6 and table[1752]["casts"]==6 and table[0]["casts"]==19+10+12,table
    print("Logbook: one line a fight, the opener, the sum of a level, no player, no name, the same numbers out of the game OK")

def helped():
    """What he carried in a real fight counts in its estimate: a blessing of his level, two bonuses that he got in the world. The first real return of this
    page: 26 seconds on a murloc five levels under him, 94 % of an estimate that left those two out."""
    vm=session("PALADIN",42,"retribution")
    vm.execute('S.state.talentString="05305210220001--05033001";S.read();mockDrain(60000)')
    vm.execute('''
S.beta.set(true);mockDrain(60000)
-- The client of that day: what lies on him, what he knows, and the names of all of it.
auras={}
C_UnitAuras={GetBuffDataByIndex=function(_,j) local id=auras[j];return id and {spellId=id,points={},sourceUnit="party1"} or nil end}
local names={[20473]="Horion sacré",[25902]="Horion sacré",[20116]="Consécration",[1280349]="Consécration",[22888]="Cri de ralliement",[460939]="Puissance",[10329]="Frappe sacrée",[20424]="Sceau",[20915]="Sceau"}
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return names[id] end
C_SpellBook=C_SpellBook or {};C_SpellBook.IsSpellKnown=function(id) return id==20473 or id==20116 or id==20915 end
murloc={level=37,id=1190,name="Murloc"}
Log.set(true)
function fight(list,casts)
 auras=list
 battle{target=murloc,seconds=26,casts=casts or {20116,20271,20271,20915,20116},swings={[0]=9},spells=dealt{[6603]=1900,[20424]=600,[1280349]=700,[20467]=620}}
 local r=S.state.reviews[1]
 real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();assert(not S.busy and r.model and not S.lastDrawError,S.lastDrawError)
 return r
end
local bare=fight({})
assert(bare.carried[1]==0 and bare.carried[3]==0 and not S.present.world(bare.snapshot.sheet.buffs))
local might=fight({19837,1032,2383})
local all=fight({19837,1032,2383,22888,460939})
MODELS={bare.model,might.model,all.model}
local b=all.snapshot.sheet
assert(all.carried[1]==2 and all.carried[3]==2 and b.buffs.greaterBlessingOfMight==19837 and b.buffs.devotionAura==1032 and b.buffs.rallyingCry==22888 and b.buffs.mightOfStormwind==460939 and b.lived)
-- 83 points of attack power at that rank, 140 more from the cry, a tenth of critical strikes, fifteen hundredths of haste, 300 points of health.
local function p(r) return M.build(r.snapshot.sheet,{duration=26,durationVariation=0,target=r.snapshot.target,rates={}}) end
local one,two,three=p(bare),p(might),p(all)
assert(two.ap-one.ap==83 and three.ap-two.ap==140 and math.abs(three.crit-one.crit-10)<1e-9 and math.abs(three.spellCrit-one.spellCrit-10)<1e-9 and three.sp-one.sp==80)
assert(two.hasteMult==one.hasteMult and math.abs(three.hasteMult/one.hasteMult-1.15)<1e-12 and math.abs(three.castHaste/one.castHaste-1.15)<1e-12)
-- The page names both, and the technique that he never used: a fact, with the name that the game gives it.
assert(S.lastDrawError==nil);local text=texts()
assert(all.advice and all.advice:find("Horion sacré",1,true) and text:find("Jamais lancé ici : Horion sacré",1,true),tostring(all.advice).." in "..text)
local said=all.advice;all.advice,all.warn,all.duration,all.busy=nil,nil,61,61;S.Draw();assert(texts():find("Cri de ralliement, Puissance",1,true),texts());all.advice,all.duration,all.busy=said,26,26;ALL=all
-- One that an older version kept does not say whether he had a bonus: the page says that first.
for _,language in ipairs({"fr","en"}) do
 speak(language);real();for j,r in ipairs(S.state.reviews) do if r==all then Rv.choose(j) end end
 local words=S.language.list[language];all.model,all.advice,all.warn=MODELS[3],nil,nil
 all.carried[3]=nil;S.Draw();assert(texts():find(words["real.unsaid"],1,true),texts());all.carried[3]=2
 -- Long names: both of them when they fit in two lines, how many there are otherwise.
 local short=names[22888];names[22888],names[460939]="Rallying Cry of the Dragonslayer","Might of Stormwind";all.duration,all.busy=61,61;S.Draw()
 local told=texts();assert(told:find(words["real.with"]:format("Might of Stormwind, Rallying Cry of the Dragonslayer"),1,true) or told:find(words["real.withMany"]:format(2),1,true),told)
 names[22888]="Sayge’s Dark Fortune of Damage, Rallying Cry of the Dragonslayer and more";S.Draw();assert(texts():find(words["real.withMany"]:format(2),1,true),texts())
 names[22888],names[460939]=short,"Puissance";all.duration,all.busy=26,26
end
speak("fr");real();for j,r in ipairs(S.state.reviews) do if r==all then Rv.choose(j) end end;S.Draw();Rv.compare();mockDrain(400000);S.Draw()
-- He used it: nothing to say. Neither when nobody knows what he used, nor of one that he has not learned.
local shock=fight({},{20473,20116,20915});assert(not shock.advice,shock.advice)
shock.casts=nil;Rv.compare();mockDrain(400000);assert(not shock.advice)
local known=C_SpellBook.IsSpellKnown;C_SpellBook.IsSpellKnown=function(id) return id==20116 end;assert(not fight({}).advice);C_SpellBook.IsSpellKnown=known
''')
    bare,might,every=vm.globals().MODELS.values()
    assert might>1.02*bare and every>1.3*might,(bare,might,every)
    vm.execute('for j,r in ipairs(S.state.reviews) do if r==ALL then Rv.choose(j) end end;S.Draw()');drawn(vm,"bonus")
    # In a raid these bonuses do nothing. A whole level is played with what each of its fights had: between the two.
    vm.execute('''
arena="raid";local r=fight({19837,22888,460939});arena=nil
assert(r.carried[1]==1 and r.carried[3]==0 and not r.snapshot.sheet.buffs.rallyingCry)
Log.clear();S.state.reviews={}
for _=1,2 do battle{target=murloc,seconds=26,casts={20116,20271,20915},swings={[0]=9},spells=dealt{[6603]=1900,[1280349]=700}} end
auras={19837,1032,22888,460939}
for _=1,2 do battle{target=murloc,seconds=26,casts={20116,20271,20915},swings={[0]=9},spells=dealt{[6603]=1900,[1280349]=700}} end
local sum=Log.level(42);assert(#sum.had==2 and sum.had[1][2]==52 and (sum.had[1][1]=="19837/1032/22888/460939" or sum.had[2][1]=="19837/1032/22888/460939"),sum.had[1][1])
real();Rv.whole=true;S.Draw();Rv.compare();mockDrain(800000);S.Draw();sum=Log.level(42)
assert(sum.model>1.1*MODELS[1] and sum.model<.95*MODELS[3],sum.model.." "..MODELS[1].." "..MODELS[3]);assert(not S.lastDrawError,S.lastDrawError)
-- A line of an older version does not say what he had: the page says so, and he fights as his preparation says.
for id,text in pairs(S.state.log.sheets) do S.state.log.sheets[id]=text:gsub(",on=[%d/:%-]+","") end;Log.known=nil
sum=Log.level(42);assert(#sum.had==1 and sum.had[1][1]=="");Rv.compare();mockDrain(800000);S.Draw();assert(Log.level(42).model and not S.lastDrawError)
Rv.whole=nil
-- The diagnosis tells how far the sheet of the client was from ours as the fight began: a blessing that nobody read shows there.
local base=M.build(r.snapshot.sheet,{duration=26,durationVariation=0,target=r.snapshot.target,rates={}})
UnitAttackPower=function() return base.ap+83,0,0 end;GetCritChance=function() return base.crit end;GetSpellCritChance=function() return base.spellCrit end
GetSpellBonusDamage=function() return base.sp end;UnitPowerMax=function() return base.mana end;UnitAttackSpeed=function() return base.mh.speed end
UnitStat=function(_,j) return 0,({base.strength,base.agility,0,base.intellect,base.spirit})[j] end
S.state.reviews={};auras={19837};battle{target=murloc,seconds=26,casts={20116},swings={[0]=9},spells=dealt{[6603]=1900}}
assert(S.checkup.text():find("carried 1+1+0",1,true) and S.checkup.text():find("gap ap:+83",1,true) and not S.checkup.text():find("gap ap:+83 ",1,true),S.checkup.text():match("last=[^;]+"))
''')
    print("What he carried: %.0f DPS with nothing, %.0f with a blessing of his level, %.0f with two bonuses of the world; never used, a whole level, a raid, the gap told OK"%(bare,might,every))

def paused():
    """The meter counts the whole fight, from the first blow of a friend or of a pet to the end of the last creature. What compares, with the estimate and with
    real players, is what he did while he fought: from his first gesture to his last one, without the long pauses. The number of the meter stays."""
    vm=session("PALADIN",42,"retribution")
    vm.execute('''
-- Four gestures two seconds apart, a pause, two more: 6 seconds and half a pause on each side, then 2 and 2.
local A=Rv.acting
assert(math.abs(A({0,2,4,6,20,22},3.5)-(8+4))<1e-9 and A({},3.5)==nil and A({5},3.5)==1.5)
assert(math.abs(A({0,2,4.5,7},3.5)-A({0,2,2.01,4.5,4.52,7},3.5))<1e-9,"a shot told twice is one gesture")
assert(math.abs(A({0,4,8},5)-12)<1e-9 and A({0,4,8},3.5)==4.5)
-- What his weapon takes is no pause: every weapon of the catalogue, struck without a break, counts for the whole fight, and a step of a second too.
local speeds={}
for _,i in pairs(DeltaSimCatalog.items) do if i.low and (i.speed or 0)>0 then speeds[i.speed]=true end end
local slowest=0
for speed in pairs(speeds) do
 slowest=math.max(slowest,speed)
 local plain,late={},{}
 for j=0,60 do local t=j*speed;if t<60 then plain[#plain+1]=t;late[#late+1]=t+(j%4==3 and 1 or 0) end end
 for _,list in ipairs({plain,late}) do assert(A(list,S.beta.pause(speed))>=.95*60,speed.." "..A(list,S.beta.pause(speed))) end
end
assert(slowest>=3.8 and S.beta.pause()==3.5 and S.beta.pause(2)==3.5 and math.abs(S.beta.pause(3.8)-5.3)<1e-9)
-- A poison of fifteen seconds fights for him, up to the end of the beast.
assert(math.abs(A({0,2},3.5,{{2,15}},100)-(17+17/6))<1e-9 and math.abs(A({0,2},3.5,{{2,15}},9)-(8+8/3))<1e-9)
S.beta.set(true);mockDrain(60000);Log.set(true)
ogre={level=42,id=1190,name="Ogre"}
local function fight(f) f.target=ogre;battle(f);local r=S.state.reviews[1];real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();assert(not S.busy and r.model and not S.lastDrawError,S.lastDrawError);return r end
local spells={[6603]=1000,[20424]=400,[20467]=300}
-- A friend began twelve seconds before him, and finished the beast alone.
local r=fight{seconds=36,late=12,early=8,casts={20271,20271},swings={[0]=6},spells=dealt(spells)}
assert(r.dps==1700/36 and r.busy>14 and r.busy<=17 and Rv.rate(r)==1700/r.busy,r.busy)
local told=texts()
assert(told:find(T["beta.acting"]:format(S.whole(1700/r.busy),math.floor(100*1700/r.busy/r.model+.5)),1,true) and told:find(T["real.acting"]:format("36 s",Rv.length(r.busy)),1,true) and told:find(S.whole(r.dps).."–"..S.whole(1700/r.busy),1,true),told)
drawnBusy=r.busy
-- What he shares says one thing: the seconds, the DPS and the share of the same time.
for _,language in ipairs({"fr","en"}) do
 speak(language);local said=S.share.fight(r);local list=S.language.list[language]
 assert(said:find(list["share.fight.part"]:format(Rv.digits(1700/r.busy),list["fight.seconds"]:format(math.floor(r.busy+.5))),1,true) and said:find(tostring(math.floor(100*1700/r.busy/(r.model or 1)+.5)),1,true) and not said:find("36",1,true),said)
end
speak("fr");real();Rv.choose(1);S.Draw()
''')
    drawn(vm,"pauses")
    vm.execute('''
-- He fought from one end to the other: one number, as before.
local whole=(function() battle{target=ogre,seconds=20,casts={20271,20271},swings={[0]=8},spells=dealt{[6603]=1500}};return S.state.reviews[1] end)()
assert(whole.busy==20 and Rv.rate(whole)==whole.dps)
-- The logbook keeps it after the blows, and the sum of a level is made of it.
local a=Log.read(S.state.log.rows[1]);assert(a.busy==math.floor(drawnBusy*100+.5)/100 and a.swings[0]==6 and a.swings[2]==0 and not a.swings[3],S.state.log.rows[1])
local sum=Log.level(42);assert(math.abs(sum.busy-(a.busy+20))<1e-9 and math.abs(Rv.rate(sum)-(1700+1500)/(a.busy+20))<1e-9)
-- A fight that says nothing of it (typed, or of an older version) has a share of the estimate, and no place among real players.
local old=S.state.reviews[1];old.busy,old.duration=nil,90;real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw()
assert(old.model and Rv.rate(old)==old.dps and not texts():find(T["beta.folk"]:format(T["folk.PALADIN"]),1,true),texts())
S.state.log.rows[1]=S.state.log.rows[1]:gsub("/[%d%.]+$","");Log.known=nil;assert(not Log.level(42).busy)
-- Two gestures in thirty seconds compare with nothing: a sentence says so, and no range of numbers.
battle{target=ogre,seconds=30,late=27,casts={20271},swings={[0]=1},spells=dealt{[6603]=800}}
local brief=S.state.reviews[1];assert(brief.busy<4 and select(2,Rv.rate(brief))==false);real();Rv.choose(1);S.Draw();press(T["real.compare"]);S.Draw()
local told=texts();assert(not brief.model and told:find(T["review.brief"]:format(math.floor(brief.busy+.5)),1,true) and not told:find("–"..S.whole(800/brief.busy),1,true) and not told:find(T["real.with"]:match("^%S+"),1,true),told)
Rv.error=nil
-- The longest lines keep what matters: which fight, and how long. The rest is under the mouse.
local function cut() S.Draw();for _,c in ipairs(S.layout()) do if c.text and c.text:find("…",1,true) and not c.text:find("^%s*…") then return c.text end end end
local long=S.state.reviews[2];long.duration,long.busy,long.scenario,long.label=674,449,nil,"Tout le niveau 42";long.model=nil;Rv.choose(2)
assert(not cut(),cut());assert(texts():find(T["real.brief"]:format("Tout le niveau 42",T["real.acting"]:format(Rv.length(674),Rv.length(449))),1,true),texts())
long.label="Ancient Guardian of the Sunken Temple";long.duration,long.busy=142,71;S.Draw()
assert(texts():find("Ancient Guardian[^…]*…, "..T["real.acting"]:format(Rv.length(142),Rv.length(71))),texts())
-- The slow hammer of a Paladin who does nothing else: nothing is cut. With a quick blade, the same blows are far apart.
battle{target=ogre,seconds=38,speed=3.8,swings={[0]=10},spells=dealt{[6603]=1500}};assert(S.state.reviews[1].busy==38,S.state.reviews[1].busy)
battle{target=ogre,seconds=38,speed=1.6,swings={[0]=10},spells=dealt{[6603]=1500}};assert(S.state.reviews[1].busy==15,S.state.reviews[1].busy)
-- At level 60 nothing is timed so: a boss lasts as long as its fight.
S.beta.set(false);assert(select(2,Rv.rate(whole))==false);S.beta.set(true)
''')
    text=vm.eval("(Log.text())");one=measures.parse(text)["fights"][:2];assert one[1]["busy"]==20 and one[0]["busy"] is None and one[0]["swings"]==[6,0,0],one[0]
    # A whole level of such fights says that it is an average.
    vm=session("PALADIN",42,"retribution")
    vm.execute('''
S.beta.set(true);mockDrain(60000);Log.set(true)
for _=1,3 do battle{target={level=42,id=1190,name="Ogre"},seconds=30,late=27,casts={20271},swings={[0]=1},spells=dealt{[6603]=800}} end
local sum=Log.level(42);assert(sum.fights==3 and sum.busy<12);real();Rv.whole=true;S.Draw();Rv.compare();S.Draw()
assert(not sum.model and texts():find(T["review.briefAll"]:format(math.floor(sum.busy/3+.5)),1,true),texts())''')
    # A pet has a time of its own, by its skills: sent first, it did not make him fight longer.
    vm=session("HUNTER",42)
    vm.execute('''
S.beta.set(true);mockDrain(60000)
assert(S.beta.lasting()[13552]==15 and not S.beta.lasting()[14283] and S.beta.pause()==3.5)
local pet={{spellID=75,totalAmount=900},{spellID=6603,totalAmount=800,creatureName="Mina"},{spellID=16828,totalAmount=100,creatureName="Mina"}}
battle{target={level=42,id=1190,name="Ogre"},seconds=30,late=14,casts={75,75,14284,13552},swings={[2]=5},spells=pet,pet={16828,16828,16828,16828,16828,16828,16828,16828}}
local r=S.state.reviews[1];assert(r.busy>12 and r.busy<19 and r.petBusy==30 and math.abs(Rv.rate(r)-(900/r.busy+900/30))<1e-9,r.busy.." "..tostring(r.petBusy))
real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();assert(r.model and not S.lastDrawError,S.lastDrawError)
for _,v in ipairs(Rv.techniques(r)) do if v.pet and v.id==0 then assert(math.abs(v.real-800/30)<1e-9) elseif v.id==75 then assert(math.abs(v.real-900/r.busy)<1e-9) end end
-- Two skills in thirty seconds time nothing: the whole fight does.
battle{target={level=42,id=1190,name="Ogre"},seconds=30,casts={75,14284},swings={[2]=9},spells=pet,pet={16828,16828}}
assert(not S.state.reviews[1].petBusy)''')
    # The meter gives the damage of a wand under the shot of a Hunter: one line with the wand of the estimate, not two.
    vm=session("PRIEST",25,"shadow")
    vm.execute('''
S.state.talentString=learn("shadow",25);reread();S.beta.set(true);mockDrain(60000)
battle{target={level=25,id=1190,name="Ogre"},seconds=30,casts={5019,5019,5019,5019,5019,589,8092},swings={[2]=5},spells=dealt{[75]=500,[589]=120,[8092]=90}}
real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw()
local r=S.state.reviews[1];assert(r.model,"nothing beside")
local n=0;for _,v in ipairs(Rv.techniques(r)) do assert(v.id~=75);if v.id==5019 then n=n+1;assert(v.times==5 and v.real>15 and (v.model or 0)>0,tostring(v.model)) end end
assert(n==1,n)''')
    print("A friend first, a pet first, a pause, an end without him: what he did while he fought compares, the number of the meter stays OK")
def dungeon():
    """At level 60, a fight that is no boss of a raid is played against the creature that was there, for the time when he fought, without what he
    kept for a boss. Its rows add up to its estimate, a shock is not missed by who casts another one, and a totem is no pet."""
    names={10414:"Horion de terre",10448:"Horion de flammes",17364:"Frappe-tempête",15208:"Éclair",8042:"Horion de terre",8050:"Horion de flammes",8056:"Horion de givre",10581:"Totem de magma",425336:"Rage du long-voyant"}
    for token,role in (("SHAMAN","enhancement"),("ROGUE",None),("MAGE","fire")):
        vm=session(token,60,role);vm.globals().NAMES=vm.table_from(names)
        vm.execute('''
if S.roles.now then S.state.talentString=learn(S.roles.now.key,60);reread() else
 -- A Rogue: the first build that his weapons allow.
 for j=1,6 do S.state.talentString=DeltaSimCharacter.TalentString(DeltaSimProfiles.preset(j,false,"Human").talents);reread();if not DeltaSimProfiles.build(S.loot.baseline(),DeltaSimDB).error then break end end
end
Log.set(true);mockDrain(60000);grouped=true
C_Spell=C_Spell or {};local heard=C_Spell.GetSpellName;C_Spell.GetSpellName=function(id) return NAMES[id] or heard and heard(id) end
local brute={level=58,rank="elite",id=7,name="Brute"}
local casts=S.class.key=="SHAMAN" and {10414,15208,17364,10414,15208,17364,10414,15208,17364,10414,15208,17364} or {1752,1752,1752,1752,1752,1752,1752,1752,1752,1752}
local spells=dealt{[6603]=9000,[casts[1]]=6000}
if S.class.key=="SHAMAN" then spells[#spells+1]={spellID=10581,totalAmount=2700,creatureName="Totem de magma"} end
local fought=S.encounter and DeltaSimDB.target.level
local function fight(more) local f={target=brute,seconds=77,early=23,casts=casts,swings={[0]=22},spells=spells};for k,v in pairs(more or {}) do f[k]=v end;battle(f);return S.state.reviews[1] end
local function compared(r) real();Rv.choose(1);S.Draw();Rv.compare();mockDrain(900000);S.Draw();assert(not S.lastDrawError and not Rv.error and r.model,S.lastDrawError or Rv.error);return r end
local r=compared(fight())
assert(r.common and r.snapshot.target.level==58 and not r.snapshot.target.front and r.busy>50 and r.busy<58,tostring(r.busy).." "..r.snapshot.target.level)
local rate,known=Rv.rate(r);assert(known and rate>1.3*r.dps,rate.." "..r.dps)
assert(r.scenario==T["beta.foe"]:format(58) and texts():find(r.scenario,1,true),r.scenario)
assert(texts():find(T["real.acting"]:format("77 s",math.floor(r.busy+.5).." s"),1,true),texts())
-- What the estimate counts has its row, but for a powder or a toy of an engineer.
local sum=0;for _,v in ipairs(Rv.techniques(r)) do sum=sum+(v.model or 0) end
assert(math.abs(sum-r.model)<.025*r.model,sum.." of "..r.model)
if S.class.key=="SHAMAN" then
 assert(not (r.advice or ""):find("Horion",1,true),r.advice)
 assert(texts():find("Totem de magma",1,true) and not texts():find("(familier)",1,true))
 -- What he used there counts, what he kept does not.
 local plain=r.model;casts[#casts+1]=425336
 r=compared(fight());assert(r.model>1.05*plain,r.model.." "..plain)
 casts[#casts]=nil
end
-- Alone, he has it in front of him.
grouped=false;r=fight();assert(r.common and r.snapshot.target.front);grouped=true
-- Too short a part of it says nothing.
r=fight{seconds=30,early=23};Rv.choose(1);Rv.compare();assert(not r.model and Rv.error==T["review.brief"]:format(math.floor(r.busy+.5)),Rv.error)
-- A boss lasts as long as its fight does, and the one of a raid is the one of the page, as is the fight of a whole raid.
boss=true;mockEvent("ENCOUNTER_START",1,"Un boss",1,5);r=compared(fight());mockEvent("ENCOUNTER_END",1,"Un boss",1,5,1)
assert(not r.common and r.boss and not select(2,Rv.rate(r)))
raided=true;r=fight();assert(not r.common and r.snapshot.target.level==DeltaSimDB.target.level);raided=false
-- A creature far below him compares with nothing of its own.
r=fight{target={level=31,rank="normal",id=8,name="Rat"}};assert(not r.common)
-- A training dummy stands for the boss of the page.
grouped=false;r=fight{target={level=63,rank="elite",id=9,name="Mannequin"}};assert(not r.common and r.snapshot.target.level==DeltaSimDB.target.level);grouped=true
''',name="dungeon "+token)
    print("Level 60 out of a raid: the creature that was there, the time when he fought, what he used, every row OK")
def off():
    """What he puts on himself and had not as the fight began: said with what the estimate gets from it, alone or beside the fights of a whole level. Never when the
    client hid it, when he put it on during the fight, when somebody else gave it, nor for a fight of before."""
    for token,level,role,cast,mine,other in (("HUNTER",40,None,75,14319,None),("WARRIOR",40,"fury",1680,11549,11549),("DRUID",40,"cat",9849,8907,8907),("SHAMAN",40,"enhancement",17364,None,None)):
        vm=session(token,level,role);g=vm.globals();g.cast,g.mine,g.other=cast,mine,other
        said=vm.execute('''
if S.sheet.needsTalents or not next(S.live.talents) then
 local t={}
 for i,step in ipairs(S.companion.steps(DeltaSimCharacter.ParseTalentString(S.companion.builds(true)[1].code),{},nil)) do if i<=level-9 then t[step.talent.key]=step.rank end end
 S.state.talentString=DeltaSimCharacter.TalentString(t);S.read()
end
S.beta.set(true);Log.set(true);mockDrain(60000)
C_SpellBook=C_SpellBook or {};local knows=true;C_SpellBook.IsSpellKnown=function() return knows end
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) return "Technique "..id end
auras,from,hides={},"player",false
C_UnitAuras={GetBuffDataByIndex=function(_,j) if hides then error("secret") end;local id=auras[j];return id and {spellId=id,points={},sourceUnit=from} or nil end}
local weapon;C_PaperDollInfo=C_PaperDollInfo or {};C_PaperDollInfo.GetTemporaryEnchantmentInfo=function(slot) if slot==16 and weapon then return {enchantID=weapon} end end
local first=({HUNTER=13165,WARRIOR=6673,DRUID=1126,SHAMAN=8232})[S.class.key]
local ogre={level=40,id=1190,name="Ogre"}
-- Every technique that the estimate gets something from was used: only what was off is left to say.
local all={};for _,id in ipairs(S.beta.learned()) do all[#all+1]=id end
local own={};for _,rows in pairs({DeltaSimHunterRanks or DeltaSimWarriorRanks or DeltaSimCasterRanks,DeltaSimStrikeRanks}) do for word,list in pairs(rows) do if ({aspect=1,trueshot=1,shout=1,markOfTheWild=1,windfury=1,flametongue=1,rockbiter=1,frostbrand=1})[word] then for _,q in ipairs(list) do own[q[1]]=true end end end end
local casts={};for _,id in ipairs(all) do if not own[id] then casts[#casts+1]=id end end;for _,id in ipairs({3045,19574,12328}) do casts[#casts+1]=id end
local function fight(more,during) local list={};for _,id in ipairs(casts) do list[#list+1]=id end;list[#list+1]=more;battle{target=ogre,seconds=40,gap=9,during=during,casts=list,swings={[0]=14,[2]=token=="HUNTER" and 14 or nil},spells=dealt{[6603]=3000}};return S.state.reviews[1] end
local function told(r) real();Rv.choose(1);Rv.whole=nil;S.Draw();Rv.compare();mockDrain(400000);S.Draw();assert(not S.lastDrawError and r.model,S.lastDrawError or S.review.error);return r.advice end
local function names(r,id) for _,one in ipairs(r.off or {}) do if one==id then return true end end return false end
-- Off from one end to the other.
local r=fight();assert(names(r,first));local text,lost=told(r)
assert(text and text==T["review.off"]:format("Technique "..first,text:match("(%d+) DPS") or "?"),text)
lost=tonumber(text:match("(%d+) DPS"));assert(lost>=2,text)
-- The number is that of the same fight without it.
local d={duration=40,durationVariation=0,target=r.snapshot.target,rates={}};local x=M.copy(r.snapshot.sheet);local y=M.copy(x);S.beta.without(y,first)
local function dps(b) local p=M.build(b,d);S.beta.played(p,r.casts,nil,r.petCasts);return DeltaSimEngine.Run(p,3000,5).dps end
assert(math.abs(dps(x)-dps(y)-lost)<=1+.1*lost,dps(x).." "..dps(y).." "..lost)
-- The page says it on two lines, whole, in both languages.
for _,language in ipairs({"en","fr"}) do speak(language);real();Rv.choose(1);S.Draw();Rv.compare();mockDrain(400000);S.Draw();assert(texts():find(T["review.off"]:format("Technique "..first,S.whole(lost)),1,true),texts()) end
-- On him, or on his weapon: nothing to say. Put on during the fight: neither. By somebody else: neither.
local function on(who) auras,from={mine},who or "player";weapon=not mine and 283 or nil end
on();assert(not names(fight(),first));auras,weapon={},nil
assert(not names(fight(mine or 16362),first))
if other then
 on("party1");assert(not names(fight(),first));auras={}
 -- The friend gives it once the fight has begun: nobody can tell how long he went without. Nor when the client hides the end.
 assert(not names(fight(nil,function() on("party1") end),first));auras={}
end
assert(fight(nil,function() hides=true end).off==nil);hides=false
-- The shout of the last rank has a name of its own on a sheet.
if S.class.key=="WARRIOR" then auras,from={25289},"party1";assert(not names(fight(),first));auras={} end
-- The client hid it as the fight began: nobody knows.
hides=true;mockCombat=true;assert(fight().off==nil);hides=false
-- One that he does not know is no advice.
knows=false;assert(not names(fight(),first));knows=true
-- A whole level: in how many of the fights that say it. A line of before says nothing.
real();Rv.whole=true;S.Draw();local sum=Log.level(40);assert(sum.asked==sum.fights-2 and sum.offIn[first]==1,sum.asked.." "..sum.fights.." "..tostring(sum.offIn[first]))
for _=1,6 do fight() end;sum=Log.level(40);assert(sum.offIn[first]==7 and sum.fights==sum.asked+2)
real();Rv.whole=true;S.Draw();Rv.compare();mockDrain(900000);S.Draw();sum=Log.level(40)
assert(sum.advice and sum.advice==T["review.offSome"]:format("Technique "..first,7,sum.advice:match("(%d+) DPS")) and texts():find(sum.advice,1,true),sum.advice)
-- Once all of them say it, they are counted.
local rows={};for _,row in ipairs(S.state.log.rows) do if S.state.log.sheets[tonumber(row:match("^%d+"))]:find(",off=",1,true) then rows[#rows+1]=row end end
S.state.log.rows=rows;Log.known=nil;S.Draw();Rv.compare();mockDrain(900000);S.Draw();sum=Log.level(40)
assert(sum.asked==sum.fights and sum.advice==T["review.offIn"]:format("Technique "..first,7,sum.asked,sum.advice:match("(%d+) DPS")) and texts():find(sum.advice,1,true),sum.advice)
for id,line in pairs(S.state.log.sheets) do S.state.log.sheets[id]=line:gsub(",off=[%d/%-]+","") end;Log.known=nil;assert(Log.level(40).asked==0 and #Log.level(40).off==0)
assert(S.checkup.text():find(", off "..first,1,true),S.checkup.text():match("last=[^;]+"))
return lost.." DPS of "..S.whole(r.model)''')
        print("%s level %d without what he puts on himself: %s, told by the fight and by the level OK"%(token,level,said))
        if token=="HUNTER":drawn(vm,"faucon")

def rival():
    """Against another player: his numbers, and nothing beside them. No estimate, no real players, no name of the other one, and not a line in the book."""
    for token,level,role in (("PALADIN",43,"retribution"),("ROGUE",60,None)):
        vm=session(token,level,role)
        vm.execute('''
if S.live.level<60 then S.beta.set(true) end;Log.set(true);mockDrain(60000)
local foe,cat,wolf={level=44,id=2,name="Zorglub",player=true},{level=44,id=3,name="Minouche",pet=true},{level=44,id=5,name="Loup"}
local function fight(who,more) battle{target=who,next=more,seconds=30,gap=9,casts={20271,1752},swings={[0]=9},spells=dealt{[6603]=1500,[20271]=600}};return S.state.reviews[1] end
local function page(r) real();Rv.choose(1);S.Draw();assert(not S.lastDrawError,S.lastDrawError);return texts() end
-- A duel, a creature that belongs to somebody, then a creature that a player disturbs.
for j,one in ipairs({{foe},{cat},{wolf,{foe}}}) do speak("fr")
 local n,r=Log.count(),fight(one[1],one[2]);assert(r.rival and r.label==T["review.rival"] and Log.count()==n,j)
 for _,language in ipairs({"en","fr"}) do speak(language)
  local text=page(r);assert(text:find(r.label,1,true) and text:find(T["real.rival"]:sub(1,30),1,true) and not text:find("%",1,true),text)
  assert(not text:find(T["real.compare"],1,true) and not text:find(T["real.again"],1,true),text)
 end
 Rv.compare();mockDrain(400000);assert(not r.model and not Rv.error,Rv.error)
end
-- Nothing of the other one is kept, nowhere.
local function names(v,seen) if type(v)=="string" then assert(not v:find("Zorglub",1,true) and not v:find("Minouche",1,true),v) elseif type(v)=="table" and not seen[v] then seen[v]=true;for k,x in pairs(v) do names(k,seen);names(x,seen) end end end
names(DeltaSimDB,{});assert(not S.checkup.text():find("Zorglub",1,true))
-- A creature alone still compares.
local n,r=Log.count(),fight(wolf);assert(not r.rival and r.label=="Loup" and Log.count()==n+1);page(r)
if S.live.level<60 then press(T["real.compare"]);mockDrain(900000);assert(r.model,Rv.error) end
''')
    print("Against another player: his own numbers, no estimate, no name, no line in the book OK")

def claimed():
    """An ability is only asked of who learned it, under its own name in both languages, and never one that waits for an enemy whose life is low."""
    vm=session("WARRIOR",50,"fury")
    vm.execute('''
S.beta.set(true);mockDrain(60000)
local names={[20662]="Execute",[11567]="Heroic Strike",[23894]="Bloodthirst",[1680]="Whirlwind",[12328]="Death Wish"}
C_Spell=C_Spell or {};C_Spell.GetSpellName=function(id) for own,name in pairs(names) do if own==id then return name end end end
C_SpellBook=C_SpellBook or {};known={};C_SpellBook.IsSpellKnown=function(id) return known[id]==true end
for id in pairs(names) do known[id]=true end
for _,row in ipairs(DeltaSimWarriorRanks.execute or {}) do known[row[1]]=true;names[row[1]]="Execute" end
local function fight(casts) battle{target={level=50,id=1190,name="Ogre"},seconds=40,casts=casts,swings={[0]=14},spells=dealt{[6603]=2000}};real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();return S.state.reviews[1] end
local r=fight({6673});local heavy;for _,v in ipairs(Rv.techniques(r)) do if v.id==20662 then heavy=v.model end end
assert(heavy and heavy>=.08*r.model,"the estimate counts on Execute");assert(r.advice and not r.advice:find("Execute",1,true),r.advice)
local all={6673};for id in pairs(names) do if id~=20662 and names[id]~="Execute" then all[#all+1]=id end end;assert(not fight(all).advice,S.state.reviews[1].advice)
''')
    # The powers of two minutes and more: learned, or not a word. Each of them has its name in both languages when the client gives none.
    vm=session("HUNTER",25)
    said=vm.execute('''
S.beta.set(true);mockDrain(60000);C_SpellBook=C_SpellBook or {};known={}
C_SpellBook.IsSpellKnown=function(id) return known[id]==true end
local function fight() battle{target={level=25,id=1190,name="Ogre"},seconds=40,casts={75},swings={[2]=16},spells=dealt{[75]=2000}};real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();return S.state.reviews[1].advice end
local before=fight();known[3045]=true;return tostring(before)..";"..tostring(fight())''')
    assert said=="nil;"+vm.eval('T["review.unused"]:format(T["review.spell.3045"])'),said
    seen=0
    for token in ("MAGE","PRIEST","WARLOCK","SHAMAN","DRUID","SHAMAN.enhancement","DRUID.cat"):
        import modules
        vm=modules.load(token)
        for q in (vm.eval("DeltaSimClasses.active.combat.cooldowns") or vm.table()).values():
            for language in ("fr","en"):assert vm.eval("DeltaSim.language.list")[language]["review.spell.%d"%q[1]],(token,q[1],language);seen+=1
    assert seen>=14,seen
    print("What is asked of him: learned, named in both languages, never what waits for a low life OK")
def full():
    """The oldest fights leave, their sheets too; the text holds in a request; a damaged file breaks nothing; one click empties."""
    vm=session("ROGUE",23)
    vm.execute('''
real();Log.set(true)
for i=1,Log.KEPT+30 do
 if i%40==0 then local ap=UnitAttackPower;UnitAttackPower=function() return 180+i,0,0 end end
 battle{target=boar,seconds=10+i%7,casts={1752,1752,2098},swings={[0]=4,[1]=6},spells=dealt{[6603]=200+i,[1752]=120,[2098]=70}}
end
assert(Log.count()==Log.KEPT and #S.state.reviews==10)
local n=0;for _ in pairs(S.state.log.sheets) do n=n+1 end;assert(n<=12,n)
for _,row in ipairs(S.state.log.rows) do local r=Log.read(row);assert(r and S.state.log.sheets[r.sheet]) end
local text,kept=Log.text();assert(#text<=Log.LIMIT and kept==Log.KEPT,kept.." "..#text)
Log.LIMIT=9000;text,kept=Log.text();assert(#text<=9000 and kept<Log.KEPT and kept>20);Log.LIMIT=60000
real();press(T["log.copy"]);assert(Rv.copy and texts():find(T["log.where"],1,true) and texts():find(Log.PLACE,1,true))
''')
    drawn(vm,"copier")
    vm.execute('''
-- What a damaged file may hold.
local broken=M.copy(S.state.log);broken.rows[5]="n'importe quoi";broken.rows[6]=12;broken.sheets[99]=false;broken.sheets.x="y";S.state.log=broken;Log.known=nil
S.Draw();assert(not S.lastDrawError and Log.level(23) and Log.count()==Log.KEPT-2 and #(Log.text())>1000,S.lastDrawError)
S.state.log={on=true,rows="x",sheets=3};Log.known=nil;S.Draw();assert(not S.lastDrawError and Log.count()==0 and Log.text()=="")
battle{target=boar,seconds=10,casts={1752},swings={[0]=4},spells=dealt{[6603]=200,[1752]=120}};assert(Log.count()==1 and not Log.lastError,Log.lastError)
real();press(T["log.copy"]);press(T["log.clear"]);assert(Log.count()==1);press(T["real.sure"]);assert(Log.count()==0 and Log.on() and not Rv.copy)
''')
    print("Logbook: full, cut to the size of a request, damaged, emptied OK")

def since():
    """What he wants to send is what he just did: the fights since he logged in, and all of them for who asks. A reload is no new login."""
    vm=session("ROGUE",23)
    vm.execute('''
real();Log.set(true)
function fight(n) for i=1,n do battle{target=boar,seconds=10+i%5,casts={1752},swings={[0]=4},spells=dealt{[6603]=200+i,[1752]=120}} end end
local function login(first,reload) mockEvent("PLAYER_ENTERING_WORLD",first,reload) end
function sent(all) local text,n=Log.text(all);local seen=select(2,text:gsub(" C%d+;",""));assert(seen==n and tonumber(text:match("^[^;]*;[^;]*;[^;]*;[^;]*;(%d+)"))==n,n);return n end
-- A book of before says nothing of it: all of them, and no button. It begins at its next fight, even when a reload brought this version.
fight(5);S.state.log.from=nil;assert(not Log.session() and sent()==5);login(false,true);fight(1);assert(Log.session()==1 and sent()==1)
-- He logs in: until he fights, still those of before. Then the new ones alone.
login(true,false);assert(sent()==1);fight(4);assert(Log.session()==4 and sent()==4 and sent(true)==10)
-- A loading screen, then a reload of the window: the same session.
login(false,false);fight(1);login(false,true);fight(2);assert(Log.session()==7 and sent()==7)
login(true,false);assert(Log.session()==7,"the last ones, as long as he has not fought");fight(3);assert(sent()==3 and sent(true)==16)
local one,all=S.text("log.session",3),S.text("log.every",16)
real();press(T["log.copy"]);assert(texts():find(one,1,true) and texts():find(all,1,true),texts());press(all);assert(Rv.every);press(one);assert(not Rv.every)
''')
    drawn(vm,"copier-session")
    vm.execute('''
-- The oldest ones leave: the count follows. A damaged number is none.
local keep=Log.KEPT;Log.KEPT=12;fight(2);assert(Log.count()==12 and Log.session()==5 and sent()==5);fight(9);assert(Log.count()==12 and not Log.session() and sent()==12);Log.KEPT=keep
for _,odd in ipairs({"x",-4,1e9,{}}) do local broken=M.copy(S.state.log);broken.from=odd;S.state.log=broken;Log.known=nil;assert(sent()>0);S.Draw();assert(not S.lastDrawError) end
Log.clear();assert(Log.text()=="" and not Log.session())
''')
    print("The text to copy: the last session first, a loading screen and a reload change nothing, all of them on demand OK")

def handled():
    """A fight is played with the skill that he had there, and the page says what a full one would do. A Paladin who took a mace at 176 of 225 did half of
    what a full skill does (30 December 2026)."""
    vm=session("PALADIN",42,"retribution")
    vm.execute('S.state.talentString="05305210220001--05033001";S.read();mockDrain(60000)')
    vm.execute('''
S.beta.set(true);mockDrain(60000);RANK=165
C_SkillInfo={GetSkillLineInfoByID=function(id) return {name="ligne "..id,rank=RANK,maxRank=210,modifier=0} end}
local function skill(n) RANK=n;mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000) end
local own=assert(DeltaSimCatalog.items[S.live.gear[16]],"no weapon");assert(own.low)
murloc={level=42,id=1190,name="Murloc"}
local function fight()
 battle{target=murloc,seconds=26,casts={20271,20271},swings={[0]=9},spells=dealt{[6603]=300,[20467]=620}}
 local r=S.state.reviews[1];real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(400000);S.Draw();assert(not S.busy and r.model and not S.lastDrawError,S.lastDrawError);return r
end
skill(165);local late=fight()
assert(late.snapshot.sheet.lack[16]==45 and late.advice and late.advice:find("165/210",1,true) and late.advice:find("maximum",1,true) and texts():find("165/210",1,true),tostring(late.advice))
-- Kept with the fight: once his skill is full, the same fight is worth the same.
local before=late.model;skill(210);Rv.compare();mockDrain(400000);assert(math.abs(late.model-before)<.02*before and late.advice:find("165/210",1,true),late.advice)
local whole=fight();assert(not whole.snapshot.sheet.lack and not (whole.advice or ""):find("/210",1,true) and before<.75*whole.model,before.." "..whole.model)
-- A few points are no news, and count.
skill(203);local near=fight();assert(near.snapshot.sheet.lack[16]==7 and not (near.advice or ""):find("/210",1,true) and near.model<=whole.model)
-- What a piece is worth never asks for his skill.
assert(not S.loot.baseline().lack)
-- A creature far under him: nothing is lost there.
skill(165);murloc={level=33,id=1190,name="Murloc"};local low=fight();assert(low.snapshot.sheet.lack[16]==45 and low.model>1.3*before,low.model.." "..before)
print(("165 of 210: %.0f DPS, full: %.0f; on a creature of level 33: %.0f"):format(before,whole.model,low.model))
''')
    print("A real fight is played with the skill of its weapon, and says what a full one would do OK")

def way():
    """The real DPS level after level and weapon by weapon: the sums of the fights themselves, a margin that holds, and
    nothing claimed that a few fights cannot say."""
    vm=session("ROGUE",23)
    vm.execute('''
-- Fights that wander around what a level brings. The same luck each time.
math.randomseed(5)
fought={}
function many(level,n,dps,weapon)
 mockLevel=level;S.live.level=level
 if weapon then worn[16]=weapon;reread();S.live.level=level end
 fought[level]=fought[level] or {}
 for _=1,n do
  local seconds=12+math.random(0,14);local total=math.floor(seconds*dps*(.7+.6*math.random()))
  table.insert(fought[level],{seconds,total,worn[16]})
  battle{target=boar,seconds=seconds,casts={1752,1752},swings={[0]=6,[1]=8},spells=dealt{[6603]=math.floor(total*.6),[1752]=total-math.floor(total*.6)}}
 end
end
real();Log.set(true)
assert(#Log.levels()==0 and not Log.here() and S.essentialModel().subtitle==T["bar.facts"])
many(20,2,30);assert(not Log.here(),"two fights say nothing")
many(20,14,30);many(21,3,33);many(22,12,34);many(23,9,36,2140);many(23,8,46,10823)
S.Draw()''')
    lua=vm.globals()
    # The margins again, out of the addon: from the fights left out one after the other.
    for level in (20,21,22,23):
        rows=[(q[1],q[2]) for q in lua.fought[level].values()];n=len(rows)
        dps=sum(t for _,t in rows)/sum(d for d,_ in rows)
        left=[(sum(t for _,t in rows)-t)/(sum(d for d,_ in rows)-d) for d,t in rows];mean=sum(left)/n
        margin=1.96*((n-1)/n*sum((x-mean)**2 for x in left))**.5
        one=next(q for q in vm.eval("Log.levels()").values() if q.level==level)
        assert one.fights==n and abs(one.dps-dps)<1e-9 and abs(one.margin-margin)<.06*margin,(level,n,one.margin,margin)
    vm.execute('''
local here=Log.here();assert(here.fights==17 and S.essentialModel().subtitle:find(Rv.digits(here.dps),1,true) and S.essentialModel().subtitle:find("17",1,true))
local sum=Log.level(23);assert(#sum.weapons==2 and sum.weapons[1].id==10823 and sum.weapons[1].fights==8 and sum.weapons[2].id==2140 and sum.weapons[2].fights==9)
real();Rv.whole=true;S.Draw();assert(texts():find(T["log.weapons"],1,true) and not S.lastDrawError,S.lastDrawError)''')
    drawn(vm,"armes")
    vm.execute('''
assert(S.history.kind()=="level");SlashCmdList.DELTASIM("progression");mockDrain(2000)
S.history.real=true;S.Draw();assert(S.essential.past and not S.lastDrawError,S.lastDrawError)
assert(texts():find(T["history.dpsNow"]:format(23),1,true) and texts():find(T["history.dpsUnit"],1,true),texts())''')
    drawn(vm,"chemin")
    # The oldest fights leave, the way stays.
    vm.execute('''
Log.KEPT=10;many(23,3,40);assert(Log.count()==10 and #Log.levels()==4 and Log.levels()[1].fights==16 and Log.levels()[4].fights==20 and Log.level(20)==nil)
S.Draw();assert(not S.lastDrawError)''')
    print("Way: a DPS a level and a weapon, the margins again out of the addon, kept when the fights leave OK")

def healer():
    """Who heals reads what he healed: of use only, cast by cast, what is left of his mana. Alone, he reads his blows. In the logbook the two never mix."""
    vm=session("PRIEST",38,"holy")
    vm.execute('''
friend={name="Coéquipière",player=true,friend=true,id=1,level=38,target={level=37,id=4287,rank="elite",name="Myrmidon"}}
real();Log.set(true);grouped=true
assert(texts():find(T["healed.how"],1,true) and not texts():find("DPS",1,true),texts())
battle{target=friend,seconds=40,mana=41,casts={6064,6064,2053,6076,1240720},spells=dealt{[585]=90},heals=dealt{[6064]=1300,[2053]=300,[6076]=420,[1240723]=700,[15290]=20}}
local r=S.state.reviews[1]
assert(r.heals and r.total==2740 and math.abs(r.dps-68.5)<1e-9 and r.label=="Myrmidon" and r.left==.41 and not r.spells[585] and not r.model and not r.snapshot)
S.Draw();local by={};for _,v in ipairs(Rv.techniques(r)) do by[v.id]=v end
assert(by[6064].times==2 and by[6064].each==650 and by[1240723].times==1 and by[1240723].each==700 and not by[15290].times)
local text=texts()
for _,word in ipairs({"HPS",T["healed.each"],T["healed.left"]:format(41),T["healed.only"]:sub(1,40)}) do assert(text:find(word,1,true),word.." in "..text) end
assert(not text:find("DPS",1,true) and not text:find(T["real.compare"],1,true) and not text:find(T["real.type"],1,true),text)
Rv.compare();assert(not S.busy and not r.model)
-- Alone against a creature he strikes more than he heals: that is what the fight was.
grouped=false
battle{target=boar,seconds=20,mana=80,casts={585},spells=dealt{[585]=600},heals=dealt{[6076]=80}}
local own=S.state.reviews[1];assert(not own.heals and own.total==600 and not own.left)
-- What the meter gave of his heals is told by the diagnosis, even when the fight is read by its blows; and that it gave nothing.
assert(own.healed[1]==80 and S.checkup.text():find("healed 80 over 0",1,true),S.checkup.text():match("last=[^;]+"))
S.Draw();text=texts();assert(text:find("68 HPS",1,true) or text:find("69 HPS",1,true),text);assert(text:find("30 DPS",1,true) and text:find(T["real.low"]:sub(1,40),1,true))
-- Nothing of him at all.
battle{target=boar,seconds=20,spells={}};assert(#S.state.reviews==2)
-- A book of blows alone tells his blows, even when he heals.
local heals=S.state.log.heals;S.state.log.heals={};assert(Log.levels()[1].total==600 and not Log.heals());S.state.log.heals=heals;assert(Log.levels()[1].total==2740 and Log.heals())
-- The book: one line for each, the healed one apart, his foe the one that his friend looks at.
assert(Log.count()==2 and S.state.log.rows[1]:find("^s%d+;37;elite;4287;") and not S.state.log.rows[2]:find("^s"),S.state.log.rows[1])
local a,b=Log.read(S.state.log.rows[1]),Log.read(S.state.log.rows[2]);assert(a.heals and a.spells[1240723]==700 and a.casts[1240720]==1 and not b.heals)
assert(S.state.log.sheets[a.sheet]:find("heal=61",1,true))
assert(Log.level(38,true).total==2740 and Log.level(38,true).heals and #Log.level(38,true).weapons==0 and Log.level(38).total==600)
for _=1,3 do battle{target=friend,seconds=30,mana=20,casts={6064},spells={},heals=dealt{[6064]=2100}} end
Rv.whole=true;S.Draw();text=texts();assert(text:find(T["log.level"]:format(38),1,true) and text:find(T["healed.spread"]:sub(1,3),1,true) and text:find("HPS",1,true) and Log.here().fights==4)
assert(#Log.levels()==1 and Log.levels()[1].total==9040);S.roles.choose("shadow");assert(Log.levels()[1].total==600 and Log.here()==nil);S.roles.choose("holy")
Rv.whole=nil
-- Neither an enemy player that a friend looks at, nor a battleground where he looks at friends alone.
friend.target={level=38,player=true,name="Ennemi"};local n=Log.count();battle{target=friend,seconds=30,casts={6064},spells={},heals=dealt{[6064]=900}};assert(Log.count()==n)
friend.target=nil;arena="pvp";battle{target=friend,seconds=30,casts={6064},spells={},heals=dealt{[6064]=900}};assert(Log.count()==n);arena=nil
assert(S.share.fight(r):find("68 de soins par seconde",1,true) or S.share.fight(r):find("69 de soins par seconde",1,true),S.share.fight(r));assert(not S.share.fight(r):find("DPS",1,true))
S.state.log.rows[#S.state.log.rows+1]="sx;1";S.state.log.rows=M.copy(S.state.log.rows);assert(Log.count()==5)
out=Log.text()''')
    got=measures.parse(vm.globals().out)
    healed=[f for f in got['fights'] if f['heals']]
    assert len(healed)==4 and len(got['fights'])==5 and healed[0]['total']==2740 and healed[0]['spells'][1240723]==700 and healed[0]['creature']=='4287' and not got['lost'],got
    drawn(vm,"PRETRE-SOINS-38".lower())
    # At level 60, what his mana could keep up beside it: two numbers and never a share, a raid beside real healers, and no word of damage.
    for token,role,cast,heal in (("DRUID","restoration",9841,9841),("PALADIN","holy",20930,25903),("PRIEST","disc",10917,10917),("SHAMAN","restoration",10623,10623)):
        vm=session(token,60);vm.execute('S.state.talentString=learn("%s",60);dress(60);reread();S.roles.choose("%s");mockDrain(100000);CAST,HEAL=%d,%d'%(role,role,cast,heal))
        vm.execute('''
friend={name="Coéquipière",player=true,friend=true,id=1,level=60,target={level=63,id=3344,rank="worldboss",name="Ancient of Decay"}}
real();grouped,raided=true,true
local function fight(left) mockEvent("ENCOUNTER_START",3344,"Ancient of Decay",1,20);battle{target=friend,seconds=180,mana=left,casts={CAST,CAST,CAST},spells=dealt{[20271]=500},heals=dealt{[HEAL]=64000,[1328622]=9000}};mockEvent("ENCOUNTER_END",3344,"Ancient of Decay",1,20,1) end
fight(41)
local r=S.state.reviews[1];assert(r.heals and r.boss and r.crowd and r.snapshot.sheet.options.group==5 and r.casts[CAST]==3)
S.Draw();local text=texts();assert(text:find(T["healed.left"]:format(41),1,true) and text:find(T["real.compare"],1,true) and text:find("?",1,true),text)
press(T["real.compare"]);mockDrain(200000);S.Draw();assert(not S.busy and r.model and r.model>500 and not next(r.predicted) and r.rest<.2 and texts():find(T["healed.rested"]:format(41),1,true),tostring(r.model))
text=texts()
for _,word in ipairs({T["healed.mana"],S.whole(r.dps),S.whole(r.model),T["healed.five"]}) do assert(text:find(word,1,true),word.." in "..text) end
assert(not text:find("DPS",1,true) and not text:find(T["real.model"],1,true) and (r.bare or text:find(T["beta.folk"]:format(T["folk."..S.class.key]),1,true)),text)
for _,row in ipairs({{12,"healed.paced"},{3,"healed.spent"}}) do fight(row[1]);S.Draw();assert(texts():find(T[row[2]]:format(row[1]),1,true)) end
local best=S.beta.raiders(S.sheet,true);assert(#best==6 and best[1]>=50 and best[2]<best[3] and best[3]<best[4] and best[5]<best[6] and not S.beta.raiders(S.sheet))
''')
        drawn(vm,"soins-60-%s"%token.lower())
    print("Healers: their healing cast by cast, what is left of their mana, their blows when alone, a book that never mixes the two, their mana beside it at level 60 OK")
def beside():
    """A Hunter who casts Arcane Shots is not told that he misses his hawks, which wait for the same seconds: the estimate has what he cast. Who
    casts neither is told."""
    vm=session("HUNTER",47);vm.globals().CODE="4421201525121251"
    print(vm.execute(r'''
S.state.talentString=CODE;reread();S.beta.set(true);mockDrain(60000)
local names,opens={},{}
for word,name in pairs({arcane="Tir des arcanes",hawk="Summon Hawk",aimed="Visée",sting="Morsure de serpent"}) do for _,row in ipairs(DeltaSimHunterRanks[word]) do names[row[1]],opens[row[1]]=name,row[2] end end
C_Spell=C_Spell or {};local heard=C_Spell.GetSpellName;C_Spell.GetSpellName=function(id) return names[id] or heard and heard(id) end
C_SpellBook=C_SpellBook or {};C_SpellBook.IsSpellKnown=function(id,bank) return bank~=1 and (opens[id] or 99)<=47 end
local function fight(casts,spells)
 battle{target={level=46,id=1190,name="Ogre"},seconds=30,casts=casts,swings={[2]=11},spells=dealt(spells)}
 real();Rv.choose(1);S.Draw();press(T["real.compare"]);mockDrain(900000);S.Draw()
 local r=S.state.reviews[1];assert(r.model and not S.lastDrawError,S.lastDrawError)
 local of={};for _,v in ipairs(Rv.techniques(r)) do local name=names[v.id];if name then of[name]=(of[name] or 0)+(v.model or 0) end end
 return r.advice or "",of
end
local said,of=fight({75,13553,14285,14285,14285,14285,20902},{[75]=1600,[13553]=400,[14285]=800,[20902]=250})
assert(not said:find("Summon Hawk",1,true),said);assert(not of["Summon Hawk"] and of["Tir des arcanes"]>10,of["Tir des arcanes"])
local shot=of["Tir des arcanes"]
said,of=fight({75,13553,20902},{[75]=1600,[13553]=400,[20902]=250})
assert(said:find("Summon Hawk",1,true) and of["Summon Hawk"]>10 and not of["Tir des arcanes"],said)
return ("HUNTER level 47: %.0f DPS of Arcane Shots in the estimate of who casts them, %.0f of hawks for who casts neither, and he alone is told OK"):format(shot,of["Summon Hawk"])'''))

PARTS=("beside","low","book","since","handled","helped","paused","dungeon","claimed","rival","off","full","way","healer")
if __name__=="__main__":
    import parallel
    parallel.run("logbook",[(name,()) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS])
    print("Real fights and logbook OK")
