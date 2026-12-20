local S,M,db,D=RogueSim,RogueSimProfiles,RogueSimCatalog,RogueSimSources
local P,I,J=S.planner,S.insights,S.journal
local equipped=M.preset(3,true)
equipped.ench[3]=nil
function GetInventoryItemID(unit,slot) return equipped.gear[slot] end
function GetInventoryItemLink(unit,slot) if equipped.gear[slot] then return mockItem(equipped.gear[slot],equipped.ench[slot]) end end
mockEvent("ADDON_LOADED","RogueSim")
local d=RogueSimDB
d.duration=15;d.durationVariation=0;d.iterations=18
d.talentString=RogueSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
local function finish()
 mockDrain(40000)
 assert(not P.running and not P.lastError and not S.lastDrawError,P.lastError or S.lastDrawError)
end
local function label(text)
 for _,cmd in ipairs(S.layout()) do
  if cmd.k=="label" and cmd.text:find(text,1,true) then return true end
 end
end
local function find(mode,id,slot)
 P.open(mode);P.query=tostring(id);P.slot=slot or 0;P.run();finish()
end
local r=D.release
local function released(t)
 return t.phase and r.phases[t.phase] and t.phase<=r.current or false
end
assert(r.phases[r.current] and not r.phases[r.unknown])
assert(not P.fitsPhase({}) and not P.fitsPhase({phase=r.unknown},100))
assert(P.fitsPhase({},0) and P.fitsPhase({phase=r.unknown},0))
local items,enchants,instances,raids=0,0,0,0
local zones={}
for id,it in pairs(db.items) do
 assert((P.fitsPhase(it) or false)==released(it) and P.fitsPhase(it,0))
 if released(it) then
  items=items+1
  for _,src in ipairs(I.where(id)) do if src[1]<=2 then zones[src[2]]=true end end
 end
end
for _,e in ipairs(db.enchants) do
 assert((P.fitsPhase(e) or false)==released(e) and P.fitsPhase(e,0))
 if released(e) then enchants=enchants+1 end
end
for _,z in ipairs(P.zoneList) do
 if z~=0 then
  assert(not not P.zoneAllowed(z)==not not zones[z])
  if P.zoneAllowed(z) then
   instances=instances+1
   if D.kind[z]==2 then raids=raids+1 end
  end
 end
end
find(1,17068)
assert(P.phase==r.current and #P.rows>0 and label("Contenu sorti"))
clickAt(70,354);clickAt(528,226)
assert(label("Onyxia") and (not not label("Naxxramas"))==(not not zones[3456]))
clickAt(932,181)
clickAt(87,389)
assert(label(items.." objets") and label("Tout le contenu"))
assert(r.phases[2] or not label("Phase 2"))
clickAt(420,370)
local hidden=not released(db.items[23041])
find(1,23041)
assert((#P.rows==0)==hidden and not S.state.showUnreleased)
if hidden then clickAt(610,461) else J.select("phase",0) end
finish()
assert(P.phase==0 and S.state.showUnreleased and #P.rows>0 and P.rows[1].v.id==23041)
find(5,23041)
assert(P.phase==0 and #P.rows==1 and P.rows[1].area==3456)
clickAt(70,354);clickAt(528,226)
assert(label("Naxxramas"));clickAt(932,181)
J.select("zone",3456);finish()
clickAt(87,389,"RightButton");finish()
assert(P.phase==r.current and not S.state.showUnreleased and P.zone==(zones[3456] and 3456 or 0))
assert((#P.rows==0)==hidden)
S.state.wishes={[23041]=true}
find(4,23041)
assert((#P.rows==0)==hidden and I.has(23041))
if hidden then assert(label("favori masqué")) end
J.select("phase",0);finish()
assert(#P.rows>0 and I.has(23041))
find(3,2717,3)
assert(P.phase==0 and #P.rows>0 and P.rows[1].ench.apply==29483)
local shouldShow=released(P.rows[1].ench)
clickAt(70,314);assert(label(enchants.." enchantements"))
clickAt(420,370);finish()
assert((#P.rows>0)==shouldShow and P.phase==r.current)
J.select("phase",0);finish()
P.open(1);clickAt(199,175)
assert(P.phase==r.current and not S.state.showUnreleased and I.has(23041))
P.stop()
print("Release filter OK:",items,"items,",enchants,"enchants,",instances,"instances,",raids,"raids")
