-- The planner uses the same pooled widgets and native item tooltips as the character sheet.
local S,M,D=RogueSim,RogueSimProfiles,RogueSimSources
local P,I,J=S.planner,S.insights,S.journal
local fmt=string.format
local panel,slate,bg,ink,muted,teal,gold="0F1B2D","182941","080F1E","F0F7FF","9CB2CA","54F2DC","B3A3FF"
local modes={"Améliorations","Duos","Enchantements","Favoris","Où aller ?","Tenue"}
local function limit(s,n)
 if #s<=n then return s end
 local length=0
 for char in s:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
  if length+#char>n-2 then break end
  length=length+#char
 end
 return s:sub(1,length).."…"
end
local function details(q)
 local v=q.value
 local text={}
 local function line(s) text[#text+1]=s end
 if q.area then
  line("Meilleure pièce simulée   ·   "..q.v.name)
  line("Nombre de gains estimés, sans cumul des remplacements.")
 elseif q.ench then
  line(M.slotNames[q.slot].."   ·   "..q.v.name)
  line(J.enchantName(q.prior).." → "..J.enchantName(q.ench))
  line(J.bonus(q.ench))
 elseif q.other then
  line(q.v.name.."   ·   "..M.slotNames[q.slot])
  line(q.other.name.."   ·   "..M.slotNames[q.second])
  if v and v.solo1 and v.solo2 then line(fmt("Séparément   %+.1f et %+.1f %s",v.solo1,v.solo2,S.unit)) end
 end
 if v and v.base then
  if S.ep then line(fmt("%.1f → %.1f EP   ·   %+.1f EP",v.base,v.score,v.delta))
  else
  line(fmt("%.1f → %.1f DPS   ·   %d combats",v.base,v.dps,v.n))
  line(fmt("Écart   %+.2f ± %.2f DPS à 95 %%",v.delta,v.margin))
  local label,_,uncertain=I.planVerdict(v)
  if not v.note then line(label) end
  if uncertain then line("La marge inclut zéro. Gain ou perte incertains.") end
  end
  if v.note then line("Calcul partiel   ·   "..v.note) end
  for _,s in ipairs(v.details) do line(s) end
  for _,s in ipairs(v.sets) do line(s) end
 elseif q.worn then line("Déjà porté")
 else line(q.error) end
 if q.v.sources then
  for j,src in ipairs(q.v.sources) do
   if j>6 then line("Et "..(#q.v.sources-6).." autres sources");break end
   line(I.label(src))
  end
 end
 return table.concat(text,"\n")
end
local function status(q)
 local val=q.value
 if q.error then return "Indisponible" end
 if q.worn then return "En jeu" end
 local label,kind,uncertain=I.planVerdict(val)
 if kind=="gain" or kind=="loss" then return val.n.." combats" end
 if uncertain and kind=="preview" then return "Écart incertain" end
 return label
end
local function view(ui)
 local box,txt,hit,btn,title,icon,art=ui.box,ui.txt,ui.hit,ui.btn,ui.title,ui.icon,ui.art
 local mode=P.mode
 for n,label in ipairs(modes) do
  local w=S.ep and 199 or 166
  if not S.ep or n<=5 then btn(22+(n-1)*w,113,w-7,34,label,function() P.select(n) end,mode==n) end
 end
 if mode==6 then S.outfit.view(ui);return end
 box(22,157,222,465,panel)
 art("strip",22,157,222,40)
 title(36,165,129,"FILTRES")
 btn(161,164,68,25,"Effacer",function()
  if mode~=2 and S.state then S.state.showUnreleased=nil end
  P.select(mode)
 end,nil,mode==2 and "Réinitialiser les duos" or "Réinitialiser les filtres et revenir au contenu sorti.")
 box(34,204,198,30,slate)
 ui.input(34,204,198,"planner"..mode,P.query,function(value)
  P.query=value:match("^%s*(.-)%s*$");P.run()
 end)
 txt(37,235,194,20,mode==3 and "Enchantement   ·   Entrée" or "Nom, boss ou ID   ·   Entrée",muted,12)
 J.filter(ui,263,"slot")
 if mode~=2 and mode~=3 then
  J.filter(ui,301,"source")
  J.filter(ui,339,"zone")
  J.filter(ui,377,"phase")
  J.filter(ui,415,"availability")
 elseif mode==3 then
  J.filter(ui,301,"phase")
  ui.check(34,344,198,"Toutes les options",P.variants,function() P.variants=not P.variants;P.sort();S.planPage=1 end,"Sinon, seul le meilleur changement de chaque emplacement apparaît.")
  ui.check(34,381,198,"Trier par "..S.unit.." / po",P.efficiency,function() P.efficiency=not P.efficiency;P.sort();S.planPage=1 end,"Prix Auctionator de tous les composants, hors main-d’œuvre. Les coûts inconnus restent en fin de liste.")
  txt(40,417,190,25,"Prix locaux d’Auctionator",muted,12)
 else
  title(36,307,196,"PIÈCES DISPONIBLES")
  txt(37,337,190,26,#S.loot.bags.." dans les sacs",ink,14)
  txt(37,363,190,25,S.loot.bankOpen and #S.loot.bank.." en banque" or "Banque fermée",muted,13)
  if P.focus then
   txt(37,391,188,23,limit(P.focus.name,23),teal,13)
   btn(34,418,198,28,"Retirer la sélection",function() P.select(2) end)
  else
   txt(37,397,190,23,"Inclure un butin depuis",muted,13)
   txt(37,419,190,23,"Sacs & butin → Duos",teal,13)
  end
 end
 if mode==4 then
  ui.check(34,461,198,"Toutes les variantes",P.variants,function() P.variants=not P.variants;P.sort();S.planPage=1 end,"Montre les suffixes et emplacements possibles de chaque favori.")
 else
  ui.check(34,461,198,"Gains uniquement",P.positive,function() P.positive=not P.positive;P.sort();S.planPage=1 end,"Masque les écarts nuls et les pertes. Les estimations restent signalées.")
 end
 if mode~=3 and mode~=4 then
  ui.check(34,498,198,"Recherche complète",P.deep,function() P.deep=not P.deep;P.run() end,"Inclut toutes les variantes compatibles du filtre. Une recherche large peut prendre plusieurs minutes. Filtre d’abord les objets.")
 end
 box(35,545,195,1,"293E59")
 txt(37,555,192,23,"Référence   ·   porté en jeu",teal,13)
 txt(37,581,192,22,mode==3 and "Une modification à la fois" or "À enchantement égal",muted,12)
 box(255,157,755,465,panel)
 if P.picker then J.picker(ui);return end
 art("meter",255,157,755,59)
 local headline=({"Pièces à comparer","Combinaisons de deux pièces","Enchantements offensifs","Ma liste de favoris","Instances à cibler"})[mode]
 if mode==1 and P.previousZone then
  btn(269,164,109,30,"<  Où aller ?",J.back,true)
  txt(390,162,335,30,I.zone(P.zone) or headline,ink,17)
 else txt(271,162,410,28,headline,ink,18) end
 local stamp=P.running and (P.done.." / "..P.total) or (#P.rows.." résultat"..(#P.rows>1 and "s" or ""))
 txt(729,163,262,26,stamp,teal,15,"RIGHT")
 local subtitle=mode==3 and "Prix des composants hors main-d’œuvre. Survole une ligne pour le détail." or mode==4 and "Ajoute une étoile sur une pièce pour la suivre ici et dans ses infobulles." or mode==5 and "Clique sur une instance pour voir son butin ou sur le DPS pour affiner." or mode==2 and "Survole un duo pour comparer le gain des deux pièces prises séparément." or "Clique sur un écart de DPS pour le vérifier sur 1 000 combats."
 if S.ep then subtitle=mode==5 and "Clique sur une instance pour voir son butin." or "Profil "..S.ep.profile().name.."   ·   Survole une pièce pour comprendre son score." end
 if mode==4 and P.phase~=0 then
  local hidden=0
  for id in pairs(S.state and S.state.wishes or {}) do
   if not P.fitsPhase(RogueSimCatalog.items[id]) then hidden=hidden+1 end
  end
  if hidden>0 then
   subtitle=hidden..(hidden==1 and " favori masqué" or " favoris masqués").." par la phase. Affiche « Tout le contenu » pour voir la liste complète."
  end
 end
 if mode==3 then
  txt(278,190,175,21,"ÉQUIPÉ",muted,11)
  txt(479,190,191,21,"PROPOSITION",teal,11)
  txt(686,190,91,21,"COÛT",muted,11,"CENTER")
  txt(780,190,119,21,"ÉCART EN "..S.unit,muted,11,"RIGHT")
 else txt(271,189,720,22,subtitle,muted,13) end
 local pageSize=mode==3 and 5 or 6
 local first=ui.pages("planPage",#P.rows,pageSize,272,583,719)
 if #P.rows==0 then
  art("mark",604,291,54,49)
  local empty=mode==4 and "Aucun favori pour ces filtres" or mode==2 and "Aucun duo disponible" or "Aucun résultat"
  txt(280,354,703,33,P.running and "Analyse en cours…" or empty,ink,18,"CENTER")
  if not P.running and mode~=2 and P.phase~=0 then
   btn(496,445,270,34,"Inclure tout le contenu",function() J.select("phase",0) end,nil,"Inclut aussi les phases non confirmées. Choix mémorisé par personnage.")
  end
  txt(280,398,703,25,P.running and P.message or mode==4 and "Utilise /rsim favori suivi d’un lien d’objet." or P.message or "Ajuste les filtres et lance l’analyse.",muted,14,"CENTER")
 end
 for j=1,pageSize do
  local q=P.rows[first+j]
  if q and q.area then J.area(ui,q,j,details(q))
  elseif q and q.ench then J.enchant(ui,q,j,details(q))
  elseif q then
   local y=219+(j-1)*60
   local val=q.value
   local main,sub=q.v.name,""
   local tag=M.slotNames[q.slot]
   if q.other then main=q.v.name;sub="+ "..q.other.name;tag=q.tag
   else
    sub=I.label(q.v.sources[1])
    if q.v.owned then sub="Possédé   ·   "..sub end
   end
   box(266,y,733,55,j%2==1 and slate or "152439")
   local amount,color=S.deltaDisplay(val and val.delta or 0)
   if q.worn or q.error then color=muted end
   box(266,y,3,55,color)
   icon(278,y+9,37,q.v)
   local x=325
   if q.other then icon(307,y+20,28,q.other);x=344 end
   txt(x,y+3,614-x,24,limit(main,36),ui.qcolor[q.v.info.q] or ink,14)
   txt(x,y+27,(q.other and 615 or 647)-x,24,limit(sub,q.other and 37 or 46),muted,12)
   txt(617,y+3,94,24,tag,muted,12,"CENTER")
   if q.other then
    local short={"Tête","Cou","Épa.","","Torse","Taille","Jam.","Pieds","Poig.","Mains","A1","A2","B1","B2","Dos","MD","MG","Dist."}
    txt(627,y+27,80,22,(short[q.slot] or q.slot).." + "..(short[q.second] or q.second),muted,11,"CENTER")
   end
   local tip=details(q)
   local region=hit(270,y,441,55,nil,main.."\n"..tip,q.v.id)
   region.nativeTip=tip;region.link=q.v.link
   if q.other then
    local second=hit(304,y+18,33,32,nil,q.other.name.."\n"..tip,q.other.id)
    second.link=q.other.link;second.nativeTip=tip
   end
   local accuracy=val and val.n>0 and fmt("± %.1f   ·   %s",val.margin,status(q)) or (q.worn and "" or status(q))
   txt(711,y+3,148,25,q.worn and "Porté" or q.error and "—" or amount.." "..S.unit,color,16,"RIGHT")
   txt(691,y+28,168,21,accuracy,val and (val.note or val.margin>=math.abs(val.delta) and val.margin>0) and gold or muted,12,"RIGHT")
   if S.ep and val then hit(712,y,151,55,nil,tip)
   elseif not q.worn and val then
    hit(712,y,151,55,function() P.run(q.best or q) end,"Vérifier sur 1 000 combats\n"..tip)
   end
   local on=I.has(q.v.id)
   art(on and "pinned" or "star",874,y+18,19,19,on and "FFD47C" or muted)
   hit(865,y+8,37,37,function() I.toggle(q.v.id) end,(on and "Retirer des favoris" or "Ajouter aux favoris").."\n"..q.v.name)
   if not q.worn and not q.error then
    btn(905,y+12,84,31,"Essayer",function() P.try(q) end,nil,"Applique cette sélection à ta fiche. Ton équipement en jeu reste inchangé.")
   end
  end
 end
end
S.guideView=view
