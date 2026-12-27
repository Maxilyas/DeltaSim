-- Simulated gear can differ from worn gear. All comparisons take the latter's enchant by slot.
local S,M,L=DeltaSim,DeltaSimProfiles,DeltaSim.loot
local preset=M.preset(3,true)
assert(M.equip(preset,10,226828) and M.equip(preset,9,nil))
preset.ench[10],preset.ench[16],preset.ench[17]=8206,1900,2564
local pending=false
function GetInventoryItemID(unit,slot)return preset.gear[slot] end
function GetInventoryItemLink(unit,slot)
 if pending and slot==10 then return nil end
 if preset.gear[slot] then return mockItem(preset.gear[slot],preset.ench[slot]) end
end
local hand=mockItem(15063,931)
local raw=mockItem(15063)
local weapon=mockItem(17068,803)
mockBags[0]={hand,raw,weapon}
mockBags[6]={hand}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.detailed=true
DeltaSimDB.duration=45
DeltaSimDB.durationVariation=0
DeltaSimDB.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local tip=GameTooltip
local function has(s) return tip:body():find(s,1,true) end
assert(S.auto.total==2 and L.bags[1].link~=L.bags[2].link and L.bags[1].result==L.bags[2].result)
tip:hover(hand)
assert(has("Greater Agility") and not has("Minor Haste"),tip:body())
assert(has("Perdu · Darkmantle (4)") and has("Actif · Devilsaur (2)"),tip:body())
local r,jobs=L.plan(L.parse(hand))
local clean,cleanJobs=L.plan(L.parse(raw))
assert(S.same(jobs,cleanJobs) and r.rows[1].ench==8206 and clean.rows[1].ench==8206)
local b=L.baseline()
assert(M.equip(b,10,15063))
assert(S.same(M.build(b,DeltaSimDB),jobs[2]))
local edited=M.copy(S.sheet)
edited.ench[10]=927
S.replace(edited);mockDrain()
assert(L.plan(L.parse(hand)).rows[1].ench==8206)
mockEvent("BANKFRAME_OPENED");mockDrain()
assert(L.bank[1].result==L.bags[1].result and L.bank[1].result.best.ench==8206)
mockEvent("BANKFRAME_CLOSED");mockDrain()
-- Two weapons or two rings must remain separate comparisons.
local w,p=L.plan(L.parse(weapon))
assert(w.rows[1].ench==1900 and w.rows[2].ench==2564)
for _,z in ipairs(p) do assert(z.enchants.mh==1900 and z.enchants.oh==2564) end
local rr=L.plan(L.parse(mockItem(280212,931)))
assert(#rr.rows==2 and rr.rows[1].index and rr.rows[2].index and not rr.rows[1].ench and not rr.rows[2].ench)
tip:hover(weapon)
assert(has("Crusader") and has("Agility") and not has("Fiery Weapon"))
-- Same item ID, only the enchant changes. A dropped cache entry must refresh the visible tip.
tip:hover(hand)
local old=L.bags[1].result
preset.ench[10]=nil
mockEvent("UNIT_INVENTORY_CHANGED","player");mockDrain()
assert(L.bags[1].result~=old and not L.bags[1].result.best.ench and has("Moins bien que tes gants") and not has("enchantement") and not has("Greater Agility"),tip:body())
local unenchanted,none=L.plan(L.parse(hand))
assert(not unenchanted.rows[1].ench)
b=L.baseline();assert(M.equip(b,10,15063) and S.same(M.build(b,DeltaSimDB),none[2]))
mockStart(700,hand,40);mockStep();mockFinish()
assert(L.active.item.result.best and not L.active.item.result.best.ench)
mockEnd(700);mockDrain()
-- Missing or incompatible enchants must not be silently treated as an empty enchant.
preset.ench[10]=999999
mockEvent("UNIT_INVENTORY_CHANGED","player");mockDrain()
assert(not L.bags[1].result.best and has("Enchantement porté inconnu"),tip:body())
pending=true
mockEvent("PLAYER_EQUIPMENT_CHANGED",10);mockDrain()
assert(not L.bags[1].result.best and has("Enchantement porté en attente"),tip:body())
pending=false;preset.ench[10]=8206
mockEvent("ITEM_DATA_LOAD_RESULT",226828,true);mockDrain()
assert(L.bags[1].result.best.ench==8206 and has("Greater Agility"))
-- Try-on must carry the calculated enchant, even when the working sheet used a different one.
SlashCmdList.DELTASIM("sacs");mockDrain()
L.select(L.bags[1]);S.Draw();press("Essayer sans l’équiper");mockFinish()
assert(S.sheet.gear[10]==15063 and S.sheet.ench[10]==8206 and S.live.gear[10]==226828)
local found=false
for _,v in ipairs(S.layout()) do
 if v.item==15063 and v.slot==10 then
  found=true
 end
end
assert(found and not S.lastDrawError and not S.auto.lastError and not S.auto.lastTipError)
-- In the workshop, the same gloves name the set they complete on this sheet.
S.essential.lab("pieces",10);S.workshop.rooms.pieces.query="15063";S.Draw();mockDrain(60000);S.Draw()
found=nil
for _,v in ipairs(S.layout()) do
 if v.k=="hit" and v.item==15063 and v.nativeTip and v.nativeTip:find("Devilsaur Armor",1,true) then
  assert(v.nativeTip:find("2 pièces",1,true) and v.nativeTip:find("Actif",1,true),v.nativeTip);found=true
 end
end
assert(found)
echo("Worn-slot enchant parity: gloves, re-enchant, empty slot, both hands and rings, bag, bank, loot, tooltip and try-on OK")
