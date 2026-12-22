-- Only what exists in the game today is proposed. The rest waits for the player to ask for it.
local S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
local P,I,B,W=S.planner,S.insights,S.bench,S.workshop
local R=W.rooms.pieces
local equipped=M.preset(3,true)
equipped.ench[3]=nil
function GetInventoryItemID(unit,slot) return equipped.gear[slot] end
function GetInventoryItemLink(unit,slot) if equipped.gear[slot] then return mockItem(equipped.gear[slot],equipped.ench[slot]) end end
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
d.duration=15;d.durationVariation=0;d.iterations=18
d.talentString=DeltaSimPresets[3].code
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local function finish() mockDrain(60000);S.Draw();assert(not B.error and not S.lastDrawError,B.error or S.lastDrawError) end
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
for z in pairs(zones) do instances=instances+1;if D.kind[z]==2 then raids=raids+1 end end
-- The room of the pieces: the whole catalogue of a place, minus what is not out.
local function list(slot,aspect,query)
 SlashCmdList.DELTASIM("atelier");R.pick(slot,aspect);R.query=query or "";R.filter="all";S.Draw()
 for _,q in ipairs(R.rows) do if q.info or q.enchant then assert(P.fitsPhase(q.info or q.enchant,P.defaultPhase()),q.key) end end
 return #R.rows
end
local hidden=not released(db.items[23041])
assert(P.defaultPhase()==r.current and not S.state.showUnreleased)
assert(list(16,"item","17068")==1 and (list(13,"item","23041")==0)==hidden)
local trinkets,threads=list(13,"item"),list(3,"enchant")
local later;for _,e in ipairs(db.enchants) do if e.apply==29483 then later=e end end
local function thread() for _,q in ipairs(R.rows) do if q.enchant==later then return true end end return false end
assert(later.id==2717 and (list(3,"enchant","2717")>1 and thread())==released(later))
-- A followed piece that is not out stays followed, and stays out of the list.
S.state.wishes={[23041]=true};R.pick(13,"item");R.filter="wish";S.Draw()
assert((#R.rows==0)==hidden and I.has(23041));R.filter="all"
-- The setting shows everything, on every page at once, and is kept for this character alone.
SlashCmdList.DELTASIM("reglages");press("Mon combat");press("Contenu à venir")
assert(S.state.showUnreleased and P.defaultPhase()==0)
assert(list(13,"item","23041")==1 and list(13,"item")>trinkets and list(3,"enchant","2717")>1 and thread() and list(3,"enchant")>=threads)
R.pick(13,"item");R.filter="wish";S.Draw();assert(#R.rows==1 and R.rows[1].id==23041);R.filter="all";finish()
DeltaSimDB.goalsAuto=true;SlashCmdList.DELTASIM("objectifs")
local G=S.goals
local function collected() G.quiet=nil;G.stop();G.sign,G.collected=nil,nil;G.wake();for i=1,4000 do if G.collected then break end;advance() end;assert(G.collected and not G.error,G.error);G.stop();return #G.rows,G.place(3456) end
local all,naxx=collected()
assert(naxx and D.kind[3456]==2)
SlashCmdList.DELTASIM("reglages");press("Mon combat");press("Contenu à venir")
assert(not S.state.showUnreleased and P.defaultPhase()==r.current and I.has(23041))
SlashCmdList.DELTASIM("objectifs")
local now,gone=collected()
assert(now<all and (gone~=nil)==(zones[3456]~=nil))
for _,row in ipairs(G.rows) do assert(released(row.item.info),row.item.name) end
assert((list(13,"item","23041")==0)==hidden and list(13,"item")==trinkets)
echo("Release filter OK:",items,"items,",enchants,"enchants,",instances,"instances,",raids,"raids")
