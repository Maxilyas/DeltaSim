-- One session through the window: the sheet it starts from, every tab and room, talents, builds, the runner, reading.
local S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
local W,A,T=S.workshop,S.essential,S.texts
DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0;DeltaSimDB.iterations=10;S.changed();S.Draw()
local a=S.profile()
assert(a.ap==1265 and a.agility==551)
assert(a.poisons.mh.kind=="DP" and a.poisons.oh.kind=="IP")
assert(a.stones[16]==18262 and a.stones[17]==18262 and a.buffs.windfuryTotem)
assert(a.equipment[16]==S.live.gear[16])
assert(not W.trying() and not seen(T["bar.trying"]))
for _,q in ipairs({{"goals",2},{"fight",3},{"work",5},{"settings",4},{"gear",1},{"work",5}}) do press(T["tab."..q[1]]);assert(A.page==q[2] and not S.lastDrawError) end
for _,room in ipairs({"sets","target","prep","talents","pieces"}) do press(T["room."..room]);assert(W.room==room and not S.lastDrawError) end
-- An outfit kept under a name comes back whole, and what the character wears never moves.
local old=S.live.gear[16]
W.change(function(b) M.equip(b,16,19019) end);mockFinish()
press(T["room.sets"]);press(T["sets.keepShort"]);assert(#S.state.saved==1 and S.state.saved[1].gear[16]==19019)
W.reset();mockFinish();assert(S.sheet.gear[16]==old)
W.rooms.sets.key="setsaved1/"..S.state.saved[1].name;S.Draw();press(T["sets.try"]);mockFinish()
assert(S.sheet.gear[16]==19019 and S.live.gear[16]==old);W.reset();mockFinish()
-- Every place and every aspect of it draws.
for _,slot in ipairs(M.slots) do
 for _,aspect in ipairs({"item","enchant","suffix","poison","stone"}) do W.enter("pieces");W.rooms.pieces.pick(slot,aspect);S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
end
-- One point put on a talent, then taken back. An illegal one is refused.
press(T["room.talents"]);press(T["talent.clear"]);assert(M.points(S.sheet.talents)==0)
local first=DeltaSimData.talentTrees[1].talents[1]
local cell;for _,c in ipairs(S.layout()) do if c.k=="hit" and c.spell==first.spell then cell=c end end
clickAt(cell.x+5,cell.y+5);assert(M.points(S.sheet.talents)==1 and S.sheet.talents[first.key]==1)
clickAt(cell.x+5,cell.y+5,"RightButton");assert(M.points(S.sheet.talents)==0)
local last=DeltaSimData.talentTrees[2].talents[#DeltaSimData.talentTrees[2].talents]
for _,c in ipairs(S.layout()) do if c.k=="hit" and c.spell==last.spell then clickAt(c.x+5,c.y+5);break end end
assert(M.points(S.sheet.talents)==0 and S.message and seen(S.message:sub(1,20)))
press(T["talent.back"]);assert(S.same(S.sheet.talents,S.live.talents));S.stop()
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
DeltaSimDB.iterations=10;A.navigate(4)
S.simulate(false);assert(S.busy)
local frames=0
while advance() do frames=frames+1;assert(frames<5000) end
assert(S.results and S.results.dps>0)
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
-- A point learned in the window of the game. The tree of a profession sends the same event and changes nothing.
S.message="intact";mockEvent("TRAIT_CONFIG_UPDATED",99);assert(S.message=="intact")
local spent=M.points(S.live.talents)
for _,v in ipairs(DeltaSimData.talentTrees[1].talents) do if rank[v.def]>0 then rank[v.def]=rank[v.def]-1;break end end
mockCombat=true;mockEvent("TRAIT_CONFIG_UPDATED",1187);assert(M.points(S.live.talents)==spent);mockCombat=false
mockEvent("TRAIT_CONFIG_UPDATED",1187);assert(M.points(S.live.talents)==spent-1 and M.points(S.sheet.talents)==spent-1)
for _,v in ipairs(DeltaSimData.talentTrees[1].talents) do rank[v.def]=t[v.key] or 0 end
mockEvent("TRAIT_CONFIG_LIST_UPDATED");assert(DeltaSimCharacter.TalentString(S.sheet.talents)==real.code)
-- The preparation, all of it or nothing, and one click for each poison.
A.lab("prep");S.open();S.simulate(false);S.stop()
press(T["prep.none"]);S.read()
assert(not next(S.profile().buffs) and not next(S.sheet.stones) and not next(S.sheet.poisons) and not next(S.sheet.consumes))
press(T["prep.raid"]);assert(S.profile().buffs.windfuryTotem and S.sheet.stones[16]==18262)
local prev=M.copy(S.sheet.poisons.mh)
press(string.format(T["prep.hand"],M.slotNames[16]));assert(W.room=="pieces" and W.rooms.pieces.slot==16 and W.rooms.pieces.aspect=="poison")
-- Both hands are chosen together: the first pair with another poison in the main hand.
for _,q in ipairs(W.rooms.pieces.shown) do
 local m=q.couple and q.couple[1]
 if m and not (m.kind==prev.kind and m.rank==prev.rank) then press(M.slotNames[16]..": "..q.main.name.."\n"..M.slotNames[17]..": "..q.off.name);break end
end
S.read();assert(S.sheet.poisons.mh.kind~=prev.kind or S.sheet.poisons.mh.rank~=prev.rank);S.stop()
SlashCmdList.DELTASIM("poison mh auto")
C_PaperDollInfo={GetTemporaryEnchantmentInfo=function(slot)return {enchantID=slot==16 and 627 or 625} end}
S.read();assert(S.live.poisons.mh.kind=="DP")
assert(not M.validTalents(DeltaSimCharacter.ParseTalentString("999")))
assert(not M.validTalents({AdrenalineRush=1}))
C_Traits=nil;C_PaperDollInfo=nil
S.state.talentString=real.code;S.restore()
-- A client that cannot measure time still cuts a long fight into frames.
local profiler=debugprofilestop
A.navigate(4);DeltaSimDB.duration=180;S.newSeed();debugprofilestop=nil;GetTime=function() return 1 end
S.simulate(false);assert(advance() and S.busy)
S.stop();debugprofilestop=profiler
S.frame:Hide()
echo("UI, profiles, inventory, talent ranks, rotations, runner, manual and automatic reads OK")
