-- Equipment modules reuse the character model, picker, loot window and guide.
local S,M=DeltaSim,DeltaSimProfiles
local class=S.class
local EP=class and class.ep
if not EP then return end
local ink,muted,teal,slate,panel,gold="F0F7FF","A5BCD2","54F2DC","182941","0F1B2D","F5CD80"
local fmt=string.format
local tabs={{1,"Personnage","tab2"},{2,"Profils et poids","tab3"},{7,"Sacs & butin","tab7"},{8,"Améliorer","bolt"}}
local function rows(p)
 local list={}
 for key,w in pairs(EP.profile().weights) do
  local value=p.stats[key] or 0
  list[#list+1]={key=key,weight=w,value=value,score=value*w}
 end
 table.sort(list,function(a,b)
  if a.score~=b.score then return a.score>b.score end
  if a.weight~=b.weight then return a.weight>b.weight end
  return a.key<b.key
 end)
 return list
end
local function number(n) return (fmt("%.2f",n):gsub("0+$",""):gsub("%.$",""):gsub("%.",",")) end
local function profileButton(ui,x,y,w,profile)
 local active=profile==EP.profile()
 ui.box(x,y,w,55,active and "174153" or slate)
 ui.box(x,y,3,55,active and class.color or "34536C")
 ui.icon(x+11,y+10,35,nil,profile.spell)
 ui.txt(x+56,y+3,w-77,26,profile.name,active and class.color or ink,15)
 ui.txt(x+56,y+27,w-61,22,profile.description,muted,12)
 if active then ui.art("tick",x+w-24,y+9,15,15,class.color) end
 ui.hit(x,y,w,55,function() EP.select(profile) end,"Utiliser les poids WoWSims de ce profil pour la fiche, le butin et les suggestions.")
end
function EP.dashboard(ui,p,go)
 local ref=M.build(S.live)
 local delta,color=S.deltaDisplay(p.score-ref.score)
 ui.art("meter",545,114,465,126)
 ui.txt(566,125,414,23,"SCORE D’ÉQUIPEMENT   /   "..EP.profile().name,class.color,14)
 ui.txt(565,149,262,51,fmt("%.1f EP",p.score),ink,34)
 ui.txt(817,156,169,36,delta.." EP",color,20,"RIGHT")
 ui.txt(566,203,417,23,fmt("Équipement porté   ·   %.1f EP",ref.score),muted,14)
 ui.txt(545,251,260,26,"STYLE DE JEU",muted,13)
 ui.btn(868,248,142,30,"Voir les poids",function() go(2) end)
 local w=#class.profiles==3 and 151 or 229
 for i,profile in ipairs(class.profiles) do profileButton(ui,545+(i-1)*(w+6),289,w,profile) end
 ui.txt(546,359,364,26,"PRINCIPALES CONTRIBUTIONS",muted,13)
 local list=rows(p)
 for i=1,5 do
  local q=list[i]
  if q and q.score>0 then
   local y=392+(i-1)*35
   ui.box(545,y,465,31,panel)
   ui.box(545,y,math.max(3,math.floor(465*q.score/list[1].score)),31,"17394B")
   ui.txt(556,y,223,31,EP.labels[q.key],ink,14)
   ui.txt(773,y,108,31,number(q.value),muted,14,"RIGHT")
   ui.txt(891,y,107,31,number(q.score).." EP",class.color,14,"RIGHT")
   ui.hit(545,y,465,31,function() go(2) end,number(q.value).." × "..number(q.weight).." EP par unité")
  end
 end
 local warnings=table.concat(p.warnings,"\n")
 ui.txt(546,573,462,22,"Les EP comparent les statistiques de l’équipement.",muted,13)
 ui.txt(546,595,462,22,"Effets spéciaux, bonus de set et plafonds exclus.",gold,13)
 ui.hit(545,571,465,49,function() go(2) end,"Score indicatif pour le niveau 60. Voir les poids.\n"..warnings)
end
local function profiles(ui,p)
 ui.box(22,114,348,508,panel)
 ui.txt(39,128,316,28,"Profils du "..class.name,ink,19)
 ui.txt(39,161,315,24,"WoWSims Forever   /   niveau 60",class.color,13)
 for i,profile in ipairs(class.profiles) do profileButton(ui,38,203+(i-1)*65,316,profile) end
 ui.txt(39,404,313,26,"COMMENT LIRE LES POINTS",muted,12)
 ui.txt(39,437,313,23,class.reference,ink,14)
 ui.txt(39,466,314,22,"Un gain en vert indique un meilleur score",muted,13)
 ui.txt(39,487,314,22,"avec les poids de ce profil.",muted,13)
 ui.txt(39,522,312,21,"Les poids restent fixes quand tu changes",muted,13)
 ui.txt(39,543,312,21,"de talents ou dépasses un plafond.",muted,13)
 ui.txt(39,581,312,26,"Aucun combat simulé pour ce profil.",gold,13)
 ui.box(382,114,628,508,panel)
 ui.art("meter",382,114,628,65)
 ui.txt(401,123,292,40,EP.profile().name.."   /   Poids",ink,18)
 ui.txt(703,123,284,40,number(p.score).." EP",class.color,21,"RIGHT")
 for i,name in ipairs({"Statistique","Quantité","Poids","Points"}) do
  ui.txt(({401,635,754,870})[i],178,i==1 and 220 or 107,27,name,muted,13,i==1 and "LEFT" or "RIGHT")
 end
 local list=rows(p)
 local first=ui.pages("epPage",#list,13,399,583,593)
 for i=1,13 do
  local q=list[first+i]
  if q then
   local y=209+(i-1)*28
   ui.box(393,y,604,27,i%2==1 and slate or "122038")
   ui.txt(402,y,231,27,EP.labels[q.key],ink,13)
   ui.txt(635,y,107,27,number(q.value),muted,13,"RIGHT")
   ui.txt(754,y,107,27,number(q.weight),ink,13,"RIGHT")
   ui.txt(870,y,107,27,number(q.score),q.score>0 and class.color or muted,13,"RIGHT")
  end
 end
end
function EP.window(ui,p,go,views,recovering)
 ui.txt(234,12,S.previous and 206 or 308,36,class.name.."    /    "..EP.profile().name,class.color,15)
 if S.previous then ui.btn(446,14,96,32,"Annuler",S.undo) end
 ui.btn(548,14,104,32,S.text("display.essential"),S.display.back,nil,S.text("display.backTip"))
 ui.btn(658,14,106,32,"Simulation",function() S.toggleMode(false) end,true)
 ui.btn(770,14,196,32,"Revenir à mon personnage",S.restore,true,"Relire les pièces et enchantements portés.")
 ui.btn(970,14,40,32,"×",function() S.frame:Hide() end)
 ui.box(1,60,1030,41,panel)
 for j,tab in ipairs(tabs) do
  local x=22+(j-1)*248
  local active=S.tab==tab[1]
  if active then ui.box(x,60,244,40,"103447");ui.box(x,98,244,3,class.color) end
  ui.art(tab[3],x+27,71,18,18,active and class.color or muted)
  ui.txt(x+27,60,196,39,tab[2],active and class.color or ink,15,"CENTER")
  ui.hit(x,60,244,40,function() go(tab[1]) end)
 end
 if recovering then ui.txt(50,280,930,40,"Choisis un onglet pour reprendre.",ink,17,"CENTER");return end
 if S.tab==2 then profiles(ui,p)
 elseif S.tab==1 or S.tab==7 or S.tab==8 then views[S.tab]()
 else go(1);views[1]() end
 ui.box(1,634,1030,59,panel)
 local planner=S.planner
 local planning=S.tab==8
 local loot=S.tab==7
 if planning and planner.running and planner.total>0 then ui.box(22,635,math.max(1,988*planner.done/planner.total),2,class.color) end
 ui.txt(22,639,525,25,S.message or p.error or planning and planner.message or "Points d’équivalence   ·   "..EP.profile().name,p.error and gold or class.color,14)
 ui.txt(22,664,525,20,(planning or loot) and "Référence portée   ·   Enchantement identique   ·   Statistiques seules" or "Comparaison indicative des pièces   ·   Niveau 60",muted,12)
 ui.btn(559,646,183,36,S.tab==1 and "Profils et poids" or "Personnage",function() go(S.tab==1 and 2 or 1) end)
 local label=planning and (planner.running and "Arrêter" or "Analyser") or loot and (S.loot.pick and "Comparer" or "Actualiser") or "Chercher des améliorations"
 ui.btn(750,646,260,36,label,function()
  if planning then
   if planner.running then planner.stop() else planner.run() end
  elseif loot then
   if S.loot.pick then S.loot.calculate(S.loot.pick,1) else S.loot.setSource(S.loot.source) end
  else go(8) end
 end,"main")
end
