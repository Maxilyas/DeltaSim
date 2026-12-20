"""End-to-end simulation in a mock WoW client, including EP migration and tooltip comparisons."""
import sys
import modules, ui

def test(token):
    vm=modules.load(token)
    g=vm.globals()
    ui.l,ui.g,ui.s=vm,g,g.RogueSim
    vm.execute("""
local S,M=RogueSim,RogueSimProfiles
local x=S.class.builds[1]
function UnitName()return "Elara" end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
function GetTalentInfo()return nil end
C_Traits=nil;C_SpecializationInfo=nil
local old=M.copy(x)
old.talents={};old.options={};old.poisons={};old.buffs={};old.consumes={};old.stones={};old.suffix={}
old.race="Human";old.gear[3]=8250;old.name="Sauvegarde"
RogueSimDB={duration=60,durationVariation=0,iterations=60,lootAuto=false,
 characters={["Mock-1"]={talentString=x.code,sheet=old,saved={M.copy(old)}}}}
mockBags[0]={mockItem(12082)}
mockEvent("ADDON_LOADED","RogueSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
SlashCmdList.ROGUESIM("")
mockDrain()
assert(S.live and S.unit=="DPS" and not S.ep and S.mana)
assert(S.sheet.gear[3]==8250 and S.sheet.dpsVersion and S.state.saved[1].gear[3]==8250)
assert(not S.live.fallback and M.points(S.live.talents)==51)
assert(M.live({}).fallback)
S.restore();mockDrain()
assert(S.sheet.gear[3]==x.gear[3])
S.replace(M.preset(1,true,"Human"));S.seed=234
S.simulate(false,true);mockDrain(40000)
assert(S.results and S.results.dps>0,S.message)
assert(S.results.abilities[token=="HUNTER" and "Auto Shot" or "Holy Strike"])
assert(not S.lastDrawError,S.lastDrawError)
""")
    for mode in range(1,9):
        cmds=ui.layout(mode)
        for cmd in cmds:
            text=(cmd.text or '')+' '+(cmd.tip or '')
            for needle in ['poison','Voleur','Éviscération','Sinister Strike','Assassinat']:
                assert needle not in text,(token,mode,text)
        if '--render' in sys.argv and mode in (1,2,3,5,6):ui.draw(mode,token.lower()+'-dps-'+str(mode))
    if token=="HUNTER":
        ui.s.petSelect=True
        cmds=ui.layout(5)
        if "--render" in sys.argv: ui.draw(5,"hunter-pets")
        assert sum(c.k=="hit" and c.x in (38,260) and c.h==30 for c in cmds)==20
        ui.s.petSelect=None
    vm.execute("""
local S,M=RogueSim,RogueSimProfiles
local function finish()
 mockDrain(40000)
 assert(not S.busy and not S.planner.running and not S.planner.lastError and not S.lastDrawError,S.lastDrawError or S.planner.lastError or S.message)
end
S.tab=4;M.prepareRaid(S.sheet,false);S.changed();S.Draw();S.tab=1;S.Draw()
S.simulate(false,true);finish()
assert(S.results and S.results.dps>0 and not next(S.sheet.buffs))
S.tab=6;S.builds.compare();finish()
assert(S.buildRows and #S.buildRows==(token=="HUNTER" and 5 or 2))
S.builds.choose(3);assert(S.sheet.options.style==S.class.builds[3].style)
S.tab=2;S.simulate(true);finish();assert(S.weights and #S.weights==6)
S.tab=7;local a=S.loot.parse(mockItem(12082));S.loot.calculate(a,60);finish()
assert(a.result.best and a.result.n==60 and a.result.best.delta)
S.toggleMode(true);finish();assert(S.unit=="EP" and not S.results)
S.toggleMode(false);finish();assert(S.unit=="DPS" and not S.results)
S.auto.set(true);finish()
GameTooltip:hover(mockItem(12082));finish()
assert(GameTooltip:body():find("DPS"),GameTooltip:body())
GameTooltip:Hide()
S.auto.set(false);finish()
S.tab=8;RogueSimDB.duration=20;RogueSimDB.iterations=10
S.state.wishes={[12082]=true};S.planner.open(4);finish()
assert(#S.planner.rows>0)
""")
    print(token,'DPS, talent imports, gear migration, stats, planner, models, loot and automatic tooltip OK')
if __name__=="__main__":
    for key in ["HUNTER","PALADIN"]:test(key)
