-- Game FileDataIDs only. The client owns the paintings and supplies the textures.
local S,M,D=DeltaSim,DeltaSimProfiles,DeltaSimSources
local P,I=S.planner,S.insights
local release=D.release
local J={}
S.journal=J
local ink,muted,teal,violet,slate,bg="F0F7FF","A5BCD2","54F2DC","C7B5FF","182941","0A1426"
local fmt=string.format
local maps={
 [719]=608195,[1584]=608196,[1581]=522352,[2557]=608200,[721]=608202,[1583]=608197,[2100]=608209,
 [2159]=1396589,[2437]=608211,[722]=608212,[491]=608213,[796]=608214,[2057]=608215,[209]=522358,
 [717]=608223,[2017]=608216,[1477]=608217,[1337]=608225,[718]=608229,[1176]=608230,
 [16620]=7963734,[16554]=7963784,[16544]=7963775,[16550]=7963741,[16732]=7963777,
 [16919]=7963781,[16842]=7963780,[16611]=7963782,[16667]=7963783,
}
local styles={[3428]=0,[2677]=1,[16597]=4,[3456]=3,[2159]=5,[3429]=2,[16871]=2,[1584]=1,[1583]=1,[2017]=3,[2057]=2}
local slotIcons={"INV_Helmet_03","INV_Jewelry_Necklace_01","INV_Shoulder_02","","INV_Chest_Leather_06","INV_Belt_03","INV_Pants_Leather_01","INV_Boots_05","INV_Bracer_07","INV_Gauntlets_05","INV_Jewelry_Ring_04","INV_Jewelry_Ring_05","INV_Jewelry_Talisman_01","INV_Jewelry_Talisman_02","INV_Misc_Cape_11","INV_Sword_04","INV_Weapon_ShortBlade_15","INV_Weapon_Bow_07"}
local sourceIcons={"INV_Misc_Key_03","INV_Misc_Head_Dragon_01","INV_Misc_Map_01","Trade_BlackSmithing","INV_Scroll_03","INV_Misc_Coin_01","INV_BannerPVP_01","INV_Misc_Book_11","INV_Misc_QuestionMark"}
local collection={"Possédés ou non","À obtenir","En ma possession","Sources connues"}
local categories={slot="Emplacement",zone="Instance",source="Source",phase="Disponibilité du contenu",availability="Possession et sources"}
local all={slot="Tous les emplacements",zone="Toutes les instances",source="Toutes les sources",phase="Tout le contenu",availability=collection[1]}
local function label(k,v)
 if v==0 then return all[k] end
 if k=="zone" then return I.zone(v) or D.zones[v]
 elseif k=="phase" then return v==release.current and "Contenu sorti" or "Jusqu’à la phase "..v
 elseif k=="source" then return I.sources[v]
 elseif k=="slot" then return M.slotNames[v]
 else return collection[v+1] end
end
local function scene(ui,id,x,y,n)
 local pic=ui.art("vista"..(styles[id] or (id%6)),x,y,n,n)
 pic.file=maps[id]
 if pic.file then pic.crop=pic.file>7000000 and {.25,.75,.07,.93} or {.19,.81,.05,.95} end
end
J.scene=scene
local function emblem(ui,k,v,x,y,n)
 if v==0 then return ui.art(({slot="tab1",source="tab7",zone="tab6",phase="tab5",availability="tab3"})[k],x,y,n,n,"8EBBCF") end
 if k=="zone" then return scene(ui,v,x,y,n) end
 if k=="slot" and S.live.gear[v] then return ui.icon(x,y,n,{id=S.live.gear[v],icon=slotIcons[v]}) end
 local name=k=="slot" and slotIcons[v] or k=="source" and sourceIcons[v] or k=="phase" and (v==1 and "INV_Misc_Gem_Sapphire_02" or v==2 and "INV_Misc_Gem_Amethyst_02" or "INV_Misc_Gem_Ruby_02") or ({"INV_Misc_QuestionMark","INV_Misc_Bag_10_Blue","INV_Misc_Spyglass_03"})[v]
 return ui.icon(x,y,n,{icon=name})
end
function J.filter(ui,y,k)
 local v=P[k];local text=label(k,v);local on=P.picker==k
 ui.box(34,y,198,33,on and "145059" or v~=0 and "1A3448" or slate)
 emblem(ui,k,v,40,y+6,21)
 ui.txt(68,y,144,33,text,on and teal or ink,12)
 ui.art(on and "back" or "down",212,y+9,14,14,teal)
 local tip=k=="phase" and "Phase "..release.current.." selon WoWSims Forever.\nClic droit pour revenir au contenu sorti." or "Choisir dans la liste\nClic droit pour effacer ce filtre."
 ui.hit(34,y,198,33,function(button)
  if button=="RightButton" then J.select(k,k=="phase" and release.current or 0);return end
  P.picker=not on and k or nil;S.pickerPage=1;P.zoneType=0;P.zoneText=""
  if k=="zone" and (P.source==1 or P.source==2) then P.zoneType=P.source end
 end,categories[k].."   ·   "..text.."\n"..tip)
end
function J.select(k,v)
 P.picker=nil;P.previousZone=nil
 if k=="source" and v~=0 and D.kind[P.zone]~=v then P.zone=0 end
 if k=="source" and v==9 and P.availability==3 then P.availability=0 end
 if k=="availability" and v==3 and P.source==9 then P.source=0 end
 if k=="zone" and v~=0 and P.source~=0 and P.source~=D.kind[v] then P.source=0 end
 if P[k]==v then return end
 P[k]=v
 if k=="phase" then
  if S.state then S.state.showUnreleased=v==0 or nil end
  if not P.zoneAllowed(P.zone) then P.zone=0 end
 end
 P.run()
end
local function choices(k)
 local rows={0}
 if k=="zone" then
  for _,z in ipairs(P.zoneList) do
   local text=(P.zoneText or ""):lower()
   if z~=0 and P.zoneAllowed(z) and (P.zoneType==0 or P.zoneType==D.kind[z]) and
     (label(k,z):lower():find(text,1,true) or (D.zones[z] or ""):lower():find(text,1,true)) then rows[#rows+1]=z end
  end
 elseif k=="phase" then
  rows={release.current,0}
  for n=release.current-1,1,-1 do if release.phases[n] then rows[#rows+1]=n end end
 elseif k=="slot" then
  for _,v in ipairs(M.slots) do rows[#rows+1]=v end
 else
  for j=1,(k=="source" and (P.mode==5 and 2 or #I.sources) or #collection-1) do rows[#rows+1]=j end
 end
 return rows
end
local totals={}
local function counts(cap)
 cap=cap or P.phase
 if totals[cap] then return totals[cap] end
 local t={items=0,enchants=0,source={}}
 for id,item in pairs(DeltaSimCatalog.items) do
  if P.fitsPhase(item,cap) then
   t.items=t.items+1
   local seen={}
   for _,where in ipairs(I.where(id)) do
    local src=where[1]
    if not seen[src] then t.source[src]=(t.source[src] or 0)+1;seen[src]=true end
   end
  end
 end
 for _,e in ipairs(DeltaSimCatalog.enchants) do
  if P.fitsPhase(e,cap) then t.enchants=t.enchants+1 end
 end
 t.source[0]=t.items;totals[cap]=t
 return t
end
local function phases(ui,list)
 local first=#list>3 and ui.pages("pickerPage",#list,3,272,583,719) or 0
 local w=#list==2 and 354 or 232
 for j=1,3 do
  local v=list[first+j]
  if v then
   local x=271+(j-1)*(w+12)
   local on=P.phase==v
   local c=on and teal or v==0 and violet or "8FC6FF"
   ui.box(x,221,w,351,on and "133B4D" or slate)
   ui.box(x,221,w,3,c)
   ui.art("vista"..(v==0 and 4 or v==release.current and 1 or 3),x+math.floor(w/2)-75,238,150,150)
   ui.txt(x+5,400,w-10,32,label("phase",v),ink,18,"CENTER")
   local hint=v==0 and "Phases inconnues incluses" or v==release.current and "Phase "..v.."   ·   par défaut" or "Phases 1 à "..v
   ui.txt(x+5,435,w-10,24,hint,muted,13,"CENTER")
   local t=counts(v)
   local amount=P.mode==3 and t.enchants.." enchantements" or t.items.." objets"
   ui.txt(x+5,467,w-10,26,amount,c,15,"CENTER")
   ui.box(x+15,517,w-30,37,on and "125964" or "233D5B")
   ui.txt(x+16,517,w-32,37,on and "Sélection active" or "Choisir",on and teal or ink,14,"CENTER")
   ui.hit(x,221,w,351,function() J.select("phase",v) end,hint.."\nTotal du catalogue avant les autres filtres.")
  end
 end
 if #list<=3 then
  ui.txt(269,582,724,28,"Phase définie par WoWSims Forever   ·   Choix mémorisé par personnage",muted,12,"CENTER")
 end
end
function J.picker(ui)
 local k=P.picker
 local zone=k=="zone"
 ui.art("meter",255,157,755,54)
 ui.txt(273,163,511,36,"Choisir   /   "..categories[k],ink,18)
 ui.btn(872,168,120,28,"Retour",function() P.picker=nil end,true)
 if zone then
  for j,name in ipairs({"Tout","Donjons","Raids"}) do
   ui.btn(271+(j-1)*108,215,102,30,name,function() P.zoneType=j-1;S.pickerPage=1 end,P.zoneType==j-1)
  end
  ui.txt(606,215,117,30,"Rechercher",muted,13,"RIGHT")
  local function search(v) P.zoneText=v;S.pickerPage=1 end
  ui.input(734,215,258,"journalZone",P.zoneText,search,search)
 end
 local list=choices(k)
 if k=="phase" then phases(ui,list);return end
 local n=zone and 10 or 12
 local first=ui.pages("pickerPage",#list,n,272,583,719)
 for j=1,n do
  local id=list[first+j]
  if id then
   local x=271+(j-1)%2*365
   local y=(zone and 254 or 218)+math.floor((j-1)/2)*(zone and 65 or 60)
   local selected=id==P[k]
   local h=zone and 59 or 53
   local text=label(k,id)
   local hint
   if zone then hint=id==0 and "Supprimer le filtre d’instance" or D.kind[id]==2 and "Raid" or "Donjon"
   elseif k=="source" then hint=(counts().source[id] or 0).." objets dans le catalogue"
   elseif k=="slot" and id~=0 then
    local item=DeltaSimCatalog.items[S.live.gear[id]]
    hint=item and item.name or "Emplacement vide"
   elseif k=="availability" then hint=({"Avec ou sans source","Hors équipement, sacs et banque ouverte","Équipement, sacs et banque ouverte","Provenance renseignée"})[id+1] end
   ui.box(x,y,356,h,selected and "164052" or slate)
   ui.box(x,y,3,h,selected and teal or zone and D.kind[id]==2 and violet or "34536C")
   local size=h-10
   emblem(ui,k,id,x+8,y+5,size)
   local x1=x+size+20
   ui.txt(x1,y+(hint and 4 or 0),x+321-x1,hint and 26 or h,text,selected and teal or ink,14)
   if hint then ui.txt(x1,y+27,x+332-x1,23,hint,zone and D.kind[id]==2 and violet or muted,12) end
   ui.art(selected and "tick" or "forward",x+326,y+math.floor((h-17)/2),17,17,selected and teal or muted)
   ui.hit(x,y,356,h,function() J.select(k,id) end,text..(hint and "\n"..hint or ""))
  end
 end
 if zone and #list==1 then ui.txt(274,348,712,45,"Aucune instance trouvée. Essaie un autre nom.",muted,15,"CENTER") end
end
function J.drill(z)
 P.previousZone=P.zone;P.mode=1;P.zone=z;P.picker=nil;P.run()
end
function J.back()
 P.mode=5;P.zone=P.previousZone or 0;P.previousZone=nil;P.picker=nil;P.run()
end
-- Measure with the client's actual font. A single hidden FontString serves all rows.
-- The offline harness without font metrics uses a conservative UTF-8 width.
local ruler
local function width(text,size)
 if not ruler and UIParent.CreateFontString then
  ruler=UIParent:CreateFontString(nil,"ARTWORK")
  ruler:Hide()
 end
 if ruler and ruler.GetStringWidth then
  ruler:SetFont(STANDARD_TEXT_FONT,size,"")
  ruler:SetText(text)
  return ruler:GetStringWidth()
 end
 local _,chars=text:gsub("[^\128-\191]","")
 return chars*size*.53
end
-- Keep a bonus and its value together. Only split at word or stat boundaries.
function J.label(ui,x,y,w,h,text,color,size,wrap)
 if width(text,size)<=w-2 then
  ui.txt(x,y,w,h,text,color,size)
  return false
 end
 local smaller=math.max(11,size-1)
 if wrap then
  local sep=text:find("   ",1,true) and "   " or " "
  local at,best,left,right=1,math.huge
  while true do
   local a,b=text:find(sep,at,true)
   if not a then break end
   local first,second=text:sub(1,a-1),text:sub(b+1)
   local span=math.max(width(first,smaller),width(second,smaller))
   if span<best then best,left,right=span,first,second end
   at=b+1
  end
  if left then
   local half=math.floor(h/2)
   ui.txt(x,y,w,half,left,color,smaller)
   ui.txt(x,y+half,w,half,right,color,smaller)
   return true
  end
 end
 ui.txt(x,y,w,h,text,color,smaller)
 return true
end
function J.area(ui,q,j,tip)
 local x=268+((j-1)%2)*367
 local y=217+math.floor((j-1)/2)*120
 local z=q.area;local raid=D.kind[z]==2;local name=I.zone(z) or D.zones[z]
 local val=q.value;local amount,col=S.deltaDisplay(val.delta)
 local src
 for _,s in ipairs(q.v.sources) do if s[2]==z then src=s[3];break end end
 local link=function() J.drill(z) end
 ui.box(x,y,359,113,slate)
 ui.box(x,y,359,2,raid and "9972CF" or "2B9EAC")
 scene(ui,z,x+10,y+6,82)
 ui.box(x+7,y+91,88,16,bg)
 ui.txt(x+7,y+91,88,16,raid and "RAID" or "DONJON",raid and violet or teal,11,"CENTER")
 ui.txt(x+106,y+4,218,25,name,ink,15)
 ui.txt(x+106,y+27,238,18,src or "Butin de zone",muted,12)
 ui.art("forward",x+333,y+8,15,15,teal)
 ui.hit(x,y,99,113,link,name.."\nAfficher le butin de l’instance")
 ui.hit(x+99,y,260,46,link,name.."\nAfficher le butin de l’instance")
 ui.icon(x+106,y+48,25,q.v)
 J.label(ui,x+138,y+46,184,30,q.v.name,ui.qcolor[q.v.info.q] or ink,13,true)
 local item=ui.hit(x+99,y+46,222,31,link,q.v.name.."\n"..tip,q.v.id,q.slot)
 item.nativeTip="Meilleur écart simulé dans cette instance.";item.link=q.v.link
 local fav=I.has(q.v.id)
 ui.art(fav and "pinned" or "star",x+329,y+52,18,18,fav and "FFD47C" or muted)
 ui.hit(x+321,y+46,38,31,function() I.toggle(q.v.id) end,(fav and "Retirer des favoris" or "Suivre cet objet").."\n"..q.v.name)
 local note,kind,uncertain=I.planVerdict(val)
 if kind=="gain" or kind=="loss" or S.ep and not val.note then
  note=q.count.." gain"..(q.count>1 and "s" or "")
 elseif uncertain and kind=="preview" then note="Écart incertain" end
 ui.txt(x+106,y+79,123,26,amount.." "..S.unit,col,16)
 ui.txt(x+229,y+80,117,24,note,note:match("^%d") and muted or "F5CD80",12,"RIGHT")
 if S.ep then ui.hit(x+99,y+77,134,36,link,tip) else
 ui.hit(x+99,y+77,134,36,function() P.run(q.best) end,"Vérifier sur 1 000 combats\n"..tip)
 end
 ui.hit(x+233,y+77,126,36,link,"Voir le butin\n"..q.count.." améliorations possibles")
end
local function value(n) return (fmt("%.2f",n):gsub("0+$",""):gsub("%.$",""):gsub("%.",",")) end
function J.enchantName(e)
 if not e then return "Aucun" end
 local name=e.name:gsub("^Enchant .- %- ","")
 if name:find("Amalgamation") then return "Amalgame arcanique" end
 return name
end
local special={[1900]="+100 Force pendant 15 s",[803]="Dégâts de feu",[7940]="+120 Force · 20 s · taux inconnu",[7942]="Bonus temporaire aux sorts",[7210]="Contre les mécaniques"}
function J.bonus(e)
 if not e then return "Sans enchantement" end
 local s=e.stats or {}
 local l={}
 if e.flat then l[#l+1]="+"..e.flat.." dégâts de l’arme" end
 for _,pair in ipairs({{"agi","Agi"},{"rap","PA à distance"},{"holy","Sacré"},{"str","Force"},{"ap","PA"},{"hit","% toucher"},{"crit","% critique"},{"hr","score de toucher"},{"cr","score de critique"},{"haste","hâte"},{"er","expertise"},{"sp","sorts"},{"sta","Endurance"},{"int","Intelligence"},{"hp","PV"}}) do
  local n=s[pair[1]]
  if n and n~=0 then l[#l+1]=(n>0 and "+" or "")..value(n).." "..pair[2] end
 end
 if #l>0 then return table.concat(l,"   ") end
 return special[e.id] or DeltaSimEffectInfo.enchTips[e.id] or (e.proc and "Effet au déclenchement" or "Voir l’enchantement")
end
function J.picture(ui,e,x,y,n)
 local pic=ui.icon(x,y,n,{icon=e.icon},e.apply)
 pic.product=e.product
end
function J.enchant(ui,q,j,tip)
 local y=219+(j-1)*72
 local e,v=q.ench,q.value
 local amount,col=S.deltaDisplay(v.delta)
 ui.box(266,y,733,67,j%2==1 and slate or "152439")
 ui.box(266,y,3,67,col)
 ui.icon(278,y+14,38,q.v)
 ui.txt(326,y+7,128,26,M.slotNames[q.slot],ink,14)
 J.label(ui,326,y+32,127,30,q.prior and J.enchantName(q.prior) or "Manquant",q.prior and muted or "F6C276",12,true)
 local old=ui.hit(270,y,188,67,nil,q.v.name.."\n"..J.enchantName(q.prior).."\n"..J.bonus(q.prior),q.v.id)
 old.inventory=q.slot;old.nativeTip="Actuel   ·   "..J.enchantName(q.prior).."\n"..J.bonus(q.prior)
 ui.art("forward",455,y+26,15,15,teal)
 J.picture(ui,e,479,y+14,38)
 local main,bonus=J.enchantName(e),J.bonus(e)
 local longName=J.label(ui,526,y+3,157,32,main,violet,14,true)
 local longBonus=J.label(ui,526,y+34,158,30,bonus,muted,12,true)
 local proposed=ui.hit(462,y,224,67,nil,e.name.."\n"..bonus,e.product,nil,e.apply)
 -- The recipe or kit owns the title. Keep short native tooltips untouched.
 proposed.nativeTip=(longName or longBonus) and bonus or ""
 local price=q.cost and value(q.cost).." po" or "Non coté"
 local ratio=q.cost and q.cost>0 and v.delta>0 and value(v.delta/q.cost).." "..S.unit.."/po" or nil
 ui.txt(686,y+(ratio and 8 or 20),91,26,price,q.cost and "F9CF80" or muted,13,"CENTER")
 if ratio then ui.txt(682,y+33,99,22,ratio,muted,11,"CENTER") end
 ui.hit(686,y,92,67,nil,"Composants   ·   "..price.."\n"..(q.mats or "Coût indisponible").."\nHors main-d’œuvre")
 ui.txt(780,y+6,119,28,amount.." "..S.unit,col,16,"RIGHT")
 local state,kind,uncertain=I.planVerdict(v)
 if kind=="gain" or kind=="loss" then state="± "..value(v.margin)
 elseif uncertain and kind=="preview" then state="Écart incertain" end
 ui.txt(780,y+33,119,22,state,(v.note or uncertain) and "F6C276" or muted,12,"RIGHT")
 if S.ep then ui.hit(778,y,126,67,nil,tip) else
 ui.hit(778,y,126,67,function() P.run(q) end,"Vérifier sur 1 000 combats\n"..tip)
 end
 ui.btn(913,y+17,76,33,"Essayer",function() P.try(q) end,nil,"Tester sur la fiche du simulateur")
end
