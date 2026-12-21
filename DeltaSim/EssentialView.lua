-- Presentation only. Navigation, equipment and comparisons belong to the controller.
local S,db,M=DeltaSim,DeltaSimCatalog,DeltaSimProfiles
local fmt=string.format
local night,panel,inset,line,fg,dim,aqua="081120","0E1B2E","162941","283D56","F0F6FF","A4BCD3","61EFDC"
local mint,rose,amber,violet="69ECA6","FF8689","FFD183","BFB0FF"
-- Rows compared without a fight carry their own words and tone (Essential.lua).
local tones={gain=mint,loss=rose,equal=dim,neutral=dim,mixed=amber,later=violet,closed=dim}
local words={
 pages={"Personnage","Équipement","Progression"},sources={"Sacs","Butin","Banque"},
 statuses={gain="Gain probable",loss="Perte probable",equal="Identique",uncertain="Écart incertain",
  partial="Calcul partiel",stopped="Calcul arrêté",preview="Estimation",pending="Calcul en cours",
  unavailable="Indisponible",unusable="Incompatible",missing="Données manquantes"},
 expert="Mode expert",reset="Réinitialiser la fiche",close="Fermer",
 resetTip="Revenir à mon personnage",expertTip="Afficher tous les réglages",
 empty="Emplacement vide",
 context="Conditions de combat",last="Dernière comparaison",sim="DÉGÂTS PAR SECONDE",ep="SCORE D’ÉQUIPEMENT",
 margin="± %s à 95 %%",samples="%d combats",level="Niv. %d",noResult="Aucun résultat",
 hint="Survole une pièce pour afficher son infobulle.",noItem="Aucune comparaison",
 source="Où trouver cet objet",options="Emplacements possibles",
 progress="Pistes d’amélioration",same="À enchantement égal",none="Aucun objet à afficher",
 try="Comparer",old="Remplace",compare="Comparaison avec les pièces portées",uncertain="La marge inclut zéro. Le gain reste incertain.",
 more="+ %d autres",
 score="Score indicatif",scoreGain="Gain en EP",scoreLoss="Perte en EP",
}
local pageArt={"tab2","tab7","tab9"}
local function number(n,sign)
 if n==0 then return "0" end
 if math.abs(n)<.05 then return n<0 and "> −0,1" or "< 0,1" end
 return (fmt(sign and "%+.1f" or "%.1f",n):gsub("%.",","))
end
-- Names can be localized, including accented characters. Keep the full label on hover.
local function shorten(text,n)
 local i=0
 for pos in text:gmatch("()[%z\1-\127\194-\244]") do
  i=i+1
  if i>n then return text:sub(1,pos-1).."…" end
 end
 return text
end
-- The client knows the localized name once the item is cached. The catalog is in English.
local function clientName(id)
 if not id or not C_Item or not C_Item.GetItemNameByID then return end
 local ok,text=pcall(C_Item.GetItemNameByID,id)
 if ok and type(text)=="string" and not (issecretvalue and issecretvalue(text)) and text~="" then return text end
end
local function name(v)
 return v.name or clientName(v.id) or (db.items[v.id] or {}).name or words.empty
end
local function quality(ui,v)
 return ui.qcolor[v.quality or (db.items[v.id] or {}).q] or dim
end
local function edge(ui,x,y,w,h,c)
 return ui.add("edge",x,y,w,h,{color=c})
end
local function frame(ui,x,y,w,h,c,fill)
 ui.box(x,y,w,h,c)
 ui.box(x+1,y+1,w-2,h-2,fill)
end
local function item(ui,v,x,y,n)
 local c=v.changed and aqua or quality(ui,v)
 edge(ui,x-2,y-2,n+4,n+4,c)
 edge(ui,x-1,y-1,n+2,n+2,night)
 if v.id then ui.icon(x+1,y+1,n-2,v)
 else ui.txt(x,y,n,n,"+",dim,21,"CENTER") end
 local e=v.enchantInfo
 if e then
  ui.add("badge",x+n-15,y+n-15,18,18,{color=aqua})
  local badge=ui.icon(x+n-14,y+n-14,16,{icon=e.icon},e.apply)
  badge.product=e.product;badge.k="mini"
 end
 if v.changed then ui.art("changed",x-5,y-5,16,16) end
end
local function hover(ui,v,x,y,w,h,fn,tip)
 local extra=tip or v.tip or ""
 local area=ui.hit(x,y,w,h,fn,name(v)..(extra~="" and "\n"..extra or ""),v.id,v.slot)
 area.link=v.link;area.inventory=v.inventory;area.previewLink=v.previewLink;area.nativeTip=extra
 return area
end
local function verdict(r)
 if r.view then return r.view.label,tones[r.view.tone] or dim,"—","" end
 local delta=r.delta
 local score=r.unit=="EP"
 local sampled=r.unit=="DPS" and r.samples and r.samples>1 and r.margin and r.margin>=0
 local status=r.status or "unavailable"
 if status=="unavailable" or status=="pending" or status=="unusable" or status=="missing" then
  return words.statuses[status],dim,"—",""
 end
 if r.partial then status="partial"
 elseif status=="gain" or status=="loss" or status=="equal" then
  if not delta or not (score or sampled) then status="missing"
  elseif sampled and math.abs(delta)<=r.margin and (delta~=0 or r.margin~=0) then status="uncertain"
  elseif delta==0 then status="equal"
  else status=delta>0 and "gain" or "loss" end
 end
 local text=words.statuses[status] or words.statuses.unavailable
 if score and status=="gain" then text=words.scoreGain end
 if score and status=="loss" then text=words.scoreLoss end
 local tint=status=="gain" and mint or status=="loss" and rose or status=="equal" and dim or amber
 local amount=delta and r.unit and (score or sampled) and (number(delta,true).." "..r.unit) or "—"
 local detail=score and words.score or sampled and fmt(words.margin,number(r.margin)) or ""
 return text,tint,amount,detail
end
local function note(r)
 if r.warnings and r.warnings[1] then return r.warnings[1] end
 if r.status=="uncertain" then return words.uncertain end
 if r.old and r.old.id then return words.old.." "..name(r.old) end
 return words.compare
end
local function rowTip(r)
 if r.view then
  local lines={M.slotNames[r.slot] or "",r.view.label}
  if r.view.reading and r.view.reading~=r.view.label then lines[#lines+1]=r.view.reading end
  for _,cell in ipairs(r.view.cells) do lines[#lines+1]=cell.tip end
  if r.enchant then lines[#lines+1]=r.enchant end
  for _,v in ipairs(r.sets or {}) do lines[#lines+1]=v end
  if #r.view.cells==0 then for _,v in ipairs(r.reasons or {}) do lines[#lines+1]=v end end
  for _,v in ipairs(r.warnings or {}) do lines[#lines+1]=v end
  return table.concat(lines,"\n")
 end
 local label,_,amount,detail=verdict(r)
 local lines={M.slotNames[r.slot] or "",label.."    "..amount}
 if detail~="" then lines[#lines+1]=detail end
 if r.enchant then lines[#lines+1]=r.enchant end
 for _,key in ipairs({"reasons","warnings"}) do
  for _,v in ipairs(r[key] or {}) do lines[#lines+1]=v end
 end
 return table.concat(lines,"\n")
end
local function header(ui,v)
 ui.box(0,0,1032,694,line);ui.box(1,1,1030,692,night)
 ui.art("strip",1,1,1030,72)
 ui.art("cool",1,1,1030,2)
 ui.art("mark",22,17,42,38,aqua)
 ui.txt(74,5,138,39,"DeltaSim",fg,24)
 ui.txt(75,41,134,17,"E S S E N T I E L",aqua,11)
 for i,label in ipairs(words.pages) do
  local x=230+(i-1)*181
  local active=v.page==i
  local color=active and aqua or dim
  if active then edge(ui,x,70,168,3,aqua) end
  ui.art(pageArt[i],x+16,25,22,22,color)
  ui.txt(x+47,12,120,47,label,color,16)
  ui.hit(x,4,168,68,function() v.navigate(i) end,label)
 end
 edge(ui,820,18,139,36,"334D67");edge(ui,821,19,137,34,panel)
 ui.txt(824,18,131,36,words.expert,fg,14,"CENTER")
 ui.hit(820,18,139,36,v.expert,words.expertTip)
 ui.txt(971,15,40,41,"×",dim,24,"CENTER")
 ui.hit(971,15,40,41,function() S.frame:Hide() end,words.close)
end
S.tones=tones
-- Differences of one comparison in columns. The last cell counts what does not fit.
local function cells(ui,r,x,y,w,columns,rows,size,step)
 local list=r.view.cells
 local room=columns*rows
 local width=math.floor(w/columns)
 for j=1,math.min(#list,room) do
  local text,color=list[j].text,tones[list[j].tone] or dim
  if j==room and #list>room then text,color=fmt(words.more,#list-room+1),dim end
  ui.txt(x+(j-1)%columns*width,y+math.floor((j-1)/columns)*step,width-8,step-2,shorten(text,math.floor(width/7.2)),color,size)
 end
end
local slots={1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}
local function character(ui,v)
 ui.art("horizon",22,93,460,516)
 ui.txt(81,103,342,36,shorten(v.name,18),fg,25,"CENTER")
 ui.txt(82,138,340,23,v.class.."    ·    "..fmt(words.level,v.level),aqua,15,"CENTER")
 ui.add("model",112,169,280,333,{gear=v.gear})
 for i,s in ipairs(slots) do
  local x=i>14 and 166+(i-15)*67 or i<8 and 39 or 423
  local y=i>14 and 542 or 166+(i-1)%7*57
  local id=v.gear[s]
  local data=v.slots and v.slots[s]
  if not data then
   local worn=id and S.live and id==S.live.gear[s]
   data={id=id,inventory=worn and s or nil,changed=not worn and id~=nil,slot=not worn and id and s or nil}
  end
  item(ui,data,x,y,42)
  local tip=data.tip or M.slotNames[s]
  if data.enchantInfo then tip=tip.."\n"..data.enchantInfo.name end
  hover(ui,data,x-4,y-4,50,50,data.open,tip)
 end
end
local function home(ui,v)
 character(ui,v)
 local x=502
 ui.art("current",x,93,508,157)
 ui.txt(525,109,400,24,v.title or v.unit=="EP" and words.ep or words.sim,aqua,13)
 ui.txt(525,135,463,67,v.headline or v.value and number(v.value) or "—",fg,v.headline and 29 or 49)
 local hint=v.subtitle or words.noResult
 ui.txt(526,204,456,26,shorten(hint,51),dim,14)
 ui.hit(502,93,508,157,nil,v.summaryTip or hint)
 ui.art("tab5",504,271,21,21,aqua)
 ui.txt(537,257,411,48,shorten(v.context or words.context,45),fg,15)
 if v.setContext then ui.art("forward",981,272,18,18,dim) end
 ui.hit(502,258,508,46,v.setContext,v.contextTip or v.context)
 ui.box(502,312,508,1,line)
 ui.txt(503,326,460,39,v.heading or words.last,fg,21)
 local pick=v.selected
 local r=pick and pick.focus
 if not r then
  ui.txt(503,384,491,42,shorten(v.empty or words.noItem,48),dim,16)
  return
 end
 local label,tint,amount,detail=verdict(r)
 ui.box(502,379,508,230,panel)
 item(ui,pick,523,399,54)
 ui.txt(595,395,389,33,shorten(name(pick),31),quality(ui,pick),19)
 ui.txt(595,429,389,24,shorten(pick.origin or words.try,24).."    ·    "..M.slotNames[r.slot],dim,14)
 ui.box(522,474,468,1,line)
 if r.view then
  ui.txt(523,482,466,30,label,tint,17)
  if #r.view.cells>0 then cells(ui,r,523,516,468,3,3,14,28)
  else ui.txt(523,516,466,28,shorten(r.view.note or "",58),dim,14) end
  hover(ui,pick,502,379,508,230,pick.open,rowTip(r)).slot=r.slot
  return
 end
 ui.txt(523,487,226,43,amount,tint,27)
 ui.txt(750,487,239,43,label,tint,17,"RIGHT")
 ui.txt(524,532,220,22,detail,dim,13)
 ui.txt(746,532,243,22,r.samples and r.samples>0 and r.unit=="DPS" and fmt(words.samples,r.samples) or "",dim,13,"RIGHT")
 local why=note(r)
 ui.txt(524,567,463,25,shorten(why,50),fg,14)
 hover(ui,pick,502,379,508,230,pick.open,rowTip(r)).slot=r.slot
end
local function list(ui,v)
 if v.page==2 then
  for i,s in ipairs(words.sources) do
   local x=22+(i-1)*153
   local on=v.source==i
   ui.box(x,94,149,43,on and "133948" or panel)
   if on then ui.box(x,135,149,2,aqua) end
   ui.txt(x,94,149,43,s,on and aqua or dim,15,"CENTER")
   ui.hit(x,94,149,43,function() v.setSource(i) end,s)
  end
 else
  ui.txt(22,92,450,44,words.progress,fg,22)
 end
 local entries=v.items or {}
 local start=math.max(1,math.min(v.first or 1,#entries-5))
 if #entries==0 then
  local empty=v.empty or words.none
  ui.txt(23,176,443,41,shorten(empty,45),dim,15)
  ui.hit(23,176,443,41,nil,empty)
 end
 for j=0,5 do
  local obj=entries[start+j]
  if not obj then break end
  local y=153+j*77
  local chosen=v.selected==obj
  ui.box(22,y,446,71,chosen and "133344" or panel)
  if chosen then ui.box(22,y,3,71,aqua) end
  item(ui,obj,39,y+14,43)
  ui.txt(98,y+7,347,29,shorten(name(obj),35),quality(ui,obj),16)
  local r=obj.focus
  local caption=r and obj.rows and #obj.rows>1 and M.slotNames[r.slot] or obj.caption
  ui.txt(98,y+36,170,25,shorten(caption or "",21),dim,13)
  if r then
   local label,color,delta=verdict(r)
   local limited=r.partial or r.status=="partial" or r.status=="stopped"
   ui.txt(270,y+36,180,25,(limited or delta=="—") and label or delta,color,14,"RIGHT")
  end
  hover(ui,obj,22,y,446,71,obj.open,r and rowTip(r) or obj.tip).slot=r and r.slot or obj.slot
 end
 if #entries>6 and v.scroll then
  S.wheel=function(step) v.scroll(-step) end
  ui.box(475,153,4,456,line)
  ui.box(475,153+math.floor((start-1)*456/#entries),4,math.max(2,math.floor(2736/#entries)),aqua)
 end
end
-- A comparison without a fight: the reading, then every difference that fits.
local function factCard(ui,r,y,tall)
 local old=r.old or {}
 local view=r.view
 local lines=tall and math.min(6,math.ceil(#view.cells/2)) or 2
 local h=tall and math.max(150,104+lines*32+(view.note and 36 or 0)) or 150
 frame(ui,502,y,508,h,r.selected and aqua or line,panel)
 item(ui,old,524,y+21,41)
 ui.txt(582,y+12,150,26,M.slotNames[r.slot],fg,16)
 ui.txt(582,y+40,225,24,shorten(name(old),25),quality(ui,old),14)
 ui.txt(738,y+12,251,26,view.label,tones[view.tone] or dim,16,"RIGHT")
 local second=view.reading~=view.label and view.reading or r.enchant or ""
 ui.txt(812,y+40,177,24,shorten(second,25),dim,13,"RIGHT")
 ui.box(523,y+78,466,1,line)
 if #view.cells>0 then
  if tall then cells(ui,r,523,y+92,470,2,lines,16,32)
  else cells(ui,r,523,y+86,470,3,2,14,28) end
 end
 if view.note and (tall or #view.cells==0) then
  ui.txt(523,#view.cells==0 and y+92 or y+h-38,466,26,shorten(view.note,60),#view.cells==0 and dim or amber,13)
 end
 local area=hover(ui,old,502,y,508,h,r.choose,rowTip(r))
 if old.id then area.inventory=r.slot end
end
local function comparison(ui,r,y,tall)
 if r.view then return factCard(ui,r,y,tall) end
 local label,tint,delta,detail=verdict(r)
 local old=r.old or {}
 frame(ui,502,y,508,150,r.selected and aqua or line,panel)
 item(ui,old,524,y+21,41)
 ui.txt(582,y+12,241,26,M.slotNames[r.slot],fg,16)
 ui.txt(582,y+40,239,24,shorten(name(old),25),quality(ui,old),14)
 ui.txt(824,y+9,165,35,delta,tint,20,"RIGHT")
 ui.txt(820,y+41,169,22,detail,dim,13,"RIGHT")
 ui.box(523,y+78,466,1,line)
 ui.txt(523,y+85,239,31,label,tint,16)
 ui.txt(753,y+85,235,31,shorten(r.enchant or "",25),dim,13,"RIGHT")
 local why=note(r)
 if r.status~="uncertain" and not (r.warnings and r.warnings[1]) and r.reasons and r.reasons[1] then
  why=r.reasons[1]:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")
 end
 ui.txt(523,y+115,462,23,shorten(why,53),dim,13)
 local area=hover(ui,old,502,y,508,150,r.choose,rowTip(r))
 if old.id then area.inventory=r.slot end
end
local function destination(ui,v,pick)
 local src=pick.location
 if src then
  ui.txt(502,244,490,34,words.source,fg,19)
  ui.box(502,288,508,125,panel)
  if src.zoneId and src.zoneId~=0 and S.journal and S.journal.scene then S.journal.scene(ui,src.zoneId,514,300,101)
  else ui.art("vista"..(src.art or 0),514,300,101,101) end
  ui.txt(632,300,355,36,shorten(src.zone,27),aqua,19)
  ui.txt(632,337,355,26,shorten(src.boss or "",35),fg,15)
  ui.txt(632,366,355,25,shorten(src.note or "",40),dim,13)
  ui.hit(502,288,508,125,src.open,src.tip or src.zone)
 end
 if pick.focus then comparison(ui,pick.focus,459) end
end
local function equipment(ui,v)
 list(ui,v)
 local pick=v.selected
 if not pick then
  ui.txt(506,124,500,40,words.noItem,fg,21)
  ui.txt(506,173,500,31,words.hint,dim,14)
  return
 end
 local r=pick.focus
 ui.art("current",502,93,508,129)
 item(ui,pick,523,123,65)
 ui.txt(607,106,389,24,shorten(pick.origin or words.try,40),aqua,13)
 ui.txt(607,133,381,36,shorten(name(pick),29),quality(ui,pick),21)
 ui.txt(607,175,381,25,shorten(pick.infoText or (r and r.unit=="DPS" and words.same or pick.caption or ""),42),fg,14)
 hover(ui,pick,502,93,508,129,nil,r and rowTip(r) or pick.tip).slot=r and r.slot
 if v.page==3 then return destination(ui,v,pick) end
 ui.txt(502,244,316,34,words.options,fg,19)
 if r and r.unit=="DPS" and r.samples and r.samples>0 then
  ui.txt(822,244,188,34,fmt(words.samples,r.samples),dim,14,"RIGHT")
 end
 for j,row in ipairs(pick.rows or {}) do
  if j>2 then break end
  -- A single slot uses the room of both cards.
  comparison(ui,row,293+(j-1)*166,#pick.rows==1)
 end
 if not (pick.rows and pick.rows[1]) then
  ui.txt(503,310,490,33,shorten(pick.tip or words.noResult,49),amber,15)
 end
end
local function footer(ui,v)
 ui.box(1,629,1030,64,panel);ui.box(1,629,1030,1,line)
 if v.reset then
  ui.art("undo",25,652,20,20,aqua)
  ui.txt(56,639,169,45,words.reset,fg,14)
  ui.hit(22,639,200,45,v.reset,words.resetTip)
  ui.box(230,648,1,25,line)
 end
 local x=v.reset and 250 or 24
 local hint=v.hint or words.hint
 ui.txt(x,639,708-x,45,shorten(hint,v.reset and 49 or 72),dim,14)
 ui.hit(x,639,708-x,45,nil,hint)
 if v.action then
  local a=v.action
  if a.run then ui.art("run",724,640,286,42) else ui.box(724,640,286,42,inset) end
  local color=a.run and night or dim
  ui.txt(732,640,251,42,a.label,color,16,"CENTER")
  ui.art("forward",976,652,17,17,color)
  ui.hit(724,640,286,42,a.run,a.tip or a.label)
 end
end
function S.essentialView(ui,v)
 header(ui,v)
 if v.page==1 then home(ui,v) else equipment(ui,v) end
 footer(ui,v)
end
