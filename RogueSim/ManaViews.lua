local S,M=RogueSim,RogueSimProfiles
local D=S.mana
if not D then return end
local models=S.class.builds
local teal,gold,ink,muted,panel="54F2DC","F5CD80","F0F7FF","A5BCD2","0F1B2D"
local petNames={PetNone="Sans familier"}
local pets={"PetNone"}
for id,row in pairs(S.class.families or {}) do
 petNames[id]=row.name;pets[#pets+1]=id
end
table.sort(pets,function(a,b) return petNames[a]<petNames[b] end)
local icons={
 ["Auto Shot"]=75,["Arcane Shot"]=14287,["Aimed Shot"]=20904,["Aimed Shot (R1)"]=19434,["Multi-Shot"]=2643,["Volley"]=14295,
 ["Serpent Sting"]=13555,["Serpent Sting (R4)"]=13551,["Sniper Shot"]=1310786,["Raptor Strike"]=14266,
 ["Mongoose Bite"]=14271,["Strider Kick"]=1317257,["Wing Clip"]=14268,["Immolation Trap"]=14305,
 ["Lacerating Strikes"]=1310536,["Summon Hawk"]=1293527,Hawk=1293527,Bite=17261,Claw=3009,
 ["Holy Strike"]=10333,["Seal of Command"]=20920,["Seal of Righteousness"]=20293,
 ["Judgement of Command"]=20968,["Judgement of Righteousness"]=20286,["Holy Shock"]=20930,
 ["Hammer of Wrath"]=24239,Consecration=20924,Exorcism=10314,Windfury=8512
}
for _,a in pairs(S.class.petSkills or {}) do icons[a.name]=a.id end
local styles={mm=19434,bm=19574,sv=415370,sv_melee=14266,sv_weave=14271,unsealed_wrath=20920,holy_shock=20930}
local function model(o)
 for _,x in ipairs(models) do if x.style==o.style then return x end end
 return models[1]
end
function D.label(o) return model(o).name end
function D.auto(b)
 local x=models[D.detect(b.talents)]
 b.options={style=x.style,pet=x.pet}
end
local oldIcons=S.damageIcons
function S.damageIcons(b)
 local res=oldIcons(b)
 return function(name)
  if name=="Pet Attack" then return {icon="Ability_Hunter_Pet_"..(b.options.pet or "Raptor")} end
  if icons[name] then return {spell=icons[name]} end
  return res(name)
 end
end
local function seal(b)
 if b.options.seal=="righteous" or not b.talents.sealOfCommand then return "Piété",20293 end
 if not b.options.seal and b.talents.unsealedWrath then return "Alternance",20920 end
 return "Commandement",20920
end
function D.cards(ui,b,B,go)
 local o=b.options
 local name,spell=seal(b)
 if D.hunter then
  name=petNames[o.pet] or "Sans familier"
  local pet=S.class.families[o.pet];spell=pet and S.class.petSkills[pet.skills[1]].id or 415370
 end
 ui.txt(548,442,264,25,"CONFIGURATION",muted,13)
 ui.btn(869,441,141,27,"Configurer",function() go(5) end)
 for j,row in ipairs({{"Rotation",model(o).name,styles[o.style]}, {D.hunter and "Familier" or "Sceau",name,spell}}) do
  local x=545+(j-1)*235
  ui.box(x,477,230,78,panel);ui.icon(x+12,496,39,nil,row[3])
  ui.txt(x+62,485,159,23,row[1],muted,13)
  ui.txt(x+62,511,164,28,row[2],teal,14)
  ui.hit(x,477,230,78,function() go(5) end,"Modifier dans Combat",nil,nil,row[3])
 end
end
local function choices(ui,values,selected,y,fn)
 local w=math.floor(444/#values)
 for j,v in ipairs(values) do ui.btn(38+(j-1)*w,y,w-4,33,v[2],function() fn(v[1]);S.changed() end,v[1]==selected,v[3]) end
end
function D.options(ui,b,B)
 local o=b.options
 local function option(key,label,y,spell,positive)
  local on=positive and o[key] or not positive and not o[key]
  ui.check(38,y,440,label,on,function() o[key]=not o[key];S.changed() end,label,nil,spell)
 end
 if D.hunter then
  if S.petSelect then
   ui.title(38,205,296,"FAMILIER DU CHASSEUR")
   ui.btn(364,202,114,29,"Retour",function() S.petSelect=nil end)
   for i,key in ipairs(pets) do
    local x=38+((i-1)%2)*222
    local y=240+math.floor((i-1)/2)*33
    local pet=S.class.families[key]
    local labels={}
    for _,k in ipairs(pet and pet.skills or {}) do labels[#labels+1]=S.class.petSkills[k].name end
    local tip=pet and string.format("%s    ·    %+d %% de dégâts",pet.name,pet.bonus).."\n"..table.concat(labels,"   ·   ") or "Active Loup solitaire si tu as le talent."
    ui.box(x,y,216,30,key==o.pet and "103847" or "182941")
    if pet then ui.icon(x+4,y+3,24,{icon="Ability_Hunter_Pet_"..key}) else ui.icon(x+4,y+3,24,nil,415370) end
    ui.txt(x+35,y,177,30,petNames[key],key==o.pet and teal or ink,14)
    ui.hit(x,y,216,30,function() o.pet=key;S.petSelect=nil;S.changed() end,tip)
   end
   ui.btn(38,578,216,31,"Présence   "..math.floor((o.uptime or 1)*100).." %",function()
    o.uptime=ui.nextValue({1,.90,.75,.50,.25},o.uptime or 1);S.changed()
   end,true,"Part du combat pendant laquelle le familier attaque.")
   ui.check(260,579,216,"Réflexes du cobra",o.cobra,function() o.cobra=not o.cobra;S.changed() end,nil,nil,25076)
   return
  end
  ui.title(38,204,431,"POSITION")
  local current=o.style=="sv_melee" and "melee" or o.style=="sv_weave" and "weave" or "ranged"
  choices(ui,{{"ranged","Distance"},{"weave","Hybride","Alterner tirs et corps à corps."},{"melee","Mêlée"}},current,231,function(key)
   o.style=key=="melee" and "sv_melee" or key=="weave" and "sv_weave" or b.talents.bestialWrath and "bm" or b.talents.loneWolf and "sv" or "mm"
  end)
  ui.title(38,273,420,"FAMILIER")
  ui.btn(38,300,440,33,(petNames[o.pet] or "Sans familier").."    ·    Choisir une famille",function() S.petSelect=true end,true,"19 familles, présence en combat et Réflexes du cobra.")
  option("noSting","Morsure de serpent",344,13555)
  option("noAimed","Visée, avec rang réduit si nécessaire",376,20904)
  option("noArcane","Tir des arcanes",408,14287)
  option("multi","Flèches multiples sur une cible",440,2643,true)
  if b.talents.intimidation and current=="ranged" then option("intimidation","Intimidation du familier",472,19577,true)
  else option("noTrap","Piège d’immolation au corps à corps",472,14305) end
  option("noQuiver","Carquois ou giberne de 15 %",504,nil)
  ui.btn(38,538,216,30,"Projectiles    "..(o.ammo or 17.5).." DPS",function()
   o.ammo=ui.nextValue({17.5,13,7.5,0},o.ammo or 17.5);S.changed()
  end,true,"Bonus de dégâts par seconde des munitions.")
  ui.btn(258,538,220,30,o.noRapid and "Tir rapide désactivé" or "Tir rapide activé",function() o.noRapid=not o.noRapid;S.changed() end,not o.noRapid)
 else
  ui.title(38,206,425,"SCEAU ACTIF")
  choices(ui,{{"auto","Auto"},{"command","Commandement"},{"righteous","Piété"}},o.seal or "auto",236,function(v)
   if v=="auto" then o.seal=nil else o.seal=v end
  end)
  local label,spell=seal(b)
  ui.icon(40,284,38,nil,spell)
  ui.txt(90,282,382,24,label,teal,16)
  ui.txt(90,307,390,25,label=="Alternance" and "3 échos de Commandement, 1 écho de Piété" or "Selon tes talents et le sceau sélectionné",muted,12)
  option("noCrusader","Jugement du Croisé à l’ouverture",350,20308)
  option("noConsecration","Consécration si le mana le permet",387,20924)
  option("noHammer","Marteau de courroux sous 20 %",424,24239)
  if b.talents.holyShock then option("noShock","Horion sacré et Faveur divine",461,20930) end
  ui.txt(38,503,435,26,"Exorcisme sur les démons et morts-vivants.",muted,14)
  ui.txt(38,529,435,26,"Choisis le type de cible dans le panneau de droite.",muted,14)
 end
 ui.btn(38,578,440,32,"Réglages automatiques pour ces talents",function() D.auto(b);S.changed() end)
end
function D.models(ui,b,go)
 ui.box(22,114,570,508,panel);ui.title(38,125,470,"MODÈLES WOWSIMS    /    "..S.class.name:upper())
 ui.txt(38,155,536,24,"Garde tes objets avec Talents, ou charge une tenue complète.",muted,14)
 for i=1,#models,2 do
  local m=models[i]
  local y=194+math.floor(i/2)*67
  ui.box(37,y,540,60,"182941");ui.icon(47,y+12,35,nil,styles[m.style])
  ui.txt(94,y+6,172,26,m.name,ink,14)
  ui.txt(94,y+31,174,21,D.hunter and petNames[m.pet] or "Dégâts du Sacré",muted,12)
  for j,label in ipairs({"Talents","Pré-raid","Phase 1"}) do
   local idx=j==3 and i+1 or i
   if models[idx] and models[idx].style==m.style then
    ui.btn(270+99*(j-1),y+11,94,38,label,function()
     if j==1 then D.choose(b,i);S.changed("Talents et rotation appliqués.");go(3)
     else S.replace(M.preset(idx,true,b.race));go(1) end
    end,j==1)
   end
  end
 end
 ui.txt(38,539,536,32,"Les tenues incluent les buffs de raid, sans consommables.",muted,13)
 ui.btn(38,579,536,31,"Comparer les rotations et talents sur ma fiche",S.builds.compare,true)
end
