-- Pure view descriptions. Both WoW and the offline renderer consume these same commands.
local S,M,db,C=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimCharacter
local fmt,min,max=string.format,math.min,math.max
local bg,panel,slate,line,ink,muted,teal,gold,red,green="080F1E","0F1B2D","182941","293E59","F0F7FF","9CB2CA","54F2DC","B3A3FF","FF948B","88E2A6"
local qcolor={[1]=ink,[2]="7BDFA0",[3]="79B9FF",[4]="D7A4FF",[5]="FFAC5D"}
local out,B,b,d,kit
local function add(k,x,y,w,h,t)
 t=t or {};t.k=k;t.x=x;t.y=y;t.w=w;t.h=h;out[#out+1]=t;return t
end
local function art(asset,x,y,w,h,color)
 return add((asset=="gem" or asset=="changed" or asset=="focus" or asset=="undo") and "decal" or "art",x,y,w,h,{asset=asset,color=color})
end
local function box(x,y,w,h,c) if w>0 and h>0 then return add((y>=10 and y<58 and x>=210) and "edge" or "fill",x,y,w,h,{color=c}) end end
local function txt(x,y,w,h,t,c,s,a)
 return add("label",x,y,w,h,{text=tostring(t),color=c or ink,size=s or 14,align=a})
end
local function hit(x,y,w,h,fn,tip,item,slot,spell) return add("hit",x,y,w,h,{fn=fn,tip=tip,item=item,slot=slot,spell=spell}) end
local function icon(x,y,size,i,spell,dim)
 local id=i and i.id
 local fallback=i and i.icon or (id and db.consumes[id] and db.consumes[id].icon) or (spell and DeltaSimSpellIcons[spell])
 return add("icon",x,y,size,size,{item=id,icon=fallback,spell=spell,dim=dim})
end
local function btn(x,y,w,h,t,fn,style,tip)
 local active=style==true
 box(x,y,w,h,style=="main" and teal or active and "103847" or slate)
 if style=="main" then art("run",x,y,w,h) end
 if active then box(x,y+h-2,w,2,teal) end
 txt(x+4,y,w-8,h,t,style=="main" and bg or active and teal or style=="warn" and gold or ink,14,"CENTER")
 hit(x,y,w,h,fn,tip)
end
local function input(x,y,w,key,value,fn,live)
 box(x,y,w,30,line);box(x+1,y+1,w-2,28,bg)
 add("input",x+8,y+1,w-16,28,{key=key,text=tostring(value),fn=fn,update=live})
end
local function check(x,y,w,label,on,fn,tip,item,spell)
 box(x,y,w,29,on and "113744" or slate)
 box(x+9,y+8,13,13,on and teal or "49566B");box(x+11,y+10,9,9,on and "113744" or slate)
 if on then box(x+13,y+12,5,5,teal) end
 local shift=0
 if item or spell then
  shift=27
  icon(x+29,y+3,23,item and {id=item} or nil,spell,not on)
 end
 txt(x+31+shift,y,w-36-shift,29,label,on and ink or muted,13);hit(x,y,w,29,fn,tip,item,nil,spell)
end
local function title(x,y,w,t) txt(x,y,w,24,t,gold,13) end
local function go(n) if n==8 then S.planner.select(1);return end;S.planner.stop();S.editSlot=nil;S.tab=n;S.resetList();S.listPage=1;S.message=nil;if n==7 then S.loot.scanBags() end end
local function nextValue(list,v,reverse)
 for i,k in ipairs(list) do if k==v then return list[(i-1+(reverse and -1 or 1))%#list+1] end end
 return list[1]
end
local function pages(key,n,size,x,y,w)
 local last=max(1,math.ceil(n/size));local page=max(1,min(last,S[key] or 1));S[key]=page
 local function move(amount) S[key]=max(1,min(last,page+amount)) end
 S.wheel=function(step) move(-step) end
 btn(x,y,38,25,"<",function() move(-1) end)
 txt(x+42,y,w-84,25,fmt("%d / %d    ·    %d %s",page,last,n,n>1 and "entrées" or "entrée"),muted,12,"CENTER")
 btn(x+w-38,y,38,25,">",function() move(1) end)
 return (page-1)*size
end
local function search(x,y,w)
 txt(x,y,88,30,"Recherche",muted,13)
 local function set(q) if S.query~=q then S.query=q;S.page=1 end end
 input(x+84,y,w-125,"search"..S.tab,S.query,set,set)
 btn(x+w-35,y,35,30,"×",function() S.resetList() end)
end
local function matches(name,id)
 local s=S.query:lower()
 return s=="" or name:lower():find(s,1,true) or tostring(id):find(s,1,true)
end
local statLabels={holy="Sacré",rap="PA dist.",pierce="Pén. sorts",mp5="Mana / 5 s",spi="Esprit",str="Force",agi="Agi",ap="PA",cr="Crit.",hr="Toucher",er="Expertise",haste="Hâte",arp="Pén.",crit="% crit.",hit="% toucher",phys="Dégâts",sta="End.",sp="Sorts",speed="% hâte",hp="PV",int="Int.",sc="% crit. sorts",sh="% toucher sorts"}
local function desc(i)
 local l={}
 if i.low then l[1]=fmt("%d–%d / %.1f s",i.low,i.high,i.speed) end
 if i.flat then l[#l+1]="+"..i.flat.." arme" end
 for _,k in ipairs({"agi","str","ap","rap","holy","pierce","mp5","spi","cr","hr","er","haste","arp","phys","crit","hit","speed","sp","sta","hp","int","sc","sh"}) do
  if i.stats[k] then l[#l+1]=i.stats[k].." "..statLabels[k] end
 end
 if i.damage then l[#l+1]=fmt("%.0f dégâts",i.damage) end
 if i.skills then for id,n in pairs(i.skills) do l[#l+1]="+"..n.." "..(({[1]="haches",[3]="masses",[5]="épées",[9]="dagues",[10]="pugilat"})[id] or "compétence") end end
 if i.effects or i.proc then l[#l+1]="Effet spécial" end
 return table.concat(l,"   ")
end
-- Native set highlights reflect the player's equipment. Show the simulated thresholds separately.
local setText={
 [143]={[2]="2 % de toucher"},
 [161]={[3]="15 PA contre les humanoïdes",[5]="1 en dagues"},
 [184]={[5]="Chance de récupérer 20 points d’énergie"},
 [261]={[2]="30 PA contre les humanoïdes"},
 [478]={[5]="Éviscération et Rupture coûtent 5 points d’énergie de moins"},
 [497]={[5]="15 % de dégâts sur Éviscération"},
 [498]={[3]="Débiter coûte 10 points d’énergie de moins"},
 [1676]={[4]="Chance de récupérer 20 points d’énergie"},
 [2099]={[2]="1 % de toucher",[4]="24 PA et 36 PA de plus contre les humanoïdes",[5]="Éviscération et Marque de mort coûtent 5 points d’énergie de moins"},
 [2136]={[4]="1 en épées"},
}
if S.mana then setText={[1673]={[4]="Courroux du croisé · +65 aux sorts pendant 10 s"},[2101]={[3]="Pièges · recharge réduite de 3 s",[5]="Visée, Flèches multiples et Coup de pied · recharge réduite de 1 s"},[2106]={[5]="Jugement · recharge réduite de 0,5 s"}} end
for sid in pairs(db.setNames) do
 local tiers=setText[sid] or {}
 setText[sid]=tiers
 for n,stats in pairs(db.sets[sid] or {}) do
  tiers[n]=tiers[n] or (stats.hit and stats.hit==stats.sh and stats.hit.." % de toucher" or desc({stats=stats}))
 end
 local model=not S.mana and DeltaSimItems.sets[sid]
 if model then
  for n,bonus in pairs(model.bonuses) do
   local proc=bonus.procs and bonus.procs[1]
   if proc then tiers[n]=tiers[n] or proc.label end
  end
 end
end
local function setSummary(counts,id)
 if S.ep then return "" end
 local sid=db.items[id] and db.items[id].set
 if not sid then return "" end
 local count=counts[sid] or 0
 local lines={fmt("Simulation   ·   %s   ·   %d pièce%s",db.setNames[sid],count,count==1 and "" or "s")}
 for n=1,9 do
  local label=setText[sid][n]
  if label then
   local state=count>=n and "|cff00ff00Actif" or "|cff9cb2caInactif"
   lines[#lines+1]=state.."   ·   "..n.." p.   "..label.."|r"
  end
 end
 if #lines==1 then lines[2]=S.ep and "Bonus de set exclus du score EP." or "|cff9cb2caAucun bonus de set modélisé pour le DPS.|r" end
 return "\n"..table.concat(lines,"\n")
end
function S.setChanges(before,after,oldID,newID)
 local old=db.items[oldID] and db.items[oldID].set
 local new=db.items[newID] and db.items[newID].set
 if old==new then return end
 local changes={}
 local function change(sid,gain)
  if not sid then return end
  local a,b=before[sid] or 0,after[sid] or 0
  local n=max(a,b)
  local label=setText[sid][n]
  if not label or a==b then return end
  local name=db.setNames[sid]:gsub(" Armor$","")
  if sid==1676 and n==4 or sid==184 and n==5 then label="Regain d’énergie"
  elseif #label>26 then label="Bonus "..n.." pièces" end
  local state=gain and "|cff00ff00Actif" or "|cffff3333Perdu"
  changes[#changes+1]=fmt("%s   ·   %s %d → %d   ·   %s|r",state,name,a,b,label)
 end
 change(old,false);change(new,true)
 if #changes>0 then return changes end
end
local function setPreview(slot,id)
 local old=b.gear[slot]
 if not (db.items[id] and db.items[id].set or db.items[old] and db.items[old].set) then return "" end
 local ok,why=M.canEquip(b.gear,slot,id)
 if not ok then return "\n"..why end
 local after=M.setCounts(b.gear,slot,id)
 local changes=S.setChanges(B.sets,after,old,id)
 local note=setSummary(after,id)
 local lost=db.items[old] and db.items[old].set
 if changes and lost and setText[lost][B.sets[lost]] then
  note=note.."\n"..changes[1]
 end
 return note
end
-- Cut at n characters, never inside an accent.
function S.shorten(text,n)
 local i=0
 for pos in text:gmatch("()[%z\1-\127\194-\244]") do i=i+1;if i>n then return text:sub(1,pos-1).."…" end end
 return text
end
local function itemName(id)
 local i=db.items[id]
 if not i then return id and ("#"..id) or "Vide" end
 return C_Item and C_Item.GetItemNameByID and C_Item.GetItemNameByID(id) or i.name
end
local function specialization(v)
 if S.mana then return S.mana.label(v.options) end
 local t=v.talents
 return t.Mutilate and "Mutilate" or t.DeathMark and "Death Mark" or t.Hemorrhage and "Hemorrhage" or v.options.backstab and "Backstab" or t.Venom and "Combat Venom" or "Sinister Strike"
end
local function slotChanged(slot)
 for _,k in ipairs({"gear","ench","suffix"}) do
  if S.live[k][slot]~=b[k][slot] then return true end
 end
end
local function restoreSlot(s)
 local ok,msg=M.equip(b,s,S.live.gear[s])
 if not ok then S.message=msg;return end
 b.ench[s]=S.live.ench[s];b.suffix[s]=S.live.suffix[s]
 S.changed("Pièce portée rétablie.")
end
local function count(t)
 local n=0
 for _,v in pairs(t) do if v then n=n+1 end end
 return n
end
local function selectSlot(slot,mode)
 S.tab=1;S.editSlot=true;S.slot=slot;S.mode=mode or 1;S.resetList();S.message=nil
end
local poisonIDs={IP={6947,6949,6950,8926,8927,8928},DP={2892,2893,8984,8985,20844},TX={5654}}
local function poisonInfo(hand)
 local p=b.poisons[hand]
 if not p then return nil,"Sans poison" end
 local name=({IP="Instantané",DP="Mortel",TX="Toxine"})[p.kind] or p.kind
 return (poisonIDs[p.kind] or {})[p.rank],name.." "..(({"I","II","III","IV","V","VI"})[p.rank] or p.rank)
end
local function character()
 art("scene",22,114,510,508)
 local n=0
 for _,slot in ipairs(M.slots) do if slotChanged(slot) then n=n+1 end end
 txt(53,121,448,33,S.live.name,ink,23,"CENTER")
 txt(77,154,400,22,S.ep and S.class.name.."    /    "..S.ep.profile().name or specialization(B).."    /    "..M.points(b.talents,1).."  ·  "..M.points(b.talents,2).."  ·  "..M.points(b.talents,3),teal,14,"CENTER")
 add("model",139,179,276,339,{gear=b.gear})
 add("edge",151,518,252,22,{color="10223A"})
 txt(111,518,332,22,n>0 and (n==1 and "1 pièce modifiée" or n.." pièces modifiées") or "Glisser pour tourner   ·   Molette pour zoomer",n>0 and gold or muted,12,"CENTER")
 local short={[9]="Poignets",[11]="Anneau 1",[12]="Anneau 2",[13]="Bijou 1",[14]="Bijou 2",[16]="Droite",[17]="Gauche"}
 for j,slot in ipairs({1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18}) do
  local weapon=j>14
  local left=j<8
  local x=weapon and (170+(j-15)*85) or left and 34 or 476
  local y=weapon and 547 or 165+(j-1)%7*56
  local id=b.gear[slot];local i=db.items[id];local e=M.enchant(b,slot)
  local modified=slotChanged(slot)
  local active=S.editSlot and S.slot==slot
  local color=i and qcolor[i.q] or muted
  add("edge",x-2,y-2,46,46,{color=active and teal or modified and gold or color})
  add("edge",x-1,y-1,44,44,{color=bg})
  if i then icon(x+1,y+1,40,{id=id,icon=i.icon}) else
   txt(x,y,42,42,"+",muted,24,"CENTER")
  end
  if e then
   add("badge",x+26,y+26,19,19,{color=teal})
   local badge=icon(x+27,y+27,17,{icon=e.icon},e.apply);badge.product=e.product
   badge.k="mini"
  end
  if modified then art("changed",x-5,y-5,17,17) end
  if active then art("focus",x-6,y-6,54,54) end
  local label=short[slot] or M.slotNames[slot]
  if weapon then txt(x-20,y+44,82,22,label,active and teal or muted,12,"CENTER")
  else txt(left and x+49 or x-68,y,61,42,label,active and teal or modified and gold or muted,12,left and "LEFT" or "RIGHT") end
  local stone=db.consumes[b.stones[slot]]
  local suffix=db.suffixes[b.suffix[slot]]
  local detail=(e and "\n"..e.name or "")..(suffix and "\n"..suffix.name or "")..(stone and "\n"..stone.name or "")
  if not S.ep and not S.mana and (slot==16 or slot==17) then local _,poison=poisonInfo(slot==16 and "mh" or "oh");detail=detail.."\n"..poison end
  local region=hit(weapon and x-16 or left and x-3 or x-67,y-3,weapon and 74 or 112,weapon and 69 or 48,function(button)
   if button=="RightButton" and modified then restoreSlot(slot);return end
   if active then S.editSlot=nil;S.resetList() else selectSlot(slot) end
  end,M.slotNames[slot].."\n"..itemName(id)..(i and "\n"..desc(i) or "")..detail..(modified and "\nClic droit pour rétablir cet emplacement." or ""),id,modified and slot or nil)
  if id and not modified then region.inventory=slot
  elseif i and i.suffix and suffix then
   -- Keep this simulated bonus link local to the preview, separate from chat links.
   region.previewLink="item:"..id..":"..(e and e.id or "")..string.rep(":",11).."1:"..b.suffix[slot]
  end
  local summary=setSummary(B.sets,id)
  region.tip=region.tip..summary
  region.nativeTip=(modified and "Pièce simulée" or "Pièce portée")..(detail~="" and ("   ·   Dans la simulation"..detail) or "")..
   summary..(modified and "\nClic droit pour rétablir cet emplacement." or "\nClique pour changer cette pièce.")
 end
end
local rows={{"Puissance d’attaque","ap"},{"Agilité","agility"},{"Critique","crit",true},{"Toucher","hit",true},{"Expertise","expertise",true},{"Hâte","hasteMult",true},{"Force","strength"},{"Pénétration d’armure","armorPen"},{"Critique des sorts","spellCrit",true},{"Toucher des sorts","spellHit",true}}
if S.mana then
 if S.mana.hunter then
  rows[1]={"PA distance","rap"};rows[3]={"Crit. distance","rangedCrit",true};rows[4]={"Toucher dist.","rangedHit",true}
  rows[7]={"PA en mêlée","ap"};rows[8]={"Intelligence","intellect"};rows[9]={"Critique en mêlée","crit",true}
 else
  rows[2]={"Sorts","sp"};rows[8]={"Intelligence","intellect"}
 end
 rows[5]={"Mana","mana"}
end
local function stat(j)
 local row=rows[j]
 local val=B[row[2]]
 if j==3 and B.mh and (B.mh.type=="Dagger" or B.mh.type=="Fist") then val=val+(B.talents.HackAndSlash or 0) end
 if j==6 then val=(val-1)*100 end
 return fmt(row[3] and "%.2f %%" or "%.0f",val)
end
local function coloredDelta(value,digits)
 local amount,color=S.deltaDisplay(value,digits)
 return "|cff"..color..amount.."|r"
end
local function meter(x,y,w)
 local r=S.results
 art("meter",x,y,w,126)
 txt(x+21,y+12,w-126,22,r and r.preview and "ESTIMATION EN COURS" or "DÉGÂTS PAR SECONDE",teal,13)
 local value=r and fmt("%.1f",r.dps) or "—"
 txt(x+18,y+32,221,56,value,ink,42)
 local sub=r and fmt("± %.1f à 95 %%   ·   %d combats",1.96*r.stdev/math.sqrt(r.iterations),r.iterations) or fmt("Boss %d    ·    %d ± %d s    ·    %d combats",d.target.level,d.duration,d.durationVariation,d.iterations)
 if r and r.elapsed then sub=sub..fmt("   ·   %.1f s",r.elapsed) end
 txt(x+21,y+89,w-44,25,sub,muted,13)
 if r and r.delta then
  local amount,color=S.deltaDisplay(r.delta)
  txt(x+w-227,y+33,207,36,amount.." DPS",color,21,"RIGHT")
  txt(x+w-247,y+65,227,22,"depuis le dernier calcul",muted,12,"RIGHT")
  hit(x+w-245,y+25,234,63,nil,fmt("Variation de %s ± %.1f DPS à 95 %%.\n%s",coloredDelta(r.delta),r.margin,math.abs(r.delta)<=r.margin and "Écart incertain." or "Même cible et même durée."))
 else art("pulse",x+w-149,y+29,128,50,teal) end
end
local function dashboard()
 meter(545,114,465)
 txt(548,249,230,25,"CARACTÉRISTIQUES",muted,13)
 btn(869,247,141,27,"Tout afficher",function() go(2) end)
 for j=1,6 do
  local x,y=545+(j-1)%2*235,283+math.floor((j-1)/2)*51
  box(x,y,230,46,panel)
  art("stat"..j,x+10,y+11,24,24,j%2==1 and teal or gold)
  txt(x+42,y,97,46,j==1 and not (S.mana and S.mana.hunter) and "Puissance" or rows[j][1],muted,13)
  txt(x+126,y,92,46,stat(j),ink,17,"RIGHT")
  hit(x,y,230,46,function() go(2) end,rows[j][1].."\n"..stat(j))
 end
 if S.mana then S.mana.cards(kit,b,B,go) else
 txt(548,442,264,25,"PRÉPARATION DU RAID",muted,13)
 btn(869,441,141,27,"Configurer",function() go(4) end)
 for j,hand in ipairs({"mh","oh"}) do
  local x=545+(j-1)*235;local slot=j+15
  local id,name=poisonInfo(hand)
  local stone=b.stones[slot]
  box(x,477,230,78,panel)
  txt(x+12,480,206,23,j==1 and "Main droite" or "Main gauche",ink,14)
  for k,key in ipairs({id or false,stone or false}) do
   local u=x+12+(k-1)*109
   if key then icon(u,513,25,{id=key}) else box(u,513,25,25,slate) end
   local text=k==1 and name or not key and "Sans pierre" or key==18262 and "Pierre" or "Huile / pierre"
   txt(u+30,503,78,45,text,key and teal or muted,12)
   hit(u-3,504,108,43,function() if k==1 then go(4) else selectSlot(slot,4) end end,text,key or nil)
  end
 end
 end
 for j,row in ipairs({{"Buffs",count(b.buffs),4},{"Consommables",count(b.consumes),4},{"Boss",d.target.level,5}}) do
  local x=545+(j-1)*157
  box(x,563,151,59,panel);art("prep"..j,x+10,579,27,27,j==3 and gold or teal)
  txt(x+45,569,102,24,row[2],ink,18)
  txt(x+45,593,103,23,row[1],muted,12)
  hit(x,563,151,59,function() go(row[3]) end,"Modifier dans "..(j==3 and "Combat" or "Préparation"))
 end
end
local function summary()
 meter(22,114,393)
 box(22,252,393,370,panel)
 title(41,265,280,"CARACTÉRISTIQUES")
 for j,row in ipairs(rows) do
  local y=295+(j-1)*31
  if j<=6 then art("stat"..j,39,y+6,18,18,j%2==1 and teal or gold) end
  txt(68,y,219,31,row[1],muted,14);txt(293,y,102,31,stat(j),ink,15,"RIGHT")
  box(39,y+30,356,1,line)
 end
 box(427,114,583,508,panel)
 btn(441,127,275,32,"Répartition des dégâts",function() S.chart=1;S.listPage=1 end,S.chart==1)
 btn(721,127,275,32,"Poids des statistiques",function() S.chart=2 end,S.chart==2)
 if S.chart==2 then
  if S.weights then
   title(450,183,300,"DPS PAR POINT OU PAR %");title(876,183,124,"ÉQUIV. PA")
   for i,w in ipairs(S.weights) do
    local y=221+(i-1)*47
    box(448,y,538,43,slate)
    txt(460,y,220,43,w.name.." ("..w.unit..")",ink,14)
    local amount,color=S.deltaDisplay(w.value,3)
    txt(688,y,175,43,fmt("%s ± %.3f",amount,w.margin),color,14,"RIGHT")
    txt(870,y,100,43,S.weights[1].value>0 and fmt("%.2f",w.value/S.weights[1].value) or "—",ink,14,"RIGHT")
   end
  else txt(452,300,532,125,"Mesure le gain de DPS apporté par chaque statistique.",muted,16,"CENTER") end
  btn(448,550,538,42,"Calculer les poids des stats",function() if not S.busy then S.simulate(true) end end,true)
 elseif S.results then
  local res=S.results;local list={};local source=S.damageIcons(b)
  for k,v in pairs(res.abilities) do if v.dps>0 then list[#list+1]={name=k,v=v} end end
  table.sort(list,function(x,y) return x.v.dps>y.v.dps end)
  local first=pages("listPage",#list,10,562,582,313)
  for j=1,10 do
   local e=list[first+j]
   if e then
    local y=175+(j-1)*40
    local visual=source(e.name)
    icon(446,y+2,29,visual,visual.spell)
    txt(484,y,192,32,e.name,ink,13);box(682,y+11,141,9,slate)
    art(j<=3 and "cool" or "violet",682,y+11,max(1,141*e.v.dps/list[1].v.dps),9)
    txt(830,y,73,32,fmt("%.1f",e.v.dps),teal,14,"RIGHT")
    txt(910,y,76,32,fmt("%.1f %%",100*e.v.dps/res.dps),muted,14,"RIGHT")
    hit(445,y,541,35,nil,fmt("%s\n%.1f utilisations   ·   %.1f critiques\n%.1f ratés   ·   %.1f esquives   ·   %.1f ticks",e.name,e.v.casts,e.v.crits,e.v.miss,e.v.dodge,e.v.ticks),not visual.spell and visual.id or nil,nil,visual.spell)
   end
  end
 else
  art("pulse",623,270,192,75,teal)
  txt(450,368,537,49,"Lance un calcul pour voir tes sources de dégâts.",ink,17,"CENTER")
  btn(592,442,260,38,"Calculer le DPS",function() S.simulate(false,true) end,"main")
 end
end
local localized={}
local function localName(id,i)
 if not C_Item or not C_Item.GetItemNameByID then return i.name end
 if not localized[id] then localized[id]=C_Item.GetItemNameByID(id) end
 return localized[id] or i.name
end
local function equipment()
 character()
 if not S.editSlot then if S.ep then S.ep.dashboard(kit,B,go) else dashboard() end;return end
 local sel=S.slot
 local current=db.items[b.gear[sel]]
 box(545,114,465,508,panel)
 for i,label in ipairs({"Objet","Enchant.","Suffixe","Pierre / huile"}) do
  if i<4 or not S.ep and (sel==16 or sel==17) then btn(556+(i-1)*111,125,106,29,label,function() S.mode=i;S.resetList() end,S.mode==i) end
 end
 search(557,164,323)
 btn(888,164,110,30,"Terminer",function() go(1) end,true)
 local list,mode={},S.mode
 local function offer(id,i)
  if matches(i.name,id) or (mode==1 and matches(localName(id,i),id)) then list[#list+1]={id=id,i=i} end
 end
 if mode==1 then
  for id,i in pairs(db.items) do if M.fits(i,sel) then offer(id,i) end end
 elseif mode==2 then
  for _,e in ipairs(db.enchants) do if M.enchantFits(e,current) then offer(e.id,e) end end
 elseif mode==3 then
  for _,id in ipairs(current and current.suffix or {}) do if db.suffixes[id] then offer(id,db.suffixes[id]) end end
 elseif (sel==16 or sel==17) and current and current.wt~="OffHand" then
  for id,i in pairs(db.consumes) do if M.stoneFits(current,i) then offer(id,i) end end
 end
 table.sort(list,function(u,v)
  if u.i.ilvl~=v.i.ilvl then return (u.i.ilvl or 0)>(v.i.ilvl or 0) end
  if u.i.name~=v.i.name then return u.i.name<v.i.name end
  return u.id<v.id
 end)
 local first=pages("page",#list,7,558,585,438)
 local target=({b.gear,b.ench,b.suffix,b.stones})[mode]
 local function set(id)
  if mode==1 then
   if id and id==b.gear[sel] then return end
   local ok,msg=M.equip(b,sel,id);if not ok then S.message=msg;return end
  else target[sel]=id end
  S.changed()
 end
 local active=target[sel]
 local key=(mode==1 or mode==2) and M.rateKey(active,mode==2)
 if key then
  d.rates=d.rates or {}
  local summon=mode==1 and DeltaSimEffectInfo.observed[active]
  txt(558,199,204,27,summon and ("Dégâts sur "..summon.." s") or "Déclenchements / min",gold,13)
  input(767,196,93,"rate"..key,d.rates[key] or 0,function(value)
   local n=tonumber((value:gsub(",",".")))
   if not n or n<0 or n>(summon and 10000000 or 60) then S.message=summon and "Total de dégâts invalide." or "Taux attendu entre 0 et 60.";return end
   d.rates[key]=n>0 and n or nil;S.changed("Hypothèse enregistrée.")
  end)
  hit(558,199,204,27,nil,summon and "Total des dégâts de toutes les créatures pour une activation complète. Estimation au prorata du temps actif. Zéro désactive cet effet." or "Fréquence inconnue dans WoWSims. Zéro désactive cet effet. Ce réglage est enregistré pour cet effet.")
 else
  title(558,199,310,M.slotNames[sel].."   /   "..(active and (mode==1 and itemName(active) or "#"..active) or "Aucun"))
 end
 btn(877,201,119,24,"Retirer",function() set(nil) end)
 if #list==0 then txt(563,302,426,110,"Aucun choix compatible.",muted,15,"CENTER") end
 for j=1,7 do
  local row=list[first+j]
  if row then
   local id,i,y=row.id,row.i,231+(j-1)*50
   box(557,y,439,47,active==id and "21433F" or slate)
   if mode~=3 then
    local pic=icon(564,y+7,33,{id=mode~=2 and id or nil,icon=i.icon},mode==2 and i.apply or nil)
    if mode==2 then pic.product=i.product end
   end
   local x=mode~=3 and 606 or 568
   txt(x,y+2,(mode==1 and 887 or 921)-x,22,mode==1 and localName(id,i) or mode==2 and S.journal.enchantName(i) or i.name,qcolor[i.q] or ink,13)
   txt(mode==1 and 888 or 920,y+2,66,22,mode==1 and "Niv. "..(i.ilvl or 0) or mode==2 and (active==id and "Actuel" or "") or "#"..id,muted,12,"RIGHT")
   local details=desc(i)
   if mode==3 then
    local stats={}
    for k,v in pairs(i.stats) do stats[k]=math.floor(v*current.points/10000+.5) end
    details=desc({stats=stats})
   end
   if mode==4 and (id==3824 or id==3829) then details=id==3824 and "Trait de l’ombre" or "Éclair de givre" end
   if details=="" then details="Aucun bonus offensif chiffré" end
   local meta=DeltaSimEffectInfo
   local note=mode==1 and (meta.missing[id] or meta.tips[id]) or mode==2 and meta.enchTips[id]
   local inactive=mode==1 and not (S.mana and meta.manaOnly[id]) and meta.out[id] or mode==2 and meta.enchOut[id]
   if S.ep then note=nil;inactive=nil end
   local partial=mode==1 and M.partialItem(id) or mode==2 and M.partialEnchant(i)
   local manual=partial and M.rateKey(id,mode==2)
   if manual and meta.observed[id] then
    details=d.rates and d.rates[manual] and (d.rates[manual].." dégâts par invocation · estimation") or "Invocation · dégâts à renseigner"
   elseif manual then
    details=(d.rates and d.rates[manual] and (d.rates[manual].." / min") or "Fréquence à régler").."   ·   "..(note or details)
   elseif partial then details=note or ("Effet non simulé   ·   "..details)
   elseif inactive then details=inactive.."   ·   "..details
   elseif note then details=details=="Effet spécial" and note or note.."   ·   "..details end
   if mode==2 and not (manual or partial or inactive) then details=S.journal.bonus(i) end
   txt(x,y+23,(mode==1 and 954 or 986)-x,21,details,partial and gold or muted,12)
   local tip=i.name.."   #"..id.."\n"..details..(i.wt and "\n"..i.wt or "")..(i.faction and "\nRestriction de faction" or "")
   if mode==1 then tip=tip.."\nPorté en jeu   "..itemName(S.live.gear[sel]).."\nClic droit pour essayer et calculer." end
   if mode==1 then
    art(S.insights.has(id) and "pinned" or "star",965,y+14,19,19,S.insights.has(id) and "FFD47C" or muted)
    hit(958,y,37,47,function() S.insights.toggle(id) end,"Ajouter ou retirer ce modèle des favoris.")
   end
   local region=hit(557,y,mode==1 and 400 or 439,47,function(button)
    set(id)
    if button=="RightButton" and target[sel]==id then if S.busy then S.stop() end;S.simulate(false,true) end
   end,tip,(mode==1 or mode==4) and id or nil,mode==1 and sel or nil,mode==2 and i.apply or nil)
   if mode==2 then region.item=i.product;region.spell=i.apply end
   local summary=mode==1 and setPreview(sel,id) or ""
   region.tip=region.tip..summary
   region.nativeTip=((note or inactive or partial) and (details.."\n") or "").."Clic droit pour tester et calculer."..summary
  end
 end
end
local function talents()
 title(22,110,190,"TALENTS")
 txt(209,110,110,24,M.points(b.talents).." / 51 pts",teal,15)
 txt(331,110,470,24,"Clic gauche pour ajouter un point, clic droit pour le retirer.",muted,13)
 btn(830,108,180,28,"Réinitialiser les arbres",function() b.talents={};b.needsTalents=nil;b.fallback=nil;b.options.backstab=nil;b.options.useSnD=nil;if S.mana then S.mana.auto(b) end;S.changed() end)
 local names=S.mana and S.mana.trees or {"Assassinat","Combat","Finesse"}
 for j,tr in ipairs(DeltaSimData.talentTrees) do
  local x=22+(j-1)*333
  box(x,148,322,421,panel)
  art("school"..j,x+1,149,320,43)
  if S.mana then icon(x+13,156,28,nil,tr.talents[1].spell) else art("spec"..j,x+13,156,28,28) end
  txt(x+51,153,180,34,names[j],ink,17)
  txt(x+234,153,72,34,M.points(b.talents,j).." pts",teal,14,"RIGHT")
  box(x+14,189,294,1,line)
  local pos={}
  for _,v in ipairs(tr.talents) do
   pos[v.key]={x+30+v.col*73,201+v.row*52}
  end
  for _,v in ipairs(tr.talents) do
   local source=pos[DeltaSimPrereqs[v.key]];local p=pos[v.key]
   if source then
    local color=b.talents[v.key] and teal or "415063"
    box(source[1]+18,source[2]+18,2,p[2]-source[2],color)
    box(min(p[1],source[1])+18,p[2]+18,math.abs(p[1]-source[1]),2,color)
   end
  end
  for _,v in ipairs(tr.talents) do
   local u,y=unpack(pos[v.key]);local n=b.talents[v.key] or 0
   local color=n==v.max and gold or n>0 and teal or "54647B"
   box(u,y,39,39,color);box(u+1,y+1,37,37,bg)
   icon(u+3,y+3,33,nil,v.spell,n==0)
   add("badge",u+29,y+26,32,17,{color=bg})
   txt(u+29,y+26,32,17,n.."/"..v.max,n>0 and color or muted,12,"CENTER")
   local req=DeltaSimPrereqs[v.key]
   local label=C_Spell and C_Spell.GetSpellName and C_Spell.GetSpellName(v.spell) or v.name
   local detail=C_Spell and C_Spell.GetSpellDescription and C_Spell.GetSpellDescription(v.spell)
   hit(u-3,y-3,65,48,function(button)
    local ok,msg=M.rank(b,v,button=="RightButton" and -1 or 1)
    if ok then b.needsTalents=nil;b.fallback=nil;S.changed(label.."    "..(b.talents[v.key] or 0).."/"..v.max) else S.message=msg end
   end,label.."    "..n.."/"..v.max..(detail and "\n"..detail or "")..(req and "\nPrérequis · "..req or ""),nil,nil,not detail and v.spell or nil)
  end
 end
 txt(22,583,151,35,"Code WoWSims",muted,14)
 input(159,585,525,"talents",C.TalentString(b.talents),function(s)
  local t=C.ParseTalentString(s);local ok,msg=M.validTalents(t)
  if ok then b.talents=t;b.needsTalents=nil;b.fallback=nil;b.options.backstab=nil;b.options.useSnD=nil;if S.mana then S.mana.auto(b) end;S.changed("Talents importés.") else S.message=msg or "Code invalide." end
 end)
 btn(698,585,150,30,"Talents actuels",function() b.talents=M.copy(S.live.talents);b.needsTalents=S.live.unreadable;b.fallback=S.live.fallback;if S.mana then b.options=M.copy(S.live.options) end;b.options.backstab=nil;b.options.useSnD=nil;S.changed() end)
 btn(857,585,153,30,"Spés WoWSims",function() go(6) end)
end

local buffNames={
 {"markOfTheWild","Marque du fauve"},{"greaterBlessingOfKings","Bénédiction des rois"},{"greaterBlessingOfMight","Bénédiction de puissance"},
 {"battleShout","Cri de guerre"},{"leaderOfThePack","Chef de la meute"},{"moonkinAura","Aura de sélénien"},
 {"strengthOfEarthTotem","Totem de force de la terre"},{"graceOfAirTotem","Totem de grâce aérienne"},{"windfuryTotem","Totem Furie-des-vents"},
 {"powerWordFortitude","Mot de pouvoir : Robustesse"},{"furiousHowl","Hurlement furieux"},{"atieshMage","Atiesh (mage)"},
 {"campChair","Camp · Chaise"},{"campLodestone","Camp · Magnétite"},{"campFishBowl","Camp · Aquarium"},
 {"campSharpeningWheel","Camp · Meule"},{"campEnchantedLute","Camp · Luth enchanté"},{"darkInspiration","Sombre inspiration"}
}
local buffTips={windfuryTotem="Attaque supplémentaire",flametongueTotem="Dégâts de feu sur les coups blancs de la main droite",
 greaterBlessingOfKings="+10 % aux attributs",campFishBowl="+8 % aux attributs"}
local extraNames={flametongueTotem="Totem Langue de feu",battleShout2="Cri de guerre amélioré",
 greaterBlessingOfMight2="Puissance améliorée",strengthOfEarthTotem2="Force de la terre améliorée",graceOfAirTotem2="Grâce aérienne améliorée",
 arcaneIntellect="Intelligence des arcanes",bloodPact="Pacte de sang",admiralsHat="Chapeau d’amiral",
 darkspear="Sombrelance",aspectOfTheWild="Aspect de la nature",campFactionBanner="Camp · Bannière de faction",
 campFirstAidKit="Camp · Premiers soins",campIncenseCandle="Camp · Encens",campManaWell="Camp · Puits de mana",
 concentrationAura="Aura de concentration",devotionAura="Aura de dévotion",fireResistanceAura="Aura de résistance au feu",
 frostResistanceAura="Aura de résistance au givre",shadowResistanceAura="Aura de résistance à l’ombre",
 fireResistanceTotem="Totem de résistance au feu",frostResistanceTotem="Totem de résistance au givre",
 natureResistanceTotem="Totem de résistance à la nature",greaterBlessingOfLight="Bénédiction de lumière",
 greaterBlessingOfWisdom="Bénédiction de sagesse",greaterBlessingOfSalvation="Bénédiction de salut",
 innervates="Innervation",manaSpringTotem="Totem Fontaine de mana",manaTideTotems="Totem de vague de mana",
 powerInfusions="Infusion de puissance",prayerOfSpirit="Prière d’esprit",retributionAura="Aura de vindicte",
 shadowProtection="Protection contre l’ombre",stoneskinTotem="Totem de peau de pierre",thorns="Épines",trueshotAura="Aura de précision"}
local listed,extras={},{}
for _,v in ipairs(buffNames) do listed[v[1]]=true end
for k in pairs(db.buffs) do if not listed[k] then extras[#extras+1]=k end end
table.sort(extras,function(x,y)
 local function weight(k) return (buffTips[k] or k:find("2$")) and 1 or next(db.buffs[k]) and 2 or 3 end
 if weight(x)~=weight(y) then return weight(x)<weight(y) end
 return x<y
end)
for _,k in ipairs(extras) do
 local label=k:gsub("(%u)"," %1"):gsub("^%l",string.upper)
 buffNames[#buffNames+1]={k,extraNames[k] or label}
end
local buffIcons={markOfTheWild=1126,greaterBlessingOfKings=25898,greaterBlessingOfMight=25782,battleShout=6673,leaderOfThePack=17007,moonkinAura=24907,strengthOfEarthTotem=8075,graceOfAirTotem=8835,windfuryTotem=8512,powerWordFortitude=1243,furiousHowl=24604,arcaneIntellect=1459,flametongueTotem=8227,bloodPact=6307,devotionAura=465}
local function buffs()
 local z=b
 btn(22,111,203,30,"Appliquer le raid",function() M.prepareRaid(b,true,S.state);S.changed("Préparation du raid activée.") end,true,S.mana and "Active les buffs de raid sans consommables." or "Applique les poisons, pierres, améliorations et consommables de référence WoWSims.")
 btn(234,111,131,30,"Tout retirer",function() M.prepareRaid(b,false);S.changed() end,nil,S.mana and "Retire les buffs, les consommables et les pierres." or "Retire les buffs, les consommables, les poisons et les pierres.")
 txt(382,111,628,30,S.mana and fmt("%d buffs    /    %d consommables    /    %d pierres ou huiles",count(b.buffs),count(b.consumes),count(b.stones)) or fmt("%d buffs    /    %d consommables    /    %d poisons    /    %d pierres ou huiles",count(b.buffs),count(b.consumes),count(b.poisons),count(b.stones)),muted,14,"RIGHT")
 box(22,153,503,469,panel);title(35,161,230,"AMÉLIORATIONS DU RAID")
 local offset=pages("buffPage",#buffNames,18,288,160,222)
 for j=1,18 do
  local p=buffNames[offset+j]
  if p then
   local k=p[1]
   local details=buffTips[k] or desc({stats=db.buffs[k]})
   if details=="" then details="Sans effet sur le DPS modélisé." end
   check(34+((j-1)%2)*241,193+math.floor((j-1)/2)*35,235,p[2],z.buffs[k],function() M.toggleBuff(z,k);S.changed() end,p[2].."\n"..details,nil,buffIcons[k])
  end
 end
 if S.mana then title(35,516,420,"PIERRES ET HUILES")
 for j=1,2 do
  local slot=15+j;local x=34+(j-1)*241
  local stone=b.stones[slot]
  if B[j==1 and "mh" or "oh"] then
   if stone then icon(x,557,30,{id=stone}) end
   btn(x+33,555,200,34,stone and db.consumes[stone].name or (j==1 and "Main droite" or "Main gauche"),function() selectSlot(slot,4) end,stone~=nil)
  end
 end else
 title(35,513,425,"POISONS ET PIERRES")
 for j,hand in ipairs({"mh","oh"}) do
  local ps=z.poisons[hand]
  local code=ps and (ps.kind..ps.rank) or "—"
  local codes={"—","IP6","DP4","DP5","IP1","IP2","IP3","IP4","IP5","DP1","DP2","DP3","TX1"}
  local x=34+(j-1)*241
  local id,label=poisonInfo(hand)
  if id then icon(x,544,30,{id=id}) end
  btn(x+33,544,202,30,(j==1 and "Droite   /   " or "Gauche   /   ")..label,function(button)
   local k=nextValue(codes,code,button=="RightButton")
   z.poisons[hand]=k~="—" and {kind=k:sub(1,2),rank=tonumber(k:sub(3))} or nil
   S.changed()
  end,true,"IP = poison instantané\nDP = poison mortel\nTX = Instant Toxin\nLe chiffre indique le rang.")
  local stone=b.stones[j+15]
  if stone then icon(x,580,30,{id=stone}) end
  btn(x+33,580,202,30,stone and (stone==18262 and "Pierre élémentaire" or db.consumes[stone].name) or "Ajouter une pierre",function() selectSlot(j+15,4) end,stone~=nil)
 end
 end
 box(537,153,473,469,panel)
 title(550,161,309,"CONSOMMABLES")
 btn(860,160,135,25,S.only and "Tout afficher" or "Sélection",function() S.only=not S.only;S.page=1 end,S.only)
 search(550,194,446)
 local list={}
 for id,i in pairs(db.consumes) do
  if (not S.mana or i.kind~=12) and i.kind~=13 and i.kind~=6 and matches(i.name,id) and (not S.only or z.consumes[id]) then
   list[#list+1]={id=id,i=i}
  end
 end
 local function priority(r)
  if z.consumes[r.id] then return 0 end
  if M.food[r.id] then return 1 end
  if r.i.zone or next(r.i.stats) then return 2 end
  return 3
 end
 table.sort(list,function(x,y)
  if priority(x)~=priority(y) then return priority(x)<priority(y) end
  return x.i.name<y.i.name
 end)
 local start=pages("page",#list,10,551,584,444)
 for j=1,10 do
  local v=list[start+j]
  if v then
   local y=232+(j-1)*35
   local details=desc(v.i)
   local mana=S.mana and S.mana.potions[v.id]
   if mana then details=mana[1].."–"..mana[2].." mana" end
   if v.i.zone then details="Bonus selon la zone" end
   if v.id==12217 then details="Souffle de feu" end
   if v.id==250951 then details="Nuage toxique" end
   if v.id==8956 then details="Feu toutes les 3 s" end
   if v.id==12450 then details="3 % hâte pendant 20 s" end
   if v.id==7676 then details="+100 énergie" end
   if details=="" then details="Sans effet modélisé" end
   check(550,y,273,v.i.name,z.consumes[v.id],function()
    local ok,msg=M.toggleFood(z,v.id);if ok then S.changed() else S.message=msg end
   end,v.i.name.."   #"..v.id.."\n"..details,v.id)
   txt(829,y,166,29,details,muted,12,"RIGHT")
  end
 end
end
local function numberField(x,y,label,k,src,lo,hi)
 txt(x,y,160,30,label,muted,14)
 input(x+160,y,104,k,src[k],function(val)
  local n=tonumber(val)
  if not n or n<lo or n>hi then S.message=fmt("Valeur attendue entre %d et %d.",lo,hi);return end
  src[k]=math.floor(n)
  if k=="armor" then d.manualArmor=src[k] end
  if k=="armor" or k=="level" then d.target.boss=nil end
  if k=="duration" then S.encounter.normalize(d) end
  if k=="level" then d.followTarget=false end
  d.durationVariation=min(d.duration-1,d.durationVariation);S.changed()
 end)
end
local function combat()
 local z=b
 title(22,111,265,"RÉGLAGES DE COMBAT")
 txt(254,111,415,30,S.encounter.label(d.target),muted,14)
 btn(675,110,335,35,S.arena and "Rotation et paramètres" or "Boss, cibles et seuils",function() S.arena=not S.arena;S.petSelect=nil end,true)
 if S.arena then S.encounter.view(kit,b,B);return end
 box(22,154,474,468,panel);art("school2",22,154,474,42);if S.mana then icon(37,162,28,nil,S.mana.hunter and 19434 or 20271) else art("spec2",37,162,28,28) end;title(78,164,397,"ROTATION   /   "..specialization(B))
 if S.mana then S.mana.options(kit,b,B) else
 local opts={{"useSnD","Entretenir Débiter (Slice and Dice)"},{"prioSlice","Anticiper la fin de Débiter"},{"backstab","Utiliser Backstab"},{"stealth","Commencer en camouflage"},{"ambush","Ouverture avec Ambush"},{"useVanishGarrote","Utiliser Disparition pour les dégâts"},{"ambushVanish","Ambush après Disparition"},{"ambushGhost","Ambush après Ghostly Strike"},{"expose","Entretenir Exposer l’armure"},{"backstabRank9","Backstab rang 9 (livre)"},{"eviscerateRank9","Éviscération rang 9 (livre)"}}
 for j,row in ipairs(opts) do
  local k=row[1];local on=z.options[k]
  if on==nil then
   if k=="useSnD" then on=(z.talents.ImprovedSliceAndDice or 0)>=3
   elseif k=="backstab" then on=(B).options.backstab
   else on=k=="useVanishGarrote" end
  end
  check(38,199+(j-1)*30,442,row[2],on,function()
   z.options[k]=not on
   if k=="ambush" and not on then z.options.stealth=true end
   if k=="stealth" and on then z.options.ambush=false end
   S.changed()
  end)
 end
 btn(38,535,216,29,"Éviscération   /   "..(z.options.evisCP and (z.options.evisCP.." pts") or "Auto"),function()
  local cp=nextValue({0,3,4,5},z.options.evisCP or 0)
  z.options.evisCP=cp~=0 and cp or nil;S.changed()
 end,true,"Seuil de points de combo, hors fin de combat et Sang froid. Auto suit WoWSims.")
 btn(262,535,218,29,"Rupture   /   "..(({"Priorité","Jamais"})[z.options.ruptureMode] or "Auto"),function()
  local r=((z.options.ruptureMode or 0)+1)%3
  z.options.ruptureMode=r~=0 and r or nil;S.changed()
 end,true,"En priorité, utilise Rupture dès quatre points si le saignement est absent. Auto suit WoWSims.")
 btn(38,570,442,33,"Réglages automatiques pour ces talents",function() z.options={backstabRank9=z.options.backstabRank9,eviscerateRank9=z.options.eviscerateRank9};S.changed() end)
 end
 box(508,154,502,468,panel);art("school1",508,154,502,42);art("prep3",524,162,28,28);title(565,164,399,"CIBLE PRINCIPALE   /   DE DOS")
 local t=d.target
 numberField(526,201,"Durée (s)","duration",d,10,1200)
 numberField(526,240,"Variation ± (s)","durationVariation",d,0,d.duration-1)
 numberField(526,279,"Simulations","iterations",d,10,10000)
 numberField(526,318,"Armure","armor",t,0,50000)
 numberField(526,357,"Niveau","level",t,60,63)
 local mobs=M.mobNames
 local selected=(t.mob or 0)+1
 for index,pair in pairs(M.families) do if pair[2]==t.family then selected=index end end
 btn(803,201,188,30,mobs[selected],function()
  local index=selected%#mobs+1
  -- Trolls retain Humanoid bonuses in addition to family-specific effects.
  d.followTarget=false;t.boss=nil
  local pair=M.families[index]
  if pair then t.mob,t.family=pair[1],pair[2] else t.mob,t.family=index-1,nil end
  S.changed()
 end,true,"Une cible générique désactive les bonus par type de créature. Les familles activent les bonus associés aux Trolls, Murlocs, porcins, dinosaures et élémentaires de terre.")
 check(803,240,188,"Zone des flacons",t.zone,function() t.zone=not t.zone and 616 or nil;S.changed() end,"Active les bonus de flacons de la zone 616.")
 btn(803,279,188,30,"Valeurs du raid",function() d.followTarget=false;d.target=M.copy(M.target);d.duration=180;d.durationVariation=5;S.changed() end)
 btn(803,318,188,30,"Calcul    /    "..d.budget.." ms",function()
  d.budget=nextValue({3,5,8},d.budget)
 end,nil,"Budget de calcul par image. 3 ms pour la fluidité, 8 ms pour la vitesse.")
 btn(803,357,188,30,"Nouvelle série",function() S.newSeed() end,nil,"Efface les résultats mémorisés et change la graine aléatoire du prochain calcul.")
 title(526,400,439,"AFFAIBLISSEMENTS")
 local debuffs={{"sunder","Fracasser armure"},{"exposeArmor","Exposer l’armure"},{"curseOfRecklessness","Malédiction de témérité"},{"faerieFire","Lucioles"},{"curseOfElements","Malédiction des éléments"},{"giftOfArthas","Don d’Arthas"}}
 for j,p in ipairs(debuffs) do
  local k=p[1]
  check(526+((j-1)%2)*236,434+math.floor((j-1)/2)*37,229,p[2],t[k],function() t[k]=not t[k];S.changed() end)
 end
 for j,p in ipairs(S.insights.presets) do
  btn(526+(j-1)*117,543,112,29,p[1].."  "..p[2].." s",function() S.insights.preset(j) end,
    d.duration==p[2] and t.level==p[3] and d.durationVariation==p[4] and not d.followTarget,
    "Niveau "..p[3].."   ·   "..p[2].." s. Réinitialise le type de cible et conserve l’armure et les affaiblissements.")
 end
 check(735,579,130,"Je saigne",t.bleeding,function() t.bleeding=not t.bleeding;S.changed() end,"Fingerbreaker Stamp · le porteur subit un saignement pendant tout le combat.")
 check(865,579,126,"Neige",t.snowy,function() t.snowy=not t.snowy;S.changed() end,"Zone enneigée · livreur d’Everlook en 3 à 4 impacts.")
 check(526,579,205,"Suivre ma cible",d.followTarget,function()
  d.followTarget=not d.followTarget
  if d.followTarget then d.manualArmor=t.armor;S.insights.target() end
 end,"Créatures de niveau 60 à 63. Utilise l’armure WoWSims si elle est renseignée, sinon l’armure manuelle. Les réductions d’armure de même catégorie ne se cumulent pas.")
end
local function profiles()
 if S.buildView then S.builds.view(kit) elseif S.mana then S.mana.models(kit,b,go) else
 box(22,114,570,508,panel);title(38,125,472,"MODÈLES WOWSIMS   /   NIVEAU 60")
 txt(38,156,520,22,"Choisis un équipement complet ou uniquement les talents.",muted,14)
 for j=1,7 do
  local index=j*2-1;local pre=DeltaSimPresets[index]
  local y=193+(j-1)*51
  art("spec"..(({1,2,2,3,1,3,3})[j]),37,y+4,27,27)
  txt(72,y,143,36,pre.name:match("^(.-) ·"),ink,14)
  for k,label in ipairs({"Pré-raid","BiS","Talents"}) do
   btn(217+(k-1)*121,y,114,35,label,function()
    local p=M.preset(index+(k==2 and 1 or 0),true,b.race)
    if k==3 then b.talents=p.talents;b.needsTalents=nil;b.options=p.options;S.changed("Talents et rotation appliqués.")
    else S.replace(p) end
    go(k==3 and 3 or 1)
   end,k==2)
  end
 end
 txt(38,552,526,26,"Les modèles incluent les consommables et les buffs du raid.",muted,13)
 btn(38,581,536,30,"Comparer les talents et rotations sur ma fiche",S.builds.compare,true,"Comparer les modèles WoWSims compatibles à équipement identique.")
 end
 box(604,114,406,508,panel);title(621,125,370,"MES SAUVEGARDES")
 input(621,159,236,"name",b.name,function(v) if v:find("%S") then b.name=v end end)
 local saved=S.state.saved or {};S.state.saved=saved
 btn(867,159,126,30,"Enregistrer",function()
  table.insert(saved,1,M.copy(b));S.message="Fiche enregistrée.";S.page=1
 end,true)
 btn(621,204,372,31,"Race    /    "..b.race,function(button) b.race=nextValue(M.races,b.race,button=="RightButton");S.changed() end)
 local first=pages("page",#saved,6,622,581,370)
 for j=1,6 do
  local i=first+j;local v=saved[i]
  if v then
   local y=250+(j-1)*54
   btn(621,y,304,42,v.name,function() S.replace(M.copy(v));go(1) end,nil,"Charger cette fiche")
   btn(932,y,61,42,S.del==i and "OK ?" or "×",function()
    if S.del==i then table.remove(saved,i);S.del=nil else S.del=i end
   end,"warn","Cliquer deux fois pour supprimer.")
  elseif #saved==0 and j==1 then txt(621,313,372,75,"Aucune fiche enregistrée.",muted,15,"CENTER") end
 end
end
local L=S.loot
local function itemHit(v,x,y,w,h,fn,tip)
 if v.result then
  for _,row in ipairs(v.result.rows) do
   if row.mobNotes then tip=tip.."\n"..table.concat(row.mobNotes,"\n") end
   if row.setChanges then
    tip=tip.."\n"..(#v.result.rows>1 and M.slotNames[row.slot].."   ·   " or "")..table.concat(row.setChanges,"\n")
   end
  end
 end
 local region=hit(x,y,w,h,fn,v.name.."\n"..tip,v.id)
 region.nativeTip=tip;region.link=v.link
end
local function oldHit(row,x,y,w,h,r)
 local tip=M.slotNames[row.slot].."   ·   "..itemName(row.old)
 if row.error then tip=tip.."\n"..row.error
 else
  tip=tip.."\nRemplacement   ·   "..(row.enchantName or (row.ench and "#"..row.ench or "sans enchantement"))
  if row.delta then
   if S.ep then tip=tip..fmt("\n%.1f → %.1f EP",r.score,row.score) else
   tip=tip..fmt("\n%.1f → %.1f DPS   (%s %%)\nÉcart   %s ± %.1f DPS à 95 %%",r.dps,row.dps,coloredDelta(row.percent,2),coloredDelta(row.delta),row.margin)
   end
  end
 end
 if row.mobNotes then tip=tip.."\n"..table.concat(row.mobNotes,"\n") end
 if row.setChanges then tip=tip.."\n"..table.concat(row.setChanges,"\n") end
 for _,detail in ipairs(S.insights.detailLines(r,row)) do tip=tip.."\n"..detail end
 local area=hit(x,y,w,h,nil,tip,row.old)
 if row.old then area.inventory=row.slot end
end
local function verdict(r,row,color)
 if row.error then return row.error,red end
 if not row.delta then return r.interrupted and "Interrompu" or "Calcul en cours",muted end
 if S.ep then
  if #r.notes>0 then return "À vérifier",gold end
  return row.delta>0 and "Gain en EP" or row.delta<0 and "Perte en EP" or "Score identique",color
 end
 local label,kind=S.insights.summary(r,row)
 if kind=="gain" or kind=="loss" then return label,color end
 return label,kind=="equal" and muted or gold
end
local function lineText(r,row)
 if not row.delta then return verdict(r,row) end
 local amount,color=S.deltaDisplay(row.delta)
 if S.ep then return amount.." EP",color end
 return fmt("%s ± %.1f DPS",amount,row.margin),color
end
local function status(r)
 if not r then return "Clique sur un objet pour le comparer." end
 if r.error then return r.error end
 if not r.best and #r.rows>0 then
  for _,row in ipairs(r.rows) do if not row.error then return "Simulation en cours…" end end
  return "Aucun emplacement compatible"
 end
 return "Simulation en cours…"
end
local function enchantText()
 return "À enchantement égal"
end
-- Collect the drawing commands of another window with the same primitives.
function S.compose(draw)
 local previous=out
 out={}
 local ok,err=pcall(draw,kit)
 local result=out
 out=previous
 if not ok then error(err,0) end
 return result
end
function S.rollLayout(roll)
 local previous=out;out={}
 local v=roll.item
 local r=v.result
 local list,index=L.available()
 box(0,0,428,268,line);box(1,1,426,266,bg)
 art("strip",1,1,426,42);art("run",1,1,426,2)
 art("tab7",14,12,22,22,teal)
 txt(43,5,148,34,"DeltaSim   /   Butin",ink,15)
 if #list>1 then
  btn(198,10,26,25,"<",function() L.nextRoll(-1) end)
  txt(225,9,57,26,index.." / "..#list,muted,13,"CENTER")
  btn(283,10,26,25,">",function() L.nextRoll(1) end)
 end
 txt(312,5,62,34,(roll.seconds or "…").." s",roll.seconds and roll.seconds<=10 and red or teal,16,"RIGHT")
 btn(384,9,31,26,"×",L.dismiss,nil,"Ferme cette comparaison. Le jet reste disponible dans WoW.")
 icon(15,55,43,v)
 txt(70,50,341,25,v.name,qcolor[v.info.q] or ink,16)
 txt(70,75,341,22,enchantText().."   ·   "..(S.ep and S.ep.profile().name or r and r.n and ((r.preview and "Aperçu   ·   " or "")..r.n.." combats") or "Comparé à ta pièce portée"),muted,13)
 itemHit(v,14,50,400,50,nil,v.origin.."   ·   "..enchantText())
 box(13,107,402,39,slate)
 local fact,facts=S.essential.facts(v)
 if fact then
  local view=fact.view
  local tips={}
  for _,one in ipairs(facts) do
   tips[#tips+1]=M.slotNames[one.slot].."   ·   "..one.view.label
   for _,cell in ipairs(one.view.cells) do tips[#tips+1]="    "..cell.tip end
   if #one.view.cells==0 and one.view.note then tips[#tips+1]="    "..one.view.note end
  end
  txt(23,107,226,39,view.label,S.tones[view.tone] or muted,16)
  txt(253,107,150,39,M.slotNames[fact.slot],muted,13,"RIGHT")
  for j=1,min(6,#view.cells) do
   local cell=view.cells[j]
   local more=j==6 and #view.cells>6
   txt(17+(j-1)%3*133,153+math.floor((j-1)/3)*31,129,29,more and S.text("view.more",#view.cells-5) or cell.text,more and muted or S.tones[cell.tone] or muted,13)
  end
  if #view.cells==0 then txt(17,153,394,29,view.note or "",muted,13,"CENTER") end
  hit(13,107,402,108,nil,table.concat(tips,"\n"))
  r=nil
 elseif r and r.best then
  local row=r.best
  local amount,color=S.deltaDisplay(row.delta)
  local label,c=verdict(r,row,color)
  txt(23,107,186,39,label,c,16)
  local percent=S.deltaDisplay(row.percent)
  txt(204,107,198,39,fmt("%s %s   %s %%",amount,S.unit,percent),color,18,"RIGHT")
 else txt(20,107,388,39,status(r),muted,13,"CENTER") end
 if r then
  for j,row in ipairs(r.rows) do
   local y=151+(j-1)*34
   if row.old then icon(15,y+2,26,{id=row.old,icon=db.items[row.old] and db.items[row.old].icon}) end
   txt(50,y,104,30,M.slotNames[row.slot],ink,13)
   local label,color=lineText(r,row)
   if row.error then txt(155,y,257,30,label,color,12,"RIGHT")
   else
    local name,tint=itemName(row.old),muted
    if row.delta and not S.ep then
     local label,kind,uncertain=S.insights.summary(r,row)
     if kind=="partial" or uncertain or kind=="equal" then
      name=kind=="partial" and label or uncertain and "Écart incertain" or label
      tint=kind=="equal" and muted or gold
     end
    end
    txt(153,y,121,30,S.shorten(name,18),tint,12)
    txt(275,y,137,30,label,color,13,"RIGHT")
   end
   oldHit(row,14,y,397,31,r)
  end
 end
 if r and r.best and #r.rows==1 then
  txt(15,184,396,29,fmt("%.1f %s portés    →    %.1f %s avec cet objet",r.score or r.dps,S.unit,r.best.score or r.best.dps,S.unit),muted,13,"CENTER")
 end
 box(1,222,426,45,panel)
 local warning=r and #r.notes>0
 local improving=r and r.best and S.auto and S.auto.improving(v.key)
 local refine=r and r.best and r.n==60 and not r.preview and not S.busy and not improving
 local width=(refine or improving) and 123 or 249
 txt(15,225,width,38,warning and "Voir les limites" or "Jet dans WoW",warning and gold or muted,13)
 hit(14,224,width,40,nil,warning and table.concat(r.notes,"\n") or fact and S.text("roll.tip") or S.ep and "Écart du score par rapport à ton équipement porté." or "DPS par rapport aux pièces portées. Talents et préparation de ta fiche. Aucun jet automatique.")
 if improving then txt(140,225,121,38,S.text("quest.refining"),teal,13) end
 if refine then
  local n=max(200,min(500,DeltaSimDB.iterations))
  btn(140,229,121,30,"Affiner",function() L.calculate(v,n) end,nil,"Prolonge le calcul sur "..n.." combats par emplacement, en réutilisant les 60 premiers.")
 end
 btn(269,229,145,30,"Voir le détail",function() L.open(2,nil,v) end,true,"Ouvre la comparaison et les infobulles de l’équipement.")
 local result=out;out=previous;return result
end
local function loot()
 box(22,114,393,508,panel)
 for j,label in ipairs({"Mes sacs","Butin récent","Banque"}) do
  btn(35+(j-1)*124,127,119,31,label,function() L.setSource(j) end,L.source==j,j==3 and "Les onglets accessibles sont chargés quand la banque est ouverte." or nil)
 end
 search(36,169,365)
 local list={}
 for _,v in ipairs(L.source==1 and L.bags or L.source==3 and L.bank or L.recent) do
  if matches(v.name,v.id) or matches(v.info.name,v.id) or matches(M.slotNames[v.slots[1]],v.id) then list[#list+1]=v end
 end
 local first=pages("page",#list,7,37,582,363)
 if #list==0 then
  art("tab7",193,291,50,50,muted)
  txt(39,350,358,37,S.query~="" and "Aucun résultat" or L.source==3 and not L.bankOpen and "Banque fermée" or L.source==2 and "Aucun butin récent" or "Aucune pièce compatible",ink,17,"CENTER")
  txt(39,386,358,28,L.source==3 and "Ouvre ta banque pour voir ses équipements." or L.source==1 and "Les objets du catalogue apparaissent ici." or "Les objets de la session apparaîtront ici.",muted,13,"CENTER")
 end
 for j=1,7 do
  local v=list[first+j]
  if v then
   local y=211+(j-1)*51
   local chosen=v==L.pick
   box(35,y,367,47,chosen and "113D47" or slate)
   if chosen then box(35,y,3,47,teal) end
   icon(44,y+6,35,v)
   txt(89,y+1,302,23,v.name,qcolor[v.info.q] or ink,14)
   local t=#v.slots==2 and ({[11]="Anneau",[13]="Bijou",[16]="Arme"})[v.slots[1]] or M.slotNames[v.slots[1]]
   txt(89,y+23,130,21,t,muted,12)
   local detail=v.roll and ((v.roll.seconds or "…").." s   ·   Jet en cours") or v.origin
   local color=v.roll and teal or muted
   if v.result and v.result.best and not v.roll then detail,color=lineText(v.result,v.result.best)
   elseif d.lootAuto and not v.roll and not v.result then detail="En attente" end
   txt(214,y+23,178,21,detail,color,12,"RIGHT")
   itemHit(v,35,y,367,47,function() L.select(v) end,v.origin.."\nClique pour comparer avec les pièces portées.")
  end
 end
 box(428,114,582,508,panel)
 art("meter",428,114,582,96)
 local v=L.pick
 local r=v and v.result
 if not v then
  art("tab7",449,141,38,38,teal)
  txt(505,128,484,35,"Comparer une pièce",ink,22)
  txt(506,164,481,26,"La référence est ton équipement porté en jeu.",muted,14)
  local how={
   {"Mode auto","Survole une pièce dans tes sacs, ta banque ou le butin pour voir le gain."},
   {"Butin récent","Retrouve les pièces de la session ou tape /dsim butin suivi d’un lien."},
   {"Jets de groupe","Une fenêtre affiche le gain estimé pendant le jet. Tu choisis dans WoW."}}
  for j,p in ipairs(how) do
   local y=219+(j-1)*82
   box(444,y,550,74,slate)
   art(({"tab2","tab7","bolt"})[j],459,y+21,28,28,teal)
   txt(500,y+6,484,27,p[1],ink,16);txt(500,y+34,481,28,p[2],muted,13)
  end
 else
  icon(448,135,54,v)
  txt(518,125,346,33,v.name,qcolor[v.info.q] or ink,19)
  txt(518,159,346,29,(v.roll and ("Jet   ·   "..(v.roll.seconds or "…").." s") or v.origin).."   ·   Niv. "..(v.info.ilvl or "—"),muted,14)
  itemHit(v,445,124,420,76,nil,desc(v.info).."\n"..v.origin)
  btn(874,131,116,29,S.insights.has(v.id) and "     Suivi" or "     Favori",function() S.insights.toggle(v.id) end,S.insights.has(v.id))
  art(S.insights.has(v.id) and "pinned" or "star",886,137,17,17,S.insights.has(v.id) and "FFD47C" or muted)
  btn(874,166,116,28,"Duos",function() S.planner.select(2,v) end,nil,"Teste cette pièce avec celles des sacs et de la banque ouverte.")
  if r and r.best then
   local row=r.best
   local amount,color=S.deltaDisplay(row.delta)
   local label,c=verdict(r,row,color)
   txt(448,219,251,43,amount.." "..S.unit,color,28)
   txt(449,262,318,24,fmt("%s    ·    %s %%",label,coloredDelta(row.percent,2)),c,14)
   txt(707,221,281,34,fmt("%.1f  →  %.1f %s",r.score or r.dps,row.score or row.dps,S.unit),ink,18,"RIGHT")
   txt(704,262,283,24,M.slotNames[row.slot].."    ·    "..(S.ep and S.ep.profile().name or r.n.." combats"),muted,13,"RIGHT")
  else
   txt(450,221,536,60,status(r),ink,16,"CENTER")
  end
  title(449,291,532,"À LA PLACE DE")
  txt(721,291,267,24,S.ep and "Écart en points d’équivalence" or "Écart de DPS   ·   marge à 95 %",muted,12,"RIGHT")
  if r then
   for j,row in ipairs(r.rows) do
    local y=321+(j-1)*73
    local label,color=lineText(r,row)
    box(444,y,551,67,slate)
    if row==r.best then box(444,y,3,67,color) end
    if row.old then icon(455,y+14,39,{id=row.old,icon=db.items[row.old] and db.items[row.old].icon}) end
    txt(505,y+7,213,25,M.slotNames[row.slot],ink,14)
    txt(505,y+32,213,27,itemName(row.old),muted,13)
    if row.error then txt(709,y+6,273,54,label,red,12,"RIGHT")
    else
     txt(717,y+5,156,28,label,color,14,"RIGHT")
     local detail,tint=row.score and fmt("%.1f EP",row.score) or "…",muted
     if row.delta and not S.ep then
      detail,tint=verdict(r,row,color)
     end
     txt(713,y+32,160,25,detail,tint,13,"RIGHT")
     btn(888,y+17,95,33,"Essayer",function() L.tryOn(row) end,nil,"Remplace cette pièce dans la fiche du simulateur. Les autres modifications sont conservées. Tu peux annuler.")
    end
    oldHit(row,446,y,438,67,r)
   end
   if #r.notes>0 then
    txt(449,464,538,24,"Calcul partiel   ·   survole ce message pour voir les limites.",gold,13)
    hit(445,464,550,24,nil,table.concat(r.notes,"\n"))
   elseif r.best and r.best.mobNotes then
    txt(449,464,538,24,r.best.mobNotes[1],muted,13)
    hit(445,464,550,24,nil,table.concat(r.best.mobNotes,"\n").."\nChoisis le type de cible dans Combat.")
   elseif r.best then
    txt(449,464,538,24,S.ep and "Survole la pièce portée pour voir le détail du score." or "Si la marge inclut zéro, le sens de la variation reste incertain.",muted,13)
   end
  end
 end
 box(444,495,551,1,line)
 local enchInfo="Même enchantement que la pièce portée, ou aucun si elle n’en a pas."
 box(445,506,550,29,slate)
 txt(456,506,527,29,enchInfo,muted,13)
 hit(445,506,550,29,nil,"Chaque emplacement garde son enchantement permanent. L’enchantement d’origine de l’objet du sac est ignoré dans le calcul. Un enchantement incompatible empêche cette comparaison.")
 check(445,543,550,"Afficher la fenêtre de comparaison pendant les jets",d.lootPopup~=false,L.togglePopup,"Fenêtre déplaçable pour les objets du catalogue. Aucun clic automatique sur Besoin ou Cupidité.")
 local auto=S.auto
 check(445,580,550,"Mode auto   ·   "..S.unit.." dans les infobulles",d.lootAuto,function() auto.set(not d.lootAuto) end,"Simule hors combat les objets de tes sacs, de la banque ouverte et du butin. Le survol est prioritaire. Les chiffres indiquent les pièces analysées et le total, sans doublons.")
 local progress=d.lootAuto and (auto.lastError and "Calcul interrompu" or auto.done.." / "..auto.total.." analysés") or "Désactivé"
 txt(835,580,148,29,progress,d.lootAuto and teal or muted,12,"RIGHT")
 if d.lootAuto and auto.total>0 then
  box(449,611,542,2,slate);box(449,611,542*auto.done/auto.total,2,teal)
 end
end
local tabs={"Personnage","Dégâts","Talents","Préparation","Combat","Modèles","Sacs & butin","Améliorer","Bilan"}
local tabX={22,148,249,351,479,578,677,800,915,1012}
kit={add=add,box=box,txt=txt,hit=hit,btn=btn,title=title,icon=icon,art=art,input=input,nextValue=nextValue,pages=pages,check=check,qcolor=qcolor}
local function guide() S.guideView(kit) end
local views={equipment,summary,talents,buffs,combat,profiles,loot,guide,function() S.review.view(kit) end}
function S.layout(recovering)
 out={};d=DeltaSimDB;b=S.sheet;S.wheel=nil
 -- F4 owns navigation. The Expert path and error recovery work without a provider.
 if not recovering and S.essentialModel then
  local view=S.essentialModel()
  if view then S.essentialView(kit,view);return out end
 end
 B=S.profile()
 box(0,0,1032,694,line);box(1,1,1030,692,bg)
 art("strip",1,1,1030,58)
 art("run",1,1,1030,2)
 art("mark",21,9,47,43,teal)
 txt(77,10,166,40,"DeltaSim",ink,25)
 box(218,18,1,25,line)
 if S.ep then
  S.ep.window(kit,B,go,views,recovering)
  return out
 end
 txt(233,12,S.previous and 207 or 309,36,S.class.name:upper().."  /  "..(b.level or 60).."  /  "..specialization(B),muted,13)
 if S.previous then
  btn(446,14,96,32,"     Annuler",function() S.undo() end,nil,"Annule la dernière modification de ta fiche.")
  art("undo",455,20,19,19,gold)
 end
 btn(548,14,104,32,S.text("display.essential"),S.display.back,nil,S.text("display.backTip"))
 if S.mana then btn(658,14,106,32,"Passer en EP",function() S.toggleMode(true) end,nil,"Comparer les poids d’équipement sans simuler les combats.")
 else btn(658,14,106,32,"Sauvegardes",function() go(6) end,nil,"Nommer et enregistrer ta fiche dans Modèles.") end
 btn(770,14,196,32,"Revenir à mon personnage",function() S.restore();if not S.profile().error then S.simulate(false,true,true) end end,true,S.mana and "Relit les objets et talents du personnage et rétablit les buffs de raid." or "Relit ton équipement et tes talents. Réactive les poisons, les pierres, les buffs et les consommables du raid. Tu peux annuler.")
 btn(970,14,40,32,"×",function() S.frame:Hide() end)
 box(1,60,1030,41,panel)
 for j,v in ipairs(tabs) do
  local x,w=tabX[j],tabX[j+1]-tabX[j]-2
  if S.tab==j then box(x,60,w,40,"103447");art("cool",x,98,w,3) end
  art(j==8 and "bolt" or "tab"..(j==1 and 2 or j==2 and 1 or j),x+6,71,18,18,S.tab==j and teal or muted)
  txt(x+23,60,w-25,39,v,S.tab==j and teal or ink,w<130 and 13 or 15,"CENTER")
  hit(x,60,w,40,function() go(j) end)
 end
 if recovering then
  txt(60,300,912,40,"Affichage interrompu. Clique sur un onglet pour continuer.",ink,17,"CENTER")
  return out
 end
 views[S.tab]()
 box(1,634,1030,59,panel);box(2,634,1028,1,line)
 if S.tab==9 then
  if S.busy then box(22,635,max(1,988*(S.progress or 0)),2,teal).progressBar=true end
  txt(22,646,763,35,S.busy and "Simulation du combat…" or "Le rapport dépend des conditions de combat et de la préparation simulée.",muted,14).progress=S.busy
  btn(810,646,200,35,"Régler le combat",function() go(5) end)
  return out
 end
 if S.tab==8 then
  local p=S.planner
  -- Tenue has a growing candidate count and a separate finalist progress bar.
  if p.running and p.mode~=6 and p.total>0 then box(22,635,max(1,math.floor(988*p.done/p.total)),2,teal) end
  local mode=p.mode==6 and "Tenues" or (p.mode==3 or p.mode==4 or p.deep) and "Toutes les options" or "Sélection rapide"
  local count=p.candidates or 0
  txt(22,640,523,24,S.message or p.message or "Lance l’analyse pour classer les améliorations.",teal,14)
  txt(22,665,523,20,mode.."   ·   "..count.." possibilités   ·   "..(p.skipped or 0).." incompatibles",muted,12)
  btn(559,646,183,36,"Personnage",function() go(1) end)
  btn(750,646,260,36,p.running and "Arrêter" or "Analyser",function()
   if p.running then p.stop() else S.message=nil;p.run() end
  end,"main","Analyse les objets avec les talents de ta fiche et l’équipement que tu portes. Le calcul se met à jour progressivement.")
  art("bolt",766,654,19,19,bg)
  return out
 end
 local status=fmt("%s   /   niv. %d   /   %d ± %d s   /   %d combats",S.encounter.label(d.target),d.target.level,d.duration,d.durationVariation,d.iterations)
 local leading=S.tab==7 and fmt("Boss %d    ·    %d armure    ·    %d ± %d s",d.target.level,d.target.armor,d.duration,d.durationVariation)
 local r=S.results
 local result=r and fmt("%s%.1f DPS   %s",r.preview and "Estimation   " or "",r.dps,r.delta and fmt("   %s ± %.1f depuis le dernier calcul",coloredDelta(r.delta),r.margin) or "")
 local showDPS=S.tab>2 and S.tab~=7 or S.tab==1 and S.editSlot
 if S.busy then box(22,635,max(1,988*(S.progress or 0)),2,teal).progressBar=true end
 txt(22,641,526,23,S.busy and "Calcul en cours" or S.message or leading or (showDPS and result) or status,S.busy and teal or S.message and gold or (leading or result and showDPS) and teal or ink,14).progress=S.busy
 local hint=S.tab==7 and "Équipement porté en jeu    ·    Talents et préparation de ta fiche" or S.tab==1 and (S.editSlot and "Clic droit sur un objet pour le tester et lancer le calcul." or "Clique sur un emplacement pour changer la pièce ou l’enchantement.") or "Les changements restent dans le simulateur."
 local note=S.tab==7 and hint or B.error or B.warnings[1] or (S.busy and result) or hint
 txt(22,664,523,20,note,S.tab==7 and muted or B.error and red or #B.warnings>0 and gold or muted,12)
 hit(22,640,524,46,nil,(B.error or S.message or status).."\n"..table.concat(B.warnings,"\n"))
 btn(559,646,183,36,S.tab==1 and "Voir les dégâts" or "Personnage",function() go(S.tab==1 and 2 or 1) end)
 local compare=S.tab==7
 local label=L.pick and ("Comparer   ·   "..d.iterations.." combats") or L.source==3 and "Actualiser la banque" or "Actualiser les sacs"
 btn(750,646,260,36,S.busy and "Arrêter" or compare and label or "Calculer le DPS",function()
  if compare and not S.busy then
   if L.pick then L.calculate(L.pick,d.iterations) else L.setSource(L.source==3 and 3 or 1) end
   return
  end
  S.simulate(false,true)
 end,"main",S.busy and "Interrompre le calcul en cours." or compare and "Clique sur un objet pour un test rapide de 60 combats. Pour affiner la comparaison, règle le nombre de combats dans Combat." or "Calcule le DPS de ta fiche. Une estimation apparaît après 20 combats pour les séries de 60 ou plus.")
 art(compare and not S.busy and "swap" or "bolt",766,654,19,19,bg)
 return out
end
