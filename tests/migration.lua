local S,M=RogueSim,RogueSimProfiles
S.frame:Hide();SlashCmdList.ROGUESIM("")
assert(S.busy)
while advance() do end
assert(S.results and S.results.iterations==RogueSimDB.iterations)
local old=M.preset(2,false)
local earlier=M.preset(4,true)
local key=UnitGUID("player")
local state={talentString=RogueSimPresets[3].code,project=M.copy(old),saved={earlier},current={buffs={},stones={},consumes={}},shared=false}
RogueSimDB.characters[key]=state
S.snapshot=nil;S.previous=nil
assert(S.read())
local active=state.sheet
assert(S.sheet==active and not state.project and #state.saved==2)
assert(state.saved[2]==earlier and state.saved[1].gear[16]==old.gear[16])
assert(active.gear[16]==S.live.gear[16] and active.gear[16]~=old.gear[16])
assert(active.buffs.windfuryTotem and active.stones[16]==18262 and active.stones[17]==18262 and active.consumes[13452])
assert(active.poisons.mh.kind=="DP" and active.poisons.oh.kind=="IP")
assert(not S.live.stones[16] and not next(S.live.buffs))
for j=1,14 do
 local ref=M.preset(j,true)
 local z=M.copy(ref);M.prepareRaid(z,false)
 M.prepareRaid(z,true)
 for _,k in ipairs({"poisons","stones","buffs","consumes"}) do assert(S.same(z[k],ref[k]),j..k) end
end
M.prepareRaid(active,false);S.changed()
S.read();assert(#state.saved==2 and not next(S.sheet.buffs))
assert(M.equip(active,16,19019));S.changed()
assert(not S.live.buffs.windfuryTotem)
S.restore();assert(S.sheet.gear[16]==S.live.gear[16] and S.sheet.stones[16]==18262)
S.undo();assert(S.sheet.gear[16]==19019 and not next(S.sheet.buffs))
SlashCmdList.ROGUESIM("reset");assert(S.sheet.gear[16]==S.live.gear[16])
local get=GetInventoryItemID
local link=GetInventoryItemLink
GetInventoryItemID=function(w,s) if s==16 then return 19019 end return get(w,s) end
GetInventoryItemLink=function(w,s) if s==16 then return "item:19019:1900:0:0:0:0:0" end return link(w,s) end
mockEvent("PLAYER_EQUIPMENT_CHANGED",16)
assert(S.live.gear[16]==19019 and S.sheet.gear[16]==19019)
assert(M.equip(S.sheet,16,1728));S.changed()
GetInventoryItemID=get;GetInventoryItemLink=link
mockEvent("PLAYER_EQUIPMENT_CHANGED",16)
assert(S.live.gear[16]~=19019 and S.sheet.gear[16]==1728)
assert(M.equip(S.sheet,17,nil));assert(not S.sheet.poisons.oh and not S.sheet.stones[17])
assert(M.equip(S.sheet,17,S.live.gear[17]));assert(S.sheet.poisons.oh and S.sheet.stones[17])
S.restore();assert(S.sheet.gear[16]==S.live.gear[16])
print("Single sheet, migration from 0.4, raid defaults, real equipment changes, undo and reset OK")

