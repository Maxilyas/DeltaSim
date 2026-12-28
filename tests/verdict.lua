-- Same item, seed, sample count and worn enchant: the bags, the bank, a roll and the workshop give one number.
local S,M=DeltaSim,DeltaSimProfiles
local L,I,V,W,B=S.loot,S.insights,S.verdict,S.workshop,S.bench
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
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration,d.durationVariation,d.talentString=45,0,DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local function finish()
 mockDrain(60000)
 assert(not B.error and not S.lastDrawError,B.error or S.lastDrawError)
end
local function has(view,label)
 for _,cmd in ipairs(view) do
  if cmd.k=="label" and cmd.text:find(label,1,true) then return true end
 end
end
local function close(a,b) assert(math.abs(a-b)<1e-8,tostring(a).." vs "..tostring(b)) end
-- The same piece in the workshop, where the sheet wears the real equipment.
local pieces=W.rooms.pieces
local function check(item,slots)
 local r
 for _,slot in ipairs(slots) do
  SlashCmdList.DELTASIM("atelier");pieces.pick(slot,"item");pieces.query=tostring(item.id);S.Draw();finish()
  assert(#pieces.rows==1 and pieces.rows[1].id==item.id)
  local v=pieces.rows[1].value
  assert(v and v.n>=B.firm)
  L.calculate(item,v.n);finish()
  r=item.result
  assert(r and r.n==v.n and r.best and #r.rows==#slots)
  local row;for _,z in ipairs(r.rows) do if z.slot==slot then row=z end end
  assert(row and row.index and row.ench==b.ench[slot])
  close(v.base,r.dps);close(v.dps,row.dps);close(v.delta,row.delta)
  -- The same fights. The loot chooses between two places and widens its margin, a list of one place does not.
  local _,jobs=L.plan(item)
  local one,two=DeltaSimEngine.Run(jobs[1],r.n,S.seed).samples,DeltaSimEngine.Run(jobs[row.index],r.n,S.seed).samples
  close(v.margin,select(2,S.pairedDiff(one,two,r.n,1)));close(row.margin,select(2,S.pairedDiff(one,two,r.n,#slots)))
 end
 -- The longest series is the one that stays.
 r=S.auto.cached(item.key);item.result=r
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
W.reset();finish()
local r=check(w,{16,17})
for _,row in ipairs(r.rows) do
 echo(string.format("Deathbringer slot %d, %d fights, enchant %d, bags and workshop %+.4f +/- %.4f DPS",
  row.slot,r.n,row.ench,row.delta,row.margin))
end
assert(L.bank[1].result==r)
local tip=GameTooltip
DeltaSimDB.detailed=true
tip:hover(weapon)
local body=tip:body()
assert(body:find("Crusader") and body:find("Agility") and not body:find("Fiery Weapon"))
tip:hover(nil,"GetBagItem",{6,1});assert(body==tip:body())
mockRolls[404]={link=weapon,ends=mockTime+25}
tip:hover(nil,"GetLootRollItem",{404});assert(body==tip:body())
mockRolls[404]=nil
tip:Hide()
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
check(L.bags[2],{11,12})
local hat=L.bags[3]
local partial=check(hat,{1})
assert(B.face(pieces.rows[1].value)=="same" and pieces.rows[1].value.note)
assert(I.summary(partial,partial.best)=="Calcul partiel")
tip:hover(hat.link);assert(tip:body():find("Un effet n’est pas compté"),tip:body());tip:Hide()
L.open(1);L.pick=hat;S.Draw();assert(has(S.layout(),"À vérifier"))
-- A two-slot item whose second slot really is incompatible needs no adjustment.
local trinket=L.parse(mockItem(11815))
local one,jobs=L.plan(trinket)
assert(#one.rows==2 and #jobs==2)
local a=DeltaSimEngine.Run(jobs[1],20,S.seed)
local z=DeltaSimEngine.Run(jobs[2],20,S.seed)
L.score(one,{a,z},20,20)
local _,margin=S.pairedDiff(a.samples,z.samples)
close(one.best.margin,margin)
local roll={item=hat,seconds=25}
local row=partial.best
partial.notes={};partial.slotNotes=nil;row.note=nil
for _,case in ipairs({
 {3,2,"Gain probable","C’est mieux"},{-3,2,"Perte probable","Moins bien"},
 {2,2,"Écart incertain","Trop proche"},{-2,2,"Écart incertain","Trop proche"},{0,.5,"Écart incertain","Trop proche"},
 {0,0,"DPS identique","Pareil"},{3,0,"Estimation","C’est mieux",true},{0,0,"Calcul partiel","À vérifier",false,"Effet incomplet"}
}) do
 local delta,m,label,answer,preview,note=unpack(case)
 row.delta,row.margin,row.note=delta,m,note
 partial.preview,partial.n,partial.notes=preview,preview and 12 or 200,note and {note} or {}
 local v=V.of(hat,partial)
 assert(I.summary(partial,row)==label and select(2,V.answer(v.rows[v.best]))==answer,label)
 assert(has(S.rollLayout(roll),label),label)
 L.pick=hat;assert(has(S.layout(),answer),answer)
 mockTime=mockTime+1;tip:hover(hat.link) -- its sentences hold for a second (Auto.lua)
 assert(tip:body():find((V.phrase(v.rows[v.best],nil,true)),1,true) and (tip:body():find("Mieux",1,true)~=nil)==(label=="Gain probable"),tip:body())
 tip:Hide()
end
assert(S.live.ench[16]==1900 and S.live.ench[17]==2564)
echo("DPS verdicts, real partial item, boundaries, worn enchants, bank, roll and workshop parity OK")
