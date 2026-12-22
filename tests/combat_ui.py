"""Hunter and Paladin from the saved file of a character in points to a simulated fight, through every page and room.
Add --zip <archive> to test a release."""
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
            # The explanation of Agility names every class it serves.
            text=((cmd.text or '')+' '+(cmd.tip or '')).replace('Pour un Voleur ou un Chasseur, plus forts aussi.','')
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
if __name__=="__main__":
    import parallel
    parallel.run("combat_ui",[("test",(token,)) for token in ("HUNTER","PALADIN")])
    print("Hunter and Paladin through the window OK")
