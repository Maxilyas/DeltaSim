local S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
local a=S.profile()
assert(a.ap==1265 and a.agility==551)
assert(a.poisons.mh.kind=="DP" and a.poisons.oh.kind=="IP")
assert(a.stones[16]==18262 and a.stones[17]==18262 and a.buffs.windfuryTotem)
assert(a.equipment[16]==S.live.gear[16])
for _,v in ipairs(S.layout()) do if v.text then
 for _,word in ipairs({"essai","Équipé","projet"}) do assert(not v.text:find(word,1,true),v.text) end
end end
for tab,x in ipairs({52,180,270,375,500,600,700,822,941}) do clickAt(x,75);assert(S.tab==tab) end
clickAt(600,77)
clickAt(920,169)
assert(#S.state.saved==1)
clickAt(265,313)
assert(S.tab==1)
clickAt(186,566)
local old=S.live.gear[16]
clickAt(603,246)
assert(S.live.gear[16]==old)
for _,slot in ipairs(M.slots) do
 S.slot=slot
 for mode=1,4 do S.mode=mode;S.Draw() end
end
S.mode=1;S.slot=16
S.tab=3;clickAt(903,120);assert(M.points(S.sheet.talents)==0)
clickAt(60,212);assert(M.points(S.sheet.talents)==1)
clickAt(60,212,"RightButton");assert(M.points(S.sheet.talents)==0)
for i,preset in ipairs(DeltaSimPresets) do
 local z=M.preset(i,true)
 assert(M.points(z.talents)==51 and M.validTalents(z.talents))
 assert(DeltaSimCharacter.TalentString(z.talents)==preset.code)
 local p=M.build(z);assert(not p.error and #p.warnings==0)
 for slot,id in pairs(z.gear) do assert(M.fits(DeltaSimCatalog.items[id],slot)) end
 for slot,id in pairs(z.ench) do assert(M.enchant(z,slot).id==id) end
end
local v=M.preset(3,false)
assert(not M.equip(v,17,226829))
assert(not M.equip(v,14,11815))
assert(M.equip(v,17,nil))
assert(not M.build(v).oh)
local x=M.preset(1,true)
x.options.ambush=true;x.options.stealth=true;x.options.expose=true
local r=E.Run(M.build(x),5,7)
assert(r.abilities.Ambush and r.abilities["Expose Armor"])
assert(E.Run(M.build(x),5,7).dps==r.dps)
S.replace(M.preset(3,true))
DeltaSimDB.iterations=10
S.simulate(false);assert(S.busy)
local frames=0
while advance() do frames=frames+1;assert(frames<5000) end
assert(S.results and S.results.dps>0 and not S.results.delta)
S.simulate(true);while advance() do end
assert(#S.weights==6)
S.simulate(false);S.simulate(false);assert(not S.busy)
S.simulate(false);mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
assert(not S.busy and not S.frame:IsShown());mockCombat=false
-- An unreadable import must not silently select arbitrary talents.
SlashCmdList.DELTASIM("talents auto")
assert(S.live.unreadable and S.profile().error)
S.replace(M.preset(3,true))
S.simulate(false);while advance() do end
assert(S.results.dps>0)
local real=DeltaSimPresets[3]
local t=DeltaSimCharacter.ParseTalentString(real.code)
C_SpecializationInfo={GetTalentInfo=function(q)
 local v=DeltaSimData.talentTrees[q.specializationIndex].talents[q.talentIndex]
 return {tier=v.row+1,column=v.col+1,rank=t[v.key] or 0}
end}
S.read();assert(DeltaSimCharacter.TalentString(S.live.talents)==real.code)
C_SpecializationInfo=nil
local nodes,rank={},{}
for j,tree in ipairs(DeltaSimData.talentTrees) do
 local id=j+1186;nodes[id]={}
 for _,v in ipairs(tree.talents) do
  table.insert(nodes[id],v.def);rank[v.def]=t[v.key] or 0
 end
end
C_Traits={GetConfigIDByTreeID=function(id)return id end,GetConfigInfo=function(id)return {treeIDs={id}} end,
 GetTreeNodes=function(id)return nodes[id] end,
 GetNodeInfo=function(_,id)return {activeRank=rank[id],activeEntry={entryID=id}} end,
 GetEntryInfo=function(_,id)return {definitionID=id} end}
S.read();assert(DeltaSimCharacter.TalentString(S.live.talents)==real.code)
S.open();S.tab=4
clickAt(282,123);S.read()
assert(not next(S.profile().buffs) and not next(S.sheet.stones) and not next(S.sheet.poisons) and not next(S.sheet.consumes))
clickAt(115,123);assert(S.profile().buffs.windfuryTotem and S.sheet.stones[16]==18262)
local prev=M.copy(S.sheet.poisons.mh)
clickAt(147,558)
S.read();assert(S.sheet.poisons.mh.kind~=prev.kind or S.sheet.poisons.mh.rank~=prev.rank)
clickAt(154,595);assert(S.tab==1 and S.mode==4 and S.slot==16)
clickAt(569,78)
for j=1,4 do S.buffPage=j;S.Draw() end
S.buffPage=1
SlashCmdList.DELTASIM("poison mh auto")
C_PaperDollInfo={GetTemporaryEnchantmentInfo=function(slot)return {enchantID=slot==16 and 627 or 625} end}
S.read();assert(S.live.poisons.mh.kind=="DP")
assert(not M.validTalents(DeltaSimCharacter.ParseTalentString("999")))
assert(not M.validTalents({AdrenalineRush=1}))
C_Traits=nil;C_PaperDollInfo=nil
S.state.talentString=real.code;S.restore()
local profiler=debugprofilestop
S.newSeed();debugprofilestop=nil;GetTime=function() return 1 end
S.simulate(false);assert(advance() and S.busy)
S.stop();debugprofilestop=profiler
S.frame:Hide()
print("UI, profiles, inventory, talent ranks, rotations, runner, manual and automatic reads OK")
