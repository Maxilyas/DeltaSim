-- Before the player has ever opened the simulator, restore the active roll after /reload.
local S=RogueSim
assert(not S.frame and not S.live)
mockEvent("ADDON_LOADED","RogueSim")
assert(RogueSimDB.lootAuto);RogueSimDB.lootAuto=false
RogueSimDB.talentString=RogueSimPresets[3].code
mockRolls[61]={link=mockItem(278488,1508),ends=mockTime+25}
function GetActiveLootRollIDs()return {61} end
mockEvent("PLAYER_ENTERING_WORLD");mockStep();mockFinish()
assert(S.live and not S.frame and S.rollFrame:IsShown() and S.loot.active.item.result.n==60)
assert( #S.loot.active.item.result.rows==1 and S.loot.active.item.result.best.ench==1508)
assert(S.live.gear[1]~=278488 and S.sheet.gear[1]==S.live.gear[1])
mockEnd(61);mockStep()
assert(not S.rollFrame:IsShown() and not advance())
S.loot.recent={}
GetActiveLootRollIDs=nil;C_Container=nil
print("Loot popup without the main window, restoration after reload and single-slot item OK")
