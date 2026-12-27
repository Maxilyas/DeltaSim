"""A class with two engines (DeltaSim/Stage.lua): one of them at a time is in place, and each is as if it were alone.
The Shaman has both, the one that casts and the one that strikes. Their fights have files of their own: shaman.py, enhancement.py.

    python tests/stage.py            everything
    python tests/stage.py alone      what each engine finds when it loads
    python tests/stage.py roles      a player who changes his role, at level 60 and on the way there"""
import sys
import ui,modules

# The class as it would be with the engine that casts alone, and words that the other one writes as it loads and with each language.
CASTS='local c=DeltaSimClasses.active;c.engine,c.engines,c.fights="caster",nil,{elemental=true,restoration=true}'
WORDS='DeltaSimEffectInfo.tips[17774]="un mot de celui qui frappe";DeltaSim.language.follow(function() spoken=(spoken or 0)+1 end)'

def alone():
    """Each engine loads on a bare stage: the one that casts is the same, to the last fight, with and without the other."""
    one,two=modules.load("SHAMAN",after={"Shaman.lua":CASTS}),modules.load("SHAMAN",after={"ShamanStrikes.lua":WORDS})
    code='''
local M,E,db,class=DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog,DeltaSimClasses.active
DeltaSimStage.play("elemental")
assert(class.engine=="caster" and class.combat.caster and DeltaSim.class==class)
local out={}
local function add(...) for _,v in ipairs({...}) do out[#out+1]=tostring(v) end end
for j,build in ipairs(class.builds) do if build.role=="elemental" then
 for _,raid in ipairs({false,true}) do
  local b=M.preset(j,raid,"Orc")
  if raid then M.prepareRaid(b,true) end
  local p=M.build(b,{duration=120,durationVariation=5});assert(not p.error,p.error)
  local r=E.Run(p,20,7);add(("%.9f"):format(r.dps),#p.warnings,p.sp,p.mana,p.spellCrit)
 end
end end
local function keys(t) local l={};for k in pairs(t) do l[#l+1]=tostring(k) end;table.sort(l);return table.concat(l,",") end
local function whole(v) if type(v)~="table" then return tostring(v) end;local l={};for k,q in pairs(v) do l[#l+1]=tostring(k).."="..whole(q) end;table.sort(l);return "{"..table.concat(l,",").."}" end
add(whole(db.sets),whole(db.buffs),whole(M.raid),whole(M.food),whole(M.buffGroups),whole(db.consumes),keys(M),keys(E),keys(DeltaSimItems.items),whole(DeltaSimEffectInfo))
return table.concat(out,"|")'''
    a,b=one.execute(code),two.execute(code)
    assert(a==b),[(x[:200],y[:200]) for x,y in zip(a.split("|"),b.split("|")) if x!=y][:3]
    two.execute('''
local M,E,db,class=DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog,DeltaSimClasses.active
local cast={M.live,M.build,M.food,E.Prepare,E.NewFight,db.sets,db.buffs,db.consumes,class.combat,DeltaSimItems.items,DeltaSimEffectInfo.tips}
local function now() return {M.live,M.build,M.food,E.Prepare,E.NewFight,db.sets,db.buffs,db.consumes,class.combat,DeltaSimItems.items,DeltaSimEffectInfo.tips} end
assert(not DeltaSimStage.play("elemental"),"it was already there")
assert(DeltaSimStage.play("enhancement") and class.engine=="mana" and class.combat.key=="SHAMAN.enhancement" and not class.combat.caster)
for j,v in ipairs(now()) do assert(v~=cast[j],"shared by both engines: "..j) end
assert(DeltaSimEffectInfo.tips[17774]=="un mot de celui qui frappe" and db.sets[122][2].hr==5 and cast[6][122][2]~=db.sets[122][2])
-- The drinks that neither of them changes are kept once, and one that he changes is his alone.
local own,all=0,0;for id,row in pairs(db.consumes) do all=all+1;if row~=cast[8][id] then own=own+1 end end
assert(own>0 and own<all/4 and db.consumes[17708]~=cast[8][17708],own.." of "..all)
-- A role that has no engine gets the one of the first role, as at login.
assert(not DeltaSimStage.play("nobody") and class.engine=="mana")
-- Who heals has the engine of who casts, and each side of it leaves the other as it was (Healers.lua).
assert(DeltaSimStage.play("restoration") and class.engine=="caster" and not DeltaSimStage.play("elemental") and class.combat.turn(true) and M.food~=cast[3] and class.combat.turn(false))
for j,v in ipairs(now()) do assert(v==cast[j],"not back after a healer: "..j) end
assert(DeltaSimStage.play("enhancement"))
assert(DeltaSimStage.play("elemental"));for j,v in ipairs(now()) do assert(v==cast[j],"not back in place: "..j) end
assert(DeltaSimEffectInfo.tips[17774]~="un mot de celui qui frappe")
-- The files of the one that is away do not write their words over those of the other.
local n=spoken;DeltaSim.language.again();assert(spoken==n)
DeltaSimStage.play("enhancement");DeltaSim.language.again();assert(spoken==n+1)
''')
    # A class with one engine: the same question as before, and nothing to play.
    for token,engine in (("ROGUE","rogue"),("WARRIOR","rage"),("MAGE","caster")):
        modules.load(token).execute('''
for _,name in ipairs({"rogue","rage","caster","mana"}) do assert(DeltaSimStage.enter(name)==(name=="%s"),name) end
assert(DeltaSimStage.play("any")==false)'''%engine)
    print("Two engines in one class: each finds the stage bare, the one that casts fights as when it was alone, nothing is shared OK")

def roles():
    import classes
    vm=classes.session("SHAMAN",60)
    vm.execute('''
start();R=S.roles;local W=S.workshop
local function clean(where) S.Draw();mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 for _,q in ipairs({S.goals.error or false,S.auto.lastError or false,S.bench.error or false,S.fight.lastError or false,S.planner.lastError or false,S.search.lastError or false}) do assert(not q,where..": "..tostring(q)) end end
local function round(where)
 for page=1,5 do E.navigate(page);clean(where.." page "..page) end
 for _,room in ipairs({"pieces","talents","prep","target","sets"}) do E.lab(room,room=="pieces" and 16 or nil);clean(where.." "..room) end
 E.enter(1)
end
-- Talents that nobody can read: the usual role, and the known build of the engine that plays it.
S.state.talentString=nil;dress(60);reread();open()
assert(R.now.key=="enhancement" and S.engine=="mana" and S.mana.key=="SHAMAN.enhancement" and S.live.fallback and S.live.talents.stormstrike and S.unit=="DPS",tostring(S.engine))
R.choose("elemental");mockDrain(60000)
assert(S.engine=="caster" and S.mana.caster and S.live.fallback and S.live.talents.lightningOverload and S.sheet.engine=="caster" and S.sheet.talents.lightningOverload and not S.sheet.options.imbue)
R.choose(nil);mockDrain(60000);assert(R.now.key=="enhancement" and S.engine=="mana" and S.sheet.talents.stormstrike)
-- Talents that say the role: a new build in game brings the other engine, its sheet and its fights.
for turn=1,2 do for _,q in ipairs({{"elemental","caster"},{"enhancement","mana"}}) do
 S.state.talentString=learn(q[1],60);reread();open()
 assert(R.now.key==q[1] and R.why=="talents" and S.engine==q[2] and S.class.engine==q[2] and S.mana==S.class.combat and S.sheet.engine==q[2] and S.sheet.autoRaid and not S.live.fallback,q[1])
 S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>50 and (S.results.abilities["Main Hand"]~=nil)==(q[2]=="mana"),q[1])
 local rows=0;for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then rows=rows+1 end end end
 assert(rows>=6,q[1].." "..rows)
 if turn==1 then round(q[1]) end
end end
-- The known builds are those of the engine in place. An outfit kept for the other one brings its pieces, not its talents.
local function builds() local l={};for _,b in ipairs(S.companion.builds(true)) do l[b.role or "own"]=true end;return l end
assert(builds().enhancement and not builds().elemental)
W.rooms.sets.keep("Celle qui frappe");R.choose("elemental");mockDrain(60000)
assert(builds().elemental and not builds().enhancement and not builds().own)
E.lab("sets");W.rooms.sets.view,W.rooms.sets.models="list",false;clean("kept outfit")
local kept;for _,row in ipairs(W.rooms.sets.shown) do if row.saved then kept=row end end
assert(kept and not kept.outfit.talents and not kept.outfit.options and kept.outfit.gear[16])
local talents=DeltaSimProfiles.copy(S.sheet.talents);S.sheet.talents.stormstrike=nil
W.change(function(b) W.rooms.sets.wear(b,kept.outfit) end);clean("kept outfit worn")
assert(not S.sheet.talents.stormstrike and not S.sheet.options.air,"the talents of the other way to play came with the pieces")
S.sheet.talents=talents
-- The third role heals with the engine of the first one. Whatever the way from one to another, each has its unit, its sheet, its drinks and its
-- raid, and the same fights as the first time.
local M,first=DeltaSimProfiles,{}
for _,q in ipairs({"restoration","enhancement","elemental","restoration","elemental","enhancement","restoration","elemental"}) do
 R.choose(q);mockDrain(60000);local heals=q=="restoration"
 assert(S.engine==(q=="enhancement" and "mana" or "caster") and S.sheet.engine==S.engine and S.unit==(heals and "HPS" or "DPS") and (S.mana.heals or false)==heals,q)
 assert(S.same(S.sheet.consumes,M.food) and S.same(S.sheet.buffs,M.raid) and (S.sheet.consumes[249869] or false)==heals,q.." drinks what another role does")
 S.simulate(false,true,true);mockDrain(200000);first[q]=first[q] or S.results.dps;assert(S.results.dps==first[q],q.." "..S.results.dps.." "..first[q])
 if heals and not first.seen then first.seen=true;round(q) end
end
-- Points on request, whichever engine is in place.
S.toggleMode(true);mockDrain(60000);assert(S.ep and S.unit=="EP");clean("points")
R.choose("enhancement");mockDrain(60000);assert(S.ep and S.unit=="EP" and S.engine=="mana");clean("points of the other")
S.toggleMode(false);mockDrain(60000);assert(not S.ep and S.engine=="mana")
-- Another language while one of them is away: its words come back in the right one.
DeltaSimDB.language="enUS";S.language.speak();R.choose("elemental");mockDrain(60000);clean("english")
for id,text in pairs(DeltaSimEffectInfo.tips) do if S.mana.tell(id) then assert(text==S.mana.tell(id),id..": "..text) end end
mockEvent("PLAYER_LOGOUT")
''',name="two engines")
    again=classes.session("SHAMAN",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="caster" and S.roles.now.key=="elemental" and S.sheet.engine=="caster" and S.class.combat.caster)')
    # On the way to level 60 nothing fights, but what a piece will be worth there is asked to the engine of the role.
    vm=classes.session("SHAMAN",57)
    vm.execute('''
start();R=S.roles;DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
for _,q in ipairs({{"elemental","caster"},{"enhancement","mana"},{"elemental","caster"}}) do
 S.state.talentString=learn(q[1],57);dress(57);reread();open();settle()
 assert(R.now.key==q[1] and not S.engine and not S.mana and S.class.engine==q[2] and S.facts.available(),q[1])
 assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and (H.now.ref.power~=nil)==(q[2]=="caster"),q[1]..tostring(H.lastError))
 local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1 end end
 assert(later>0,"no answer for level 60: "..q[1])
end
R.choose("restoration");settle();assert(not H.applies())
-- With the beta each of them fights at his level, a creature of that level in front of him: Beta.lua stands over the function of both.
S.beta.set(true)
for _,q in ipairs({{"enhancement","mana"},{"elemental","caster"},{"enhancement","mana"}}) do
 S.state.talentString=learn(q[1],57);R.choose(q[1]);reread();settle()
 local p=DeltaSimProfiles.build(S.sheet,DeltaSimDB)
 assert(S.beta.on() and S.engine==q[2] and S.sheet.at==57,q[1])
 assert(not p.error and p.level==57 and p.target.level==57 and p.target.front and p.duration==20,q[1]..": "..tostring(p.error))
end
S.beta.set(false);settle();assert(not S.engine and S.sheet.at==nil)
''',name="two engines before 60")
    print("Two engines in one class: talents and the choice of the player call the right one, sheet, bags, pages, kept outfits, points, languages, the next login, levels before 60, the beta OK")

if __name__=="__main__":
    import parallel
    wanted=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    parallel.run("stage",[(name,()) for name in ("alone","roles") if not wanted or name in wanted])
    print("Two engines OK")
