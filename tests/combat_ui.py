"""Hunter and Paladin from the saved file of a character in points to a simulated fight, through every page and room. The
Paladin again, from his fights to the two roles that have none, and back. The Warrior from a file that compared him by
points, before his engine. Add --zip <archive> to test a release."""
import display,ui,workshop

def test(token):
    vm=display.session(token,first=True)
    ui.bind(vm)
    vm.execute("""
local S,M=DeltaSim,DeltaSimProfiles
local x=S.class.builds[1]
function UnitName()return "Elara" end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
function GetTalentInfo()return nil end
C_Traits=nil;C_SpecializationInfo=nil
local old=M.copy(x)
old.talents={};old.options={};old.poisons={};old.buffs={};old.consumes={};old.stones={};old.suffix={}
old.race="Human";old.gear[3]=8250;old.name="Sauvegarde"
DeltaSimDB={duration=60,durationVariation=0,iterations=60,lootAuto=false,
 characters={["Mock-1"]={talentString=x.code,sheet=old,saved={M.copy(old)}}}}
mockBags[0]={mockItem(12082)}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("")
mockDrain()
assert(S.live and S.unit=="DPS" and not S.ep and S.mana)
assert(S.sheet.gear[3]==8250 and S.sheet.dpsVersion and S.state.saved[1].gear[3]==8250)
assert(not S.live.fallback and M.points(S.live.talents)==51)
assert(M.live({}).fallback)
S.restore();mockDrain()
assert(S.sheet.gear[3]==x.gear[3])
S.replace(M.preset(1,true,"Human"));S.seed=234
S.stop();S.simulate(false,true);mockDrain(40000)
assert(S.results and S.results.dps>0,S.message)
assert(S.results.abilities[token=="HUNTER" and "Auto Shot" or "Holy Strike"])
assert(not S.lastDrawError,S.lastDrawError)
""")
    # Nothing of the Rogue in the pages of another class.
    for word in ("sacs","objectifs","combat","bilan","atelier","talents","modeles","preparation","boss","tenues","reglages"):
        vm.execute('SlashCmdList.DELTASIM("%s");DeltaSim.stop();for i=1,60 do advance() end'%word)
        for cmd in display.checked_layout(vm,word):
            text=(cmd.text or '')+' '+(cmd.tip or '')
            for needle in ('poison','Voleur','Éviscération','Sinister Strike','Assassinat'):
                assert needle not in text,(token,word,text)
        if ui.FONTS:workshop.picture(vm,"%s-%s"%(token.lower(),word))
    if token=="HUNTER":
        # Nineteen families and none, each with its worth.
        vm.execute("""
local S,W=DeltaSim,DeltaSim.workshop
S.essential.lab("target");S.Draw();press(S.texts["play.petTip"])
local R=W.rooms.target
assert(R.pets and #R.shown==20);for i=1,30 do advance() end;S.Draw();assert(R.shown[1].value)
press(S.texts["play.petsBack"]);assert(not R.pets)
""")
    vm.execute("""
local S,M,T=DeltaSim,DeltaSimProfiles,DeltaSim.texts
local W,E=S.workshop,S.essential
local function finish()
 mockDrain(60000)
 assert(not S.busy and not S.bench.error and not S.lastDrawError,S.lastDrawError or S.bench.error or S.message)
end
-- A character without any help still has a number.
E.lab("prep");S.Draw();press(T["prep.none"]);mockFinish()
assert(S.results and S.results.dps>0 and not next(S.sheet.buffs))
-- The known builds of the class. A build takes its own rotation with it.
W.enter("talents");W.rooms.talents.models=true;S.Draw()
local K=W.rooms.talents
local choice,styles=nil,{}
for _,q in ipairs(K.rows) do for _,p in ipairs(DeltaSimPresets) do if q.code==p.code then styles[p.style or q.code]=true;if p.style==S.class.builds[3].style then choice=q end end end end
local n=0;for _ in pairs(styles) do n=n+1 end;assert(n>=(token=="HUNTER" and 5 or 2),n)
W.change(choice.apply);mockFinish();assert(S.sheet.options.style==S.class.builds[3].style)
E.navigate(4);S.simulate(true,true,true);mockFinish();assert(S.weights and #S.weights==6)
local a=S.loot.parse(mockItem(12082));S.loot.calculate(a,60);mockFinish()
assert(a.result.best and a.result.n==60 and a.result.best.delta)
S.toggleMode(true);finish();assert(S.unit=="EP" and not S.results)
S.toggleMode(false);finish();assert(S.unit=="DPS" and not S.results)
S.auto.set(true);finish()
GameTooltip:hover(mockItem(12082));finish()
assert(GameTooltip:body():find("DPS"),GameTooltip:body())
GameTooltip:Hide()
S.auto.set(false);finish()
-- The followed pieces, each with its worth.
DeltaSimDB.duration=20;S.changed();S.state.wishes={[12082]=true};SlashCmdList.DELTASIM("favoris");finish()
assert(W.rooms.pieces.rows[1].id==12082 and W.rooms.pieces.rows[1].value.margin)
""")
    print(token,'DPS, talent imports, gear migration, every page, known builds, weights, points and back, automatic tooltip OK')
def paladin():
    """The Paladin at level 60: the rooms of his fights only know Retribution, Holy and Protection have no number of a fight
    on any page, and his numbers are the same when he comes back."""
    vm=display.session("PALADIN",first=True)
    ui.bind(vm)
    vm.execute("""
S,M,T=DeltaSim,DeltaSimProfiles,DeltaSim.texts
W,E,R=S.workshop,S.essential,S.roles
local x=S.class.builds[1]
function UnitName()return "Elara" end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
function GetTalentInfo()return nil end
C_Traits=nil;C_SpecializationInfo=nil
DeltaSimDB={duration=60,durationVariation=0,iterations=60,lootAuto=false,characters={["Mock-1"]={talentString=x.code}}}
mockBags[0]={mockItem(12082),mockItem(17068),mockItem(11923)}
function finish() mockDrain(60000);assert(not S.busy and not S.bench.error and not S.lastDrawError,S.lastDrawError or S.bench.error or S.message) end
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("");mockDrain()
assert(R.now.key=="retribution" and S.engine=="mana" and S.unit=="DPS" and not S.ep and S.essentialModel().role.label=="Vindicte")
S.seed=234;S.stop();S.simulate(false,true);finish()
dps=S.results.dps;assert(dps>400 and S.results.abilities["Holy Strike"])
-- The models of the workshop are ways to fight.
E.lab("talents");W.rooms.talents.models=true;S.Draw();finish()
local t={};for _,q in ipairs(W.rooms.talents.rows) do t[#t+1]=q.name end;t=table.concat(t," | ");assert(t=="Tes talents | Vindicte | Vindicte, Horion sacré",t)
E.lab("sets");W.rooms.sets.models=true;S.Draw();finish()
local n=0;for _,q in ipairs(W.rooms.sets.rows) do if q.model then n=n+1;assert(q.name:find("Vindicte"),q.name) end end;assert(n==3,n)
-- Without a fight: statistics, on every page and in the tooltip of a helmet that heals. Its damage is all that a tank
-- reads of it (Facts.lua).
local cure;for id,i in pairs(DeltaSimCatalog.items) do if i.stats and i.stats.heal and M.fits(i,1) and not i.suffix and (not cure or id<cure) then cure=id end end
local heads={holy="Sacré",tank="Protection"}
S.auto.set(true);finish()
for _,name in ipairs({"holy","tank"}) do
 R.choose(name);mockDrain(60000)
 assert(not S.engine and not S.mana and not S.ep and S.unit=="" and not S.sheet.engine and S.facts.available())
 for page=1,5 do
  E.navigate(page);mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
  for _,c in ipairs(S.layout()) do assert(not (c.text or ""):find("DPS",1,true) and not (c.tip or ""):find("DPS",1,true),name.." "..page.." "..tostring(c.text)..tostring(c.tip)) end
 end
 local on;for _,c in ipairs(S.essentialModel().contexts) do if c.on then on=c.label end end;assert(on==heads[name],on)
 GameTooltip:hover(mockItem(cure));mockDrain(60000);local body=GameTooltip:body();GameTooltip:Hide()
 assert(not body:find("DPS",1,true) and body:find("|cff45E650%+%d+ dégâts des sorts") and (body:find("Pour soigner|r%s+|cff45E650%+%d+ soins")~=nil)==(name=="holy"),body:gsub("|","!"))
end
-- And back to the same number.
S.auto.set(false);R.choose(nil);mockDrain(60000);assert(S.engine=="mana" and S.unit=="DPS" and S.sheet.engine=="mana" and S.sheet.autoRaid)
S.seed=234;S.stop();S.simulate(false,true);finish();assert(S.results.dps==dps,S.results.dps.." after "..dps)
""")
    print("PALADIN fights, healing, holding and back: models of his fights only, no DPS without one, same numbers OK")

def warrior():
    """The Warrior: his fights for Arms and Fury, statistics for Protection, and nothing of a Rogue or of a caster."""
    vm=display.session("WARRIOR",first=True)
    ui.bind(vm)
    vm.execute("""
S,M,T=DeltaSim,DeltaSimProfiles,DeltaSim.texts
W,E,R=S.workshop,S.essential,S.roles
local builds=S.class.builds
local x,arms=builds[3],builds[1]
function UnitName()return "Elara" end
function UnitRace()return "Tauren","Tauren",6 end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
function GetTalentInfo()return nil end
C_Traits=nil;C_SpecializationInfo=nil
-- A file from before the engine: a sheet of points, an outfit kept with talents of its own, the points chosen.
local function kept(b) return {gear=M.copy(b.gear),ench=M.copy(b.ench),suffix={},talents=DeltaSimCharacter.ParseTalentString(b.code),options={},poisons={},buffs={},consumes={},stones={},race="Tauren",level=60} end
local old=kept(x);old.gear[3]=8250
local other=kept(arms);other.name="Armes"
DeltaSimDB={duration=60,durationVariation=0,iterations=60,lootAuto=false,characters={["Mock-1"]={talentString=x.code,sheet=old,saved={other}}}}
mockBags[0]={mockItem(12082),mockItem(17068)}
function finish() mockDrain(60000);assert(not S.busy and not S.bench.error and not S.lastDrawError,S.lastDrawError or S.bench.error or S.message) end
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.DELTASIM("");mockDrain()
assert(R.now.key=="fury" and S.engine=="rage" and S.unit=="DPS" and not S.ep and S.mana.warrior and S.live.race=="Tauren")
-- The sheet is made again with a whole preparation, the kept outfit keeps its talents.
assert(S.sheet.autoRaid and S.sheet.buffs.windfuryTotem and S.sheet.gear[3]==x.gear[3] and S.sheet.dpsVersion==1)
assert(S.state.saved[1].dpsVersion==1 and S.state.saved[1].talents.mortalStrike==1 and not S.live.fallback)
S.seed=234;S.stop();S.simulate(false,true);finish()
assert(S.results.dps>400 and S.results.abilities.Bloodthirst and S.results.abilities["Heroic Strike"] and not S.results.abilities["Mortal Strike"])
""")
    for word in ("sacs","objectifs","combat","bilan","atelier","talents","modeles","preparation","boss","tenues","reglages"):
        vm.execute('SlashCmdList.DELTASIM("%s");DeltaSim.stop();for i=1,60 do advance() end'%word)
        for cmd in display.checked_layout(vm,word):
            text=(cmd.text or '')+' '+(cmd.tip or '')
            for needle in ('poison','Voleur','Éviscération','Sinister Strike','Assassinat','mana','Familier','Sceau')+(('Heroic Strike','Bloodthirst') if word=='combat' else ()):
                assert needle not in text,(word,text)
        if ui.FONTS:workshop.picture(vm,"warrior-%s"%word)
    vm.execute("""
local function names(list) local t={};for _,o in ipairs(list) do t[#t+1]=o.key end;return table.concat(t," ") end
-- Each list of priorities has its own switches, and one without effect is not shown.
local rooms=W.rooms
E.lab("target");S.Draw()
assert(names(rooms.target.switches())=="overpower rend hamstring recklessness sunder shoutRank7 heroicRank9",names(rooms.target.switches()))
W.change(function(b) b.buffs.windfuryTotem=nil end);finish();assert(not names(rooms.target.switches()):find("hamstring"))
W.change(function(b) b.buffs.windfuryTotem=true end);finish()
W.fight(function(d) d.target.count=3 end);finish();assert(names(rooms.target.switches())=="overpower rend recklessness shoutRank7 heroicRank9")
W.fight(function(d) d.target.count=nil end);finish()
-- A switch left as the reference has it writes nothing. Turned over, it is worth something and comes back with one button.
local by={};for _,o in ipairs(rooms.target.switches()) do by[o.key]=o end
assert(by.overpower.on(S.sheet) and not by.recklessness.on(S.sheet) and by.sunder.read(S.sheet)==nil)
local before=S.results.dps
W.change(function(b) by.overpower.put(b,false) end);finish();assert(S.sheet.options.overpower==false and S.results.dps<before)
W.change(function(b) by.overpower.put(b,true) end);assert(S.sheet.options.overpower==nil)
W.change(function(b) by.recklessness.put(b,true);by.sunder.write(b,"none");by.heroicRank9.put(b,true) end);finish();assert(S.results.dps>before)
-- New talents leave the habits alone, "Automatic" gives back those of the reference but not the book.
W.enter("talents");rooms.talents.models=true;S.Draw()
local arms2
for _,q in ipairs(rooms.talents.rows) do assert(not q.name:find("Protection"),q.name);if q.name=="Armes" then arms2=q end end
assert(#rooms.talents.rows==4)
W.change(arms2.apply);finish();assert(S.sheet.options.recklessness and S.sheet.options.sunder=="none" and not S.sheet.options.style)
assert(S.results.abilities["Mortal Strike"] and not S.results.abilities.Bloodthirst)
E.lab("target");S.Draw();assert(names(rooms.target.switches()):find("^dance"))
press(T["play.reset"]);finish();assert(S.sheet.options.recklessness==nil and S.sheet.options.sunder==nil and S.sheet.options.heroicRank9)
assert(names(rooms.target.switches())=="hamstring recklessness sunder shoutRank7 heroicRank9")
W.reset();finish()
-- What a statistic brings: Strength for him.
E.navigate(4);S.simulate(true,true,true);finish();assert(S.weights and #S.weights==6 and S.weights[2].name=="Force" and S.weights[2].value>0)
-- Rage potions say what they give. The drinks of the reference come first.
E.lab("prep");rooms.prep.part="drink";S.Draw();finish()
local rage;for _,q in ipairs(rooms.prep.rows) do if q.id==13442 then rage=q end end
assert(rage and rage.text:find("45 à 75 points de rage",1,true) and rage.text:find("60 Force",1,true) and rage.value,rage and rage.text)
-- A whole raid preparation has it already: one click takes it off, another one gives it back.
assert(S.sheet.consumes[13442] and S.results.abilities["Mighty Rage Potion"])
W.change(rage.run);finish();assert(not S.results.abilities["Mighty Rage Potion"])
W.change(rage.run);finish();assert(S.results.abilities["Mighty Rage Potion"])
W.reset();finish()
-- The outfits of his role only, in both tiers.
E.lab("sets");rooms.sets.models=true;S.Draw();finish()
local n=0;for _,q in ipairs(rooms.sets.rows) do if q.model then n=n+1;assert(q.name:find("Fureur"),q.name) end end;assert(n==4,n)
-- Protection has no fight here: statistics and points, no DPS anywhere. And back.
R.choose("tank");mockDrain(60000)
assert(not S.engine and not S.mana and S.ep and S.unit=="pts" and not S.sheet.engine)
for page=1,5 do
 E.navigate(page);mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 for _,c in ipairs(S.layout()) do assert(not (c.text or ""):find("DPS",1,true) and not (c.tip or ""):find("DPS",1,true),page.." "..tostring(c.text)..tostring(c.tip)) end
end
R.choose(nil);mockDrain(60000);assert(S.engine=="rage" and S.unit=="DPS" and S.sheet.autoRaid)
S.toggleMode(true);finish();assert(S.ep and S.unit=="EP" and not S.results);S.toggleMode(false);finish();assert(S.unit=="DPS")
S.auto.set(true);finish()
GameTooltip:hover(mockItem(17068));finish();assert(GameTooltip:body():find("DPS"),GameTooltip:body());GameTooltip:Hide()
S.auto.set(false);finish()
""")
    # The three searches, on short fights.
    vm.execute("""
local Q,P,O=S.search,S.planner,S.outfit
DeltaSimDB.duration=12;S.changed();S.simulate(false,true,true);finish()
local function seek(kind)
 Q.start(kind);local n=0
 while P.running and n<60000 do advance();n=n+1 end
 assert(not P.lastError and not Q[kind].reason and not S.lastDrawError,tostring(P.lastError)..tostring(Q[kind].reason))
 return Q.found(kind)
end
local found=seek("habits")
for _,a in ipairs(found and found.answers or {}) do assert(a.delta>a.margin and #a.habits>0) end
found=seek("talents")
for _,a in ipairs(found and found.answers or {}) do assert(M.validTalents(a.talents) and M.points(a.talents)==51 and a.delta>a.margin) end
""")
    print("WARRIOR points to DPS, every page, habits of the three lists, builds, gains, potions, outfits, Protection by points, both searches OK")
if __name__=="__main__":
    import parallel
    parallel.run("combat_ui",[("test",(token,)) for token in ("HUNTER","PALADIN")]+[("paladin",()),("warrior",())])
    print("Hunter, Paladin and Warrior through the window OK")
