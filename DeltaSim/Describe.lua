-- The statistics of an object and the bonuses of its set, in words. Shared by every window.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local fmt,max=string.format,math.max
local W={}
S.describe=W
local statLabels={holy="dégâts du Sacré",rap="PA à distance",pierce="pén. des sorts",mp5="mana / 5 s",spi="Esprit",str="Force",agi="Agilité",ap="PA",cr="score de critique",hr="score de toucher",er="score d’expertise",haste="score de hâte",arp="pén. d’armure",crit="% critique",hit="% toucher",phys="dégâts",sta="Endurance",sp="dégâts des sorts",speed="% hâte",hp="PV",int="Intelligence",sc="% critique des sorts",sh="% toucher des sorts"}
-- For a class that has roles: every statistic, in the words and the order of its comparisons.
local function said(stats)
 local l={}
 for _,word in ipairs(S.roles.now.order) do
  local v=stats[word]
  if v and v~=0 then l[#l+1]=(fmt("%.1f",v):gsub("%.0$",""):gsub("%.",",")).." "..S.text("fact."..word) end
 end
 return l
end
function W.item(i)
 if S.roles.now then
  local l=said(i.stats or {})
  if i.low then table.insert(l,1,fmt("%d–%d / %.1f s",i.low,i.high,i.speed)) end
  if i.flat then l[#l+1]="+"..i.flat.." "..S.text("role.weapon") end
  if i.effects or i.proc then l[#l+1]=S.text("limit.effect") end
  return table.concat(l,"   ")
 end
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
-- What a set gives is only known to an engine. The others say at how many pieces it gives something.
if not S.engine then setText={} end
for sid in pairs(db.setNames) do
 local tiers=setText[sid] or {}
 setText[sid]=tiers
 for n,stats in pairs(db.sets[sid] or {}) do
  tiers[n]=tiers[n] or (stats.hit and stats.hit==stats.sh and stats.hit.." % de toucher" or W.item({stats=stats}))
 end
 for _,n in ipairs(not S.engine and db.setSteps[sid] or {}) do tiers[n]=S.text("sets.bonus",n) end
 local model=not S.mana and S.engine and DeltaSimItems.sets[sid]
 if model then
  for n,bonus in pairs(model.bonuses) do
   local proc=bonus.procs and bonus.procs[1]
   if proc then tiers[n]=tiers[n] or proc.label end
  end
 end
end
function W.sets(counts,id)
 if S.ep and S.engine then return "" end
 local sid=db.items[id] and db.items[id].set
 if not sid then return "" end
 local count=counts[sid] or 0
 local lines={S.engine and fmt("Simulation   ·   %s   ·   %d pièce%s",S.names.set(sid),count,count==1 and "" or "s") or S.text(count>1 and "sets.counts" or "sets.count",S.names.set(sid),count)}
 for n=1,9 do
  local label=setText[sid][n]
  if label then
   local state=count>=n and "|cff00ff00Actif" or "|cff9cb2caInactif"
   lines[#lines+1]=S.engine and state.."   ·   "..n.." p.   "..label.."|r" or (count>=n and "|cff00ff00" or "|cff9cb2ca")..label.."|r"
  end
 end
 if #lines==1 and S.engine then lines[2]=S.ep and "Bonus d’ensemble exclus du score EP." or "|cff9cb2caAucun bonus d’ensemble simulé.|r" end
 return "\n"..table.concat(lines,"\n")
end
function S.setChanges(before,after,oldID,newID)
 local old=db.items[oldID] and db.items[oldID].set
 local new=db.items[newID] and db.items[newID].set
 if old==new then return end
 local changes={}
 if not S.engine then
  -- Each number of pieces crossed, on the way up or down.
  for _,sid in ipairs({old or false,new or false}) do
   local a,b=before[sid] or 0,after[sid] or 0
   for _,n in ipairs(sid and db.setSteps[sid] or {}) do
    if (a>=n)~=(b>=n) then changes[#changes+1]=(b>=n and "|cff00ff00" or "|cffff3333")..S.text(b>=n and "sets.won" or "sets.lost",S.names.set(sid),n).."|r" end
   end
  end
  return changes[1] and changes or nil
 end
 local function change(sid,gain)
  if not sid then return end
  local a,b=before[sid] or 0,after[sid] or 0
  local n=max(a,b)
  local label=setText[sid][n]
  if not label or a==b then return end
  local name=S.names.set(sid):gsub(" Armor$","")
  if sid==1676 and n==4 or sid==184 and n==5 then label="Regain d’énergie"
  elseif #label>26 then label="Bonus "..n.." pièces" end
  local state=gain and "|cff00ff00Actif" or "|cffff3333Perdu"
  changes[#changes+1]=fmt("%s   ·   %s %d → %d   ·   %s|r",state,name,a,b,label)
 end
 change(old,false);change(new,true)
 if #changes>0 then return changes end
end
-- What a piece would change in the sets of a sheet.
function W.preview(gear,sets,slot,id)
 local old=gear[slot]
 if not (db.items[id] and db.items[id].set or db.items[old] and db.items[old].set) then return "" end
 local ok,why=M.canEquip(gear,slot,id)
 if not ok then return "\n"..why end
 local after=M.setCounts(gear,slot,id)
 local changes=S.setChanges(sets,after,old,id)
 local note=W.sets(after,id)
 local lost=db.items[old] and db.items[old].set
 if changes and lost and setText[lost][sets[lost]] then
  note=note.."\n"..changes[1]
 end
 return note
end
W.name=S.names.of
-- What a random suffix gives on this piece: its points depend on the piece.
function W.suffix(i,s)
 if not i or not s then return "" end
 local stats={}
 for k,v in pairs(s.stats or {}) do stats[k]=math.floor(v*(i.points or 0)/10000+.5) end
 for k,v in pairs(s.extra or {}) do stats[k]=(stats[k] or 0)+v end
 return W.item({stats=stats})
end
local ranks={"I","II","III","IV","V","VI"}
local vials={IP={6947,6949,6950,8926,8927,8928},DP={2892,2893,8984,8985,20844},TX={5654}}
local kinds={IP="Poison instantané",DP="Poison mortel",TX="Toxine instantanée"}
function W.poison(p) return p and {id=(vials[p.kind] or {})[p.rank],name=kinds[p.kind].." "..(ranks[p.rank] or p.rank)} end
W.poisons={}
for _,q in ipairs({{"IP",6},{"DP",5},{"DP",4},{"IP",5},{"IP",4},{"IP",3},{"IP",2},{"IP",1},{"DP",3},{"DP",2},{"DP",1},{"TX",1}}) do
 local one=W.poison({kind=q[1],rank=q[2]})
 W.poisons[#W.poisons+1]={kind=q[1],rank=q[2],id=one.id,name=one.name}
end
-- Raid and camp buffs: their names, what they do when no number says it, and a spell for the icon.
W.buffs={
 {"markOfTheWild","Marque du fauve"},{"greaterBlessingOfKings","Bénédiction des rois"},{"greaterBlessingOfMight","Bénédiction de puissance"},
 {"battleShout","Cri de guerre"},{"leaderOfThePack","Chef de la meute"},{"moonkinAura","Aura de sélénien"},
 {"strengthOfEarthTotem","Totem de force de la terre"},{"graceOfAirTotem","Totem de grâce aérienne"},{"windfuryTotem","Totem Furie-des-vents"},
 {"powerWordFortitude","Mot de pouvoir : Robustesse"},{"furiousHowl","Hurlement furieux"},{"atieshMage","Atiesh (mage)"},
 {"campChair","Camp · Chaise"},{"campLodestone","Camp · Magnétite"},{"campFishBowl","Camp · Aquarium"},
 {"campSharpeningWheel","Camp · Meule"},{"campEnchantedLute","Camp · Luth enchanté"},{"darkInspiration","Sombre inspiration"}
}
W.buffTips={windfuryTotem="Attaque supplémentaire",flametongueTotem="Dégâts de feu sur les coups blancs de la main droite",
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
 atieshWarlock="Atiesh (démoniste)",atieshPriest="Atiesh (prêtre)",atieshDruid="Atiesh (druide)",headmastersCharge="Charge du directeur",
 powerInfusions="Infusion de puissance",prayerOfSpirit="Prière d’esprit",retributionAura="Aura de vindicte",
 shadowProtection="Protection contre l’ombre",stoneskinTotem="Totem de peau de pierre",thorns="Épines",trueshotAura="Aura de précision"}
local listed,extras={},{}
for _,v in ipairs(W.buffs) do listed[v[1]]=true end
for k in pairs(db.buffs) do if not listed[k] then extras[#extras+1]=k end end
table.sort(extras,function(x,y)
 local function weight(k) return (W.buffTips[k] or k:find("2$")) and 1 or next(db.buffs[k]) and 2 or 3 end
 if weight(x)~=weight(y) then return weight(x)<weight(y) end
 return x<y
end)
for _,k in ipairs(extras) do
 local label=k:gsub("(%u)"," %1"):gsub("^%l",string.upper)
 W.buffs[#W.buffs+1]={k,extraNames[k] or label}
end
W.buffIcons={markOfTheWild=1126,greaterBlessingOfKings=25898,greaterBlessingOfMight=25782,battleShout=6673,leaderOfThePack=17007,moonkinAura=24907,strengthOfEarthTotem=8075,graceOfAirTotem=8835,windfuryTotem=8512,powerWordFortitude=1243,furiousHowl=24604,arcaneIntellect=1459,flametongueTotem=8227,bloodPact=6307,devotionAura=465,
 battleShout2=6673,graceOfAirTotem2=8835,greaterBlessingOfMight2=25782,strengthOfEarthTotem2=8075,retributionAura=7294,greaterBlessingOfSalvation=25895,greaterBlessingOfLight=25890,
 atieshMage=28142,atieshWarlock=28143,atieshPriest=28144,atieshDruid=28145,darkInspiration=1326168,admiralsHat=12022,aspectOfTheWild=20190,
 campChair=1307229,campLodestone=1307254,campFishBowl=1307245,campSharpeningWheel=1307392,campEnchantedLute=1307234,campFirstAidKit=1307244,campIncenseCandle=1307251,campFactionBanner=1307239,campManaWell=1307259,
 concentrationAura=19746,fireResistanceAura=19900,fireResistanceTotem=10538,frostResistanceAura=19898,frostResistanceTotem=10479,shadowResistanceAura=19896,natureResistanceTotem=10601,shadowProtection=10958,
 greaterBlessingOfWisdom=25894,innervates=29166,manaSpringTotem=10497,manaTideTotems=1325256,powerInfusions=10060,prayerOfSpirit=27681,stoneskinTotem=10408,thorns=9910,trueshotAura=20906}
-- A buff that comes from an item shows that item.
W.buffItems={headmastersCharge=13937}
-- What a consumable does in the simulation. Nil when nothing of it is simulated.
local uses={[12217]="Souffle de feu",[250951]="Nuage toxique",[8956]="Feu toutes les 3 s",[12450]="3 % de hâte pendant 20 s",[7676]="+100 énergie"}
function W.consume(id,i)
 local mana=S.mana and S.mana.potions[id]
 if mana then return mana[1].."–"..mana[2].." mana" end
 if uses[id] and not (S.mana and id==7676) then return uses[id] end
 if i.zone then return "Bonus selon la zone" end
 local text=W.item(i)
 if i.mobs and text=="" then return "Bonus selon la cible" end
 return text~="" and text or nil
end
-- An enchant: its short name, then what it gives.
local function value(n) return (fmt("%.2f",n):gsub("0+$",""):gsub("%.$",""):gsub("%.",",")) end
function W.enchant(e)
 if not e then return "Aucun" end
 if e.name:find("Amalgamation") then return "Amalgame arcanique" end
 -- The client names an armor kit by its item and the work of an enchanter by its spell:
 -- "Enchant Weapon - Crusader" in English, "Ench. d’arme (Croisé)" in French.
 if e.product then S.names.ask(e.product);return S.names.item(e.product) or (e.name:gsub("^Enchant .- %- ","")) end
 local name=(S.names.spell(e.apply) or e.name):gsub("^Enchant .- %- ","")
 return name:match("%((.+)%)%s*$") or name
end
local special={[1900]="+100 Force · 15 s",[803]="Dégâts de feu",[7940]="+120 Force · 20 s · taux inconnu",[7942]="Bonus temporaire aux sorts",[7210]="Contre les mécaniques"}
function W.bonus(e)
 if not e then return "Sans enchantement" end
 local s=e.stats or {}
 if S.roles.now then
  local l=said(s)
  for j,text in ipairs(l) do l[j]=(text:find("^%-") and "" or "+")..text end
  if e.flat then table.insert(l,1,"+"..e.flat.." "..S.text("role.weapon")) end
  return l[1] and table.concat(l,"   ") or S.text("limit.effect")
 end
 local l={}
 if e.flat then l[#l+1]="+"..e.flat.." dégâts de l’arme" end
 for _,pair in ipairs({{"agi","Agilité"},{"rap","PA à distance"},{"holy","dégâts du Sacré"},{"str","Force"},{"ap","PA"},{"hit","% toucher"},{"crit","% critique"},{"hr","score de toucher"},{"cr","score de critique"},{"haste","score de hâte"},{"er","score d’expertise"},{"sp","dégâts des sorts"},{"sta","Endurance"},{"int","Intelligence"},{"hp","PV"}}) do
  local n=s[pair[1]]
  if n and n~=0 then l[#l+1]=(n>0 and "+" or "")..value(n).." "..pair[2] end
 end
 if #l>0 then return table.concat(l,"   ") end
 return special[e.id] or DeltaSimEffectInfo.enchTips[e.id] or (e.proc and "Effet aléatoire" or "Voir l’enchantement")
end
