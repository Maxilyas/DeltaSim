-- The workshop through its real buttons: the enchants of a place, a piece with its native tooltips, the known builds.
local S,M,E,db=DeltaSim,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
local W,B,T=S.workshop,S.bench,S.texts
local R=W.rooms.pieces
DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0;DeltaSimDB.iterations=60;S.changed()
local function settle() mockDrain(60000);S.Draw();assert(not B.error and not S.lastDrawError,B.error or S.lastDrawError) end
-- A stand-in for the tooltips of the game: what was asked, and every line.
local function tip()
 local t={texts={}}
 function t:GetWidth()return 300 end
 function t:GetHeight()return 425 end
 function t:SetScale()end
 function t:ClearAllPoints()end
 function t:SetPoint()end
 function t:ClearLines()self.texts,self.item,self.spell,self.slot,self.link={},nil,nil,nil,nil end
 function t:SetOwner(b)self.owner=b end
 function t:IsOwned(b)return self.owner==b end
 function t:Show()self.shown=true end
 function t:Hide()self.shown=false end
 function t:SetSpellByID(id)self.spell=id;self.texts={"Native recipe"} end
 function t:SetItemByID(id)self.item=id;self.texts={id==252488 and "Forceful Rugged Armor Kit" or db.items[id].name} end
 function t:SetHyperlink(link)self.link=link;self:SetItemByID(tonumber(link:match("item:(%d+)"))) end
 function t:SetInventoryItem(unit,slot)assert(unit=="player");self.slot=slot;self.texts={"Equipped"} end
 function t:SetText(text)self.texts={text} end
 function t:NumLines()return #self.texts end
 function t:AddLine(text)self.texts[#self.texts+1]=text end
 -- A number and its unit stay on one line: a space that does not break. Read here as any other.
 function t:all()return (table.concat(self.texts,"\n"):gsub("\194\160"," ")) end
 return t
end
local create,old=CreateFrame,GameTooltip
GameTooltip=tip()
function CreateFrame(kind,name,...) if kind~="GameTooltip" then return create(kind,name,...) end local t=tip();_G[name]=t;return t end
function UIParent:GetEffectiveScale()return 1 end
local function button(test,what)
 for _,f in ipairs(mockFrames) do
  if f.shown and f.kind=="Button" and f.action and test(f) then
   f.GetLeft=function()return f.x end;f.GetRight=function()return f.x+f.w end;f.GetEffectiveScale=function()return 1 end;f.IsMouseOver=function()return true end
   return f
  end
 end
 error("no button "..what,2)
end
local textures={}
C_Spell={GetSpellTexture=function(id)textures[id]=true;return id end}
Auctionator={API={v1={GetAuctionPriceByItemID=function()return 10000 end}}}
C_TradeSkillUI={GetRecipeSchematic=function(id) return {reagentSlotSchematics={{required=true,quantityRequired=4,reagents={{itemID=14344}}}}} end}
S.essential.lab("pieces")
-- One enchant of a place. Its icon and its tooltip are those of the recipe, not of the buff it can trigger.
local function look(slot,id,query)
 R.pick(slot,"enchant");R.query=query or tostring(id);S.Draw();settle()
 local row;for _,q in ipairs(R.rows) do if q.enchant and q.enchant.id==id then row=q end end
 assert(row,"no enchant "..id)
 local f=button(function(f) return f.tip and f.tip:find(S.describe.enchant(row.enchant),1,true)==1 and f.x>650 end,"enchant "..id)
 f.scripts.OnEnter(f);return row,f
end
local e,f=look(16,1900,"crusader")
assert(f.spellID==20034 and textures[20034] and not textures[20007] and DeltaSimPreviewTooltip.spell==20034 and DeltaSimPreviewTooltip.shown)
local body=DeltaSimPreviewTooltip:all()
assert(body:find("^Native recipe") and body:find(string.format(T["slot.cost"],"%d"):sub(1,10),1,true) and select(2,body:gsub(S.describe.enchant(e.enchant),""))==0,body)
f.scripts.OnLeave(f);assert(not DeltaSimPreviewTooltip.shown)
-- The worn enchant is in place, the others are measured against it like a direct simulation.
assert(e.value.same)
e,f=look(15,849)
f.scripts.OnLeave(f)
assert(e.value and (e.value.same or e.value.n>=B.firm));R.query="";R.pick(15,"enchant");S.Draw();settle()
local checked=0
for _,q in ipairs(R.rows) do
 if q.value and not q.value.same and q.value.n>=B.firm and checked<3 then
  local z,n=M.copy(S.sheet),q.value.n;z.ench[15]=q.enchant and q.enchant.id
  local one,two=E.Run(M.build(S.sheet,DeltaSimDB),n,S.seed),E.Run(M.build(z,DeltaSimDB),n,S.seed)
  local delta,margin=S.pairedDiff(one.samples,two.samples)
  assert(math.abs(delta-q.value.delta)<1e-9 and math.abs(margin-q.value.margin)<1e-9);checked=checked+1
 end
end
assert(checked==3)
-- What a product gives shows the product. A piece that the client has not loaded shows its name and every statistic.
e,f=look(7,8491)
assert(f.itemID==252488 and not GameTooltip.shown and DeltaSimPreviewTooltip.item==252488 and DeltaSimPreviewTooltip.texts[1]=="Forceful Rugged Armor Kit")
f.scripts.OnLeave(f)
C_Item={IsItemDataCachedByID=function() return false end,RequestLoadItemDataByID=function() end}
f.scripts.OnEnter(f);assert(DeltaSimPreviewTooltip:all():find("Forceful Rugged Armor Kit",1,true) and DeltaSimPreviewTooltip:all():find("+10 PA",1,true),DeltaSimPreviewTooltip:all())
f.scripts.OnLeave(f);C_Item=nil
e,f=look(5,928)
assert(f.spellID==13941 and DeltaSimPreviewTooltip.spell==13941 and DeltaSimPreviewTooltip:all():find("+3 Intelligence",1,true));f.scripts.OnLeave(f)
-- A sword of the whole catalogue: its own tooltip beside the worn one, without the automatic comparison of the client.
R.pick(16,"item");R.query="278224";S.Draw();settle()
assert(#R.rows==1 and R.rows[1].id==278224)
f=button(function(f) return f.itemID==278224 and f.slot==16 end,"sword")
f.scripts.OnEnter(f)
assert(DeltaSimPreviewTooltip.item==278224 and DeltaSimWornTooltip.slot==16 and DeltaSimPreviewTooltip.supportsItemComparison==false and not GameTooltip.shown)
assert(DeltaSimPreviewTooltip:all():find(T["slot.try"],1,true))
f.scripts.OnLeave(f);assert(not DeltaSimPreviewTooltip.shown and not DeltaSimWornTooltip.shown)
C_Item={IsItemDataCachedByID=function() return false end,RequestLoadItemDataByID=function() end}
f.scripts.OnEnter(f);assert(DeltaSimPreviewTooltip:all():find(db.items[278224].name,1,true));f.scripts.OnLeave(f)
C_Item=nil;C_Spell=nil;Auctionator=nil;C_TradeSkillUI=nil;R.query=""
GameTooltip=old;CreateFrame=create;UIParent.GetEffectiveScale=nil

-- Every icon of the list of enchants, stones and oils comes from the client.
local items,spells={},{}
C_Item={GetItemIconByID=function(i)items[i]=true;return i end}
C_Spell={GetSpellTexture=function(i)spells[i]=true;return i end}
for _,aspect in ipairs({"enchant","stone","poison","pair"}) do
 -- The poisons of one hand, then both hands together: two smaller icons on each line.
 R.pick(16,aspect=="pair" and "poison" or aspect);R.alone=aspect=="poison" or nil;S.Draw()
 local n,size=0,aspect=="pair" and 25 or 31
 for _,v in ipairs(S.layout()) do
  if v.k=="icon" and math.abs(v.w-size)<1 and v.x>660 then
   n=n+1
   assert(aspect=="enchant" and v.spell and (v.product and items[v.product] or not v.product and spells[v.spell]) or aspect~="enchant" and v.item and items[v.item],aspect)
  end
 end
 assert(n>=7,aspect.." "..n)
end
C_Item=nil;C_Spell=nil
-- Words typed, the list scrolled, then a click on a line. The client takes the focus at the press of the button, before the
-- click (Blizzard_Game/Mainline/EventImplementation.lua): the line under the mouse stays the one that was read.
do
 S.essential.lab("pieces");R.pick(16,"item");R.query="";S.Draw();settle()
 local box;for _,f in ipairs(mockFrames) do if f.kind=="EditBox" and f.shown and f.field=="pieces" then box=f end end
 box.focus=true;box:SetText("a");box.scripts.OnTextChanged(box,true)
 assert(R.query=="a" and #R.shown>20);R.first=6;S.Draw()
 local target=R.shown[7]
 local f=button(function(f) return f.itemID==target.id and f.slot==16 and f.x>650 end,"row "..target.id)
 box.focus=false;box.scripts.OnEditFocusLost(box)
 assert(R.first==6 and f.itemID==target.id and R.query=="a","the click would choose another piece")
 -- Escape leaves the words that were already applied. What waits for a confirmation is still taken at the end.
 box.focus=true;box.scripts.OnEscapePressed(box);assert(R.query=="a" and box:GetText()=="a")
 -- A list sorted again between the press and the release: the piece that was pressed is the one that is tried.
 local worn,other=S.sheet.gear[16],R.shown[8]
 f=button(function(f) return f.itemID==target.id and f.slot==16 and f.x>650 end,"row "..target.id)
 f.scripts.OnMouseDown(f,"LeftButton");R.first=5;S.Draw();assert(f.itemID~=target.id)
 f.scripts.OnClick(f,"LeftButton");assert(S.sheet.gear[16]==target.id and target.id~=worn);W.undo();S.stop()
 R.query="";S.Draw();settle()
end

-- The known builds on this very equipment: from the best to the worst, each one like a direct simulation.
W.enter("talents")
local K=W.rooms.talents
K.models=true;S.Draw();settle()
local before,last,n=M.copy(S.sheet),math.huge,0
for _,q in ipairs(K.shown) do
 if q.value and not q.value.same then
  assert(q.value.delta<=last and q.value.margin>=0);last=q.value.delta;n=n+1
 end
end
assert(n>=3 and #K.shown<#K.rows or n==#K.shown-1,n)
-- A build that asks for two daggers is not offered to a swordsman.
local refused=0;for _,q in ipairs(K.rows) do if q.error then refused=refused+1 end end
assert(refused>0)
local best=K.shown[1].value.same and K.shown[2] or K.shown[1]
local own=S.results and S.results.dps
W.change(best.apply);settle()
assert(S.same(before.gear,S.sheet.gear) and S.same(before.poisons,S.sheet.poisons) and S.same(before.buffs,S.sheet.buffs) and S.same(S.sheet.talents,best.talents))
assert(math.abs(E.Run(S.profile(),60,S.seed).dps-S.results.dps)<1e-8)
W.undo();settle();assert(S.same(S.sheet.talents,before.talents) and S.same(S.sheet.options,before.options))
echo("Rooms: recipes, products, unloaded pieces, native tooltips, icons, enchants and builds like the engine OK")
