-- Same item, sheet, seed, sample count and worn enchant, with or without a slot filter.
local S,M=RogueSim,RogueSimProfiles
local L,P,I=S.loot,S.planner,S.insights
local b=M.preset(3,true)
assert(M.equip(b,10,226828) and M.equip(b,9,nil))
b.ench[10]=8206
b.ench[16],b.ench[17]=1900,2564
function GetInventoryItemID(_,slot) return b.gear[slot] end
function GetInventoryItemLink(_,slot)
 if b.gear[slot] then return mockItem(b.gear[slot],b.ench[slot]) end
end
local weapon=mockItem(17068,803)
-- Admiral’s Hat only changes stamina. The Gigaflux helmet still has an unresolved lightning roll.
assert(not M.partialItem(10030) and M.partialItem(9492))
mockBags[0]={weapon,mockItem(280212),mockItem(9492)}
mockBags[6]={mockItem(17068)}
mockEvent("ADDON_LOADED","RogueSim")
local d=RogueSimDB
d.duration,d.durationVariation,d.talentString=45,0,RogueSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local function finish()
 mockDrain(40000)
 assert(not P.running and not P.lastError and not S.lastDrawError,P.lastError or S.lastDrawError)
end
local function has(view,label)
 for _,cmd in ipairs(view) do
  if cmd.k=="label" and cmd.text:find(label,1,true) then return true end
 end
end
local function close(a,b) assert(math.abs(a-b)<1e-8,tostring(a).." vs "..tostring(b)) end
local function check(item,slot,expected)
 L.calculate(item,200);finish()
 local r=item.result
 assert(r and r.n==200 and r.best)
 P.open(1);P.query=tostring(item.id);P.phase=0;P.availability=0;P.slot=slot or 0
 P.run();finish()
 assert(#P.rows==expected,#P.rows)
 for _,q in ipairs(P.rows) do
  local v=q.value
  local row
  for _,z in ipairs(r.rows) do if z.slot==q.slot then row=z end end
  assert(row and row.index and q.applied==row.ench and row.ench==b.ench[q.slot])
  assert(v.n==r.n)
  close(v.base,r.dps);close(v.dps,row.dps);close(v.delta,row.delta);close(v.margin,row.margin)
  assert(I.planVerdict(v)==I.summary(r,row))
 end
 return r
end
local trial=M.copy(S.sheet)
trial.ench[16],trial.ench[17]=nil,1900
S.replace(trial);finish()
assert(S.live.ench[16]==1900 and S.live.ench[17]==2564)
mockEvent("BANKFRAME_OPENED");finish()
local w=L.bags[1]
local unknown=L.baseline()
unknown.gear[16]=999999999
local profile,reason=L.replacement(unknown,w,16)
assert(not profile and reason=="Pièce portée inconnue")
local r=check(w,nil,2)
for _,row in ipairs(r.rows) do
 print(string.format("Deathbringer slot %d, %d fights, enchant %d, loot and planner %+.4f +/- %.4f DPS",
  row.slot,r.n,row.ench,row.delta,row.margin))
end
assert(L.bank[1].result==r)
local tip=GameTooltip
tip:hover(weapon)
local body=tip:body()
assert(body:find("Crusader") and body:find("Agility") and not body:find("Fiery Weapon"))
tip:hover(nil,"GetBagItem",{6,1});assert(body==tip:body())
mockRolls[404]={link=weapon,ends=mockTime+25}
tip:hover(nil,"GetLootRollItem",{404});assert(body==tip:body())
mockRolls[404]=nil
tip:Hide()
-- Do not satisfy the single-hand query from the preceding two-hand run.
P.cache={};P.entries=0
check(w,17,1)
-- A warning specific to one hand must not taint the other verdict.
local original=M.build
M.build=function(sheet,settings)
 local p=original(sheet,settings)
 if sheet.gear[16]==17068 then p.warnings[#p.warnings+1]="Effet de main droite incomplet" end
 return p
end
local mixed=L.plan(w)
M.build=original
assert(mixed.slotNotes and #mixed.notes==1)
mixed.n=200
for _,row in ipairs(mixed.rows) do
 row.delta,row.margin=3,1
 assert(I.summary(mixed,row)==(row.slot==16 and "Calcul partiel" or "Gain probable"))
end
check(L.bags[2],nil,2)
local hat=L.bags[3]
local partial=check(hat,nil,1)
assert(I.summary(partial,partial.best)=="Calcul partiel")
tip:hover(hat.link);assert(tip:body():find("Calcul partiel"));tip:Hide()
assert(has(S.layout(),"Calcul partiel"))
-- A two-slot item whose second slot really is incompatible needs no adjustment.
local trinket=L.parse(mockItem(11815))
local one,jobs=L.plan(trinket)
assert(#one.rows==2 and #jobs==2)
local a=RogueSimEngine.Run(jobs[1],20,S.seed)
local z=RogueSimEngine.Run(jobs[2],20,S.seed)
L.score(one,{a,z},20,20)
local _,margin=S.pairedDiff(a.samples,z.samples)
close(one.best.margin,margin)
local q=P.rows[1]
local roll={item=hat,seconds=25}
local row=partial.best
partial.notes={};partial.slotNotes=nil;row.note=nil
for _,case in ipairs({
 {3,2,"Gain probable"},{-3,2,"Perte probable"},
 {2,2,"Écart incertain"},{-2,2,"Écart incertain"},{0,.5,"Écart incertain"},
 {0,0,"DPS identique"},{3,0,"Estimation",true},{0,0,"Calcul partiel",false,"Effet incomplet"}
}) do
 local delta,m,label,preview,note=unpack(case)
 row.delta,row.margin,row.note=delta,m,note
 partial.preview,partial.n,partial.notes=preview,preview and 12 or 200,note and {note} or {}
 local v=q.value
 v.delta,v.margin,v.n,v.note=delta,m,partial.n,note
 assert(I.summary(partial,row)==label and I.planVerdict(v)==label,label)
 assert(has(S.rollLayout(roll),label),label)
 S.tab=7;L.pick=hat;assert(has(S.layout(),label),label)
 S.tab=8
 if label~="Gain probable" and label~="Perte probable" then assert(has(S.layout(),label),label) end
 tip:hover(hat.link)
 if label~="Gain probable" and label~="Perte probable" then assert(tip:body():find(label,1,true),tip:body()) end
 tip:Hide()
end
assert(S.live.ench[16]==1900 and S.live.ench[17]==2564 and S.sheet.ench[16]==nil)
print("DPS verdicts, real partial item, boundaries, filters, worn enchants, bank and roll parity OK")
