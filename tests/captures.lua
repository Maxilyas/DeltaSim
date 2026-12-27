-- Forever links reproduced from the two equipment comparisons (level 60, Combat).
local S,L,C,M=DeltaSim,DeltaSim.loot,DeltaSimCharacter,DeltaSimProfiles
local worn=M.preset(3,true)
assert(M.equip(worn,3,12082) and M.equip(worn,15,8259))
worn.ench[3]=nil
worn.ench[15]=849
local cloakLink
function GetInventoryItemID(unit,slot) return worn.gear[slot] end
function GetInventoryItemLink(unit,slot)
 if slot==15 and cloakLink then return cloakLink end
 if worn.gear[slot] then return mockItem(worn.gear[slot],worn.ench[slot]) end
end
local power="item:10108:849:::::::60:1485::1:1:12733:1:28:5239:::::"
local colored="|cnIQ2:|H"..power.."|h[Wanderer's Cloak of Power]|h|r"
local agi="item:10108:849:::::::60:1485::1:2:99999:12728:1:28:12733:::::"
local raw=mockItem(10108,849)
local red=mockItem(8250)
local id,ench,sid=C.LinkParts(power)
assert(id==10108 and ench==849 and sid==12733)
assert(L.parse(power).key==L.parse(colored).key and L.parse(agi).key~=L.parse(power).key)
assert(L.parse(agi).suffix==12728)
assert(L.parse("|cFF00FF00|H"..power.."|h[Cape du voyageur de puissance]|h|r").suffix==12733)
assert(L.parse("|Hitem:10108:247|h[Wanderer's Cloak of Power]|h").suffix==12733)
assert(L.parse(mockItem(10108,247,-12733)).suffix==12733)
assert(L.parse(mockItem(10108,247,12733)).suffix==12733)
assert(not L.parse("item:10108:12733:12733:::::12733:60:1485::1:1:777:1:28:12733").suffix)
assert(not L.parse("item:10108:849:::::::60:1485::1:2:12733:12728").suffix)
assert(not L.parse("item:10108:849:::::::60:1485::1:2:12733").suffix)
assert(not L.parse(raw).suffix and not L.parse(mockItem(10108,849,12737)).suffix)
mockBags[0]={power,agi,red}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration,d.durationVariation,d.detailed=45,0,true
d.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
assert(S.live.gear[15]==8259 and S.live.ench[15]==849 and not S.live.pendingLinks)
assert(S.auto.total==3 and L.bags[1].result~=L.bags[2].result)
local r,jobs=L.plan(L.parse(colored))
local a,b=jobs[1],jobs[2]
assert(#r.notes==0 and r.rows[1].ench==849 and b.stats.ap-a.stats.ap==26)
assert(b.stats.agi-a.stats.agi==-11 and b.stats.sta-a.stats.sta==-2)
local base=L.baseline()
base.ench[15]=nil
assert(a.stats.agi-M.build(base,d).stats.agi==3)
assert(M.equip(base,15,10108))
base.suffix[15]=12733
assert(b.stats.agi-M.build(base,d).stats.agi==3)
assert(L.plan(L.parse(raw)).error)
local tip=GameTooltip
local function has(s) return tip:body():find(s,1,true) end
tip:hover(colored)
assert(has("DPS") and has("Agility") and not has("illisible"),tip:body())
tip:hover(raw,"GetBagItem",{0,1})
assert(has("DPS") and has("Agility"),tip:body())
tip:hover(raw,"GetBagItem",{0,3});mockDrain()
assert(has("Suffixe du butin illisible") and not has("DPS"),tip:body())
tip:hover(colored)
assert(has("DPS") and not has("illisible"),tip:body())
-- Character, bag and loot must all use the same normalized bonus.
mockStart(830,colored,30);mockStep();mockFinish()
assert(L.active.item.suffix==12733 and L.active.item.result.best.ench==849)
mockEnd(830);mockDrain()
local function shoulder(mob)
 d.target.mob=mob
 S.changed();mockDrain()
 local comp,p=L.plan(L.parse(red))
 local ref,rep=p[1],p[2]
 assert(#comp.notes==0 and not comp.rows[1].ench)
 assert(math.abs(ref.hit-rep.hit-1.5)<1e-8 and math.abs(ref.spellHit-rep.spellHit-1.5)<1e-8)
 assert(ref.stats.ap-rep.stats.ap==(mob==3 and 30 or 12))
 assert(rep.stats.agi-ref.stats.agi==4 and rep.stats.int-(ref.stats.int or 0)==15)
 local prepared=DeltaSimEngine.Prepare(ref)
 assert(math.abs(prepared.mhTable.hit-ref.hit/100)<1e-8 and math.abs(prepared.ohTable.hit-ref.hit/100)<1e-8)
 tip:hover(red,"GetBagItem",{0,3})
 -- Sixty fights can already settle it: whether the hover asks for more depends on the draw.
 if not mob then assert(S.verdict.current(L.bags[3]).samples==60 and has("DPS"),tip:body()) end
 mockDrain()
 assert(({[60]=true,[200]=true,[600]=true})[S.verdict.current(L.bags[3]).samples] and not has("Affinage") and not has("combats"),tip:body())
 assert(has("Draconien") and has(mob==3 and "+18 PA (actif)" or "+18 PA (inactif)"),tip:body())
 local result=L.bags[3].result
 assert(result.best and result.best.delta<0)
 local left=DeltaSimEngine.Run(ref,result.n,S.seed)
 local right=DeltaSimEngine.Run(rep,result.n,S.seed)
 local diff,margin=S.pairedDiff(left.samples,right.samples)
 assert(math.abs(result.best.delta-diff)<1e-8 and math.abs(result.best.margin-margin)<1e-8)
end
shoulder(nil)
shoulder(3)
L.open(1);L.pick=L.bags[1]
L.tryOn(L.pick.result.best);mockFinish()
assert(S.sheet.gear[15]==10108 and S.sheet.suffix[15]==12733 and S.sheet.ench[15]==849)
assert(S.live.gear[15]==8259)
local preview
for _,region in ipairs(S.layout()) do
 if region.slot==15 and region.item==10108 and region.previewLink then preview=region.previewLink end
end
local _,previewEnchant,previewSuffix=C.LinkParts(preview)
assert(previewEnchant==849 and previewSuffix==12733)
worn.gear[15]=10108;cloakLink=power
mockEvent("PLAYER_EQUIPMENT_CHANGED",15);mockDrain()
assert(S.live.suffix[15]==12733 and L.bags[1].result.best.delta==0)
cloakLink=agi
mockEvent("UNIT_INVENTORY_CHANGED","player");mockDrain()
assert(S.live.suffix[15]==12728 and L.bags[2].result.best.delta==0)
cloakLink=raw
mockEvent("UNIT_INVENTORY_CHANGED","player");mockDrain()
assert(L.bags[1].result.rows[1].error=="Suffixe porté illisible")
cloakLink=power
mockEvent("ITEM_DATA_LOAD_RESULT",10108,true);mockDrain()
assert(S.live.suffix[15]==12733 and not S.live.pendingLinks and L.bags[1].result.best.delta==0)
assert(not S.lastDrawError and not S.auto.lastError and not S.auto.lastTipError)
echo("Forever 10108/8259 with Agility +3 and 12082/8250 with and without Dragonkin AP OK")
