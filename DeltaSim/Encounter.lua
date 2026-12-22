-- Boss identities and defenses come from WoWSims. Timings are editable assumptions.
local S,M,D=DeltaSim,DeltaSimProfiles,DeltaSimSources
local X={};S.encounter=X
local fmt,max,min=string.format,math.max,math.min
local teal,ink,muted,gold="54F2DC","F0F7FF","9CB2CA","B3A3FF"
local list={{0,"Cible de raid",180,1,13262},{10184,"Onyxia",180,1,18423},{259913,"Umbrinoth",210,1,12640},
 {265793,"Fel Imp",30,3,11815},{266100,"Enraged Felguard",45,2,17068},{266079,"Felhunter",45,3,18646}}
function X.normalize(d)
 local t=d.target
 local function clamp(v,lo,hi) return max(lo,min(hi,math.floor(tonumber(v) or lo))) end
 t.count=clamp(t.count,1,8)
 if t.count==1 then t.count=nil;t.addStart=nil;t.addEnd=nil
 else
  t.addStart=clamp(t.addStart,0,d.duration-1)
  t.addEnd=t.addEnd and clamp(t.addEnd,t.addStart+1,d.duration) or nil
 end
 t.pauseLen=clamp(t.pauseLen,0,d.duration-1)
 if t.pauseLen==0 then t.pauseAt=nil;t.pauseLen=nil
 else t.pauseAt=clamp(t.pauseAt,0,d.duration-t.pauseLen) end
end
X.presets=list
function X.choose(index)
 local d=DeltaSimDB;local t=d.target
 local a=list[index];local boss=D.bosses[a[1]]
 t.boss=boss and a[1] or nil
 t.level=boss and boss[2] or 63;t.mob=boss and boss[3] or nil;t.armor=boss and boss[4] or 3731
 t.family=nil;t.addStart=nil;t.addEnd=nil;t.pauseAt=nil;t.pauseLen=nil;t.count=a[4]
 d.followTarget=false;d.duration=a[3];d.durationVariation=0
 X.normalize(d)
end
function X.select(index) X.choose(index);S.changed(list[index][2].."   ·   durée et nombre de cibles modifiables") end
function X.label(t)
 local boss=D.bosses[t.boss]
 local n=t.count or 1
 return (boss and boss[1] or "Combat").."   ·   "..n..(n>1 and " cibles" or " cible")..(t.pauseLen and "   ·   pause "..t.pauseLen.." s" or "")
end
-- Current white attack table. These are ceilings before temporary effects.
function X.caps(p)
 local a=p.target
 local diff=max(0,min(3,(a.level or 63)-60))
 local ranged=S.mana and S.mana.hunter and p.options.style~="sv_melee" and p.bow
 local w=ranged or p.mh
 local gap=5*diff-(w and w.skill or 0)
 local miss=5+gap*(gap>10 and .2 or .1)
 local dodge=max(0,5+.1*gap-(p.expertise or 0))
 local hit=ranged and p.rangedHit or p.hit or 0
 local dual=p.oh and 19 or 0
 local suppression=diff+(diff==3 and 1.8 or 0)
 local white=max(0,miss+dual-hit)
 local critCap=100-white-dodge-(10+10*diff)+suppression
 local spell=(diff==3 and 17 or 4+diff)-(p.spellHit or 0)
 if S.class.key=="PALADIN" then spell=spell-4*(p.talents.divinePrecision or 0)-(p.stats.holyHit or 0) end
 return {{ranged and "Ratés des tirs" or "Ratés des techniques",max(0,miss-hit)},
 {ranged and "Critique distance" or "Esquive de la cible",ranged and p.rangedCrit or dodge},
 {ranged and "Marge critique tirs" or "Marge critique blanc",ranged and max(0,100+suppression-p.rangedCrit) or max(0,critCap-(p.crit or 0))},
 {S.class.key=="PALADIN" and "Ratés du Sacré" or "Ratés des sorts",max(0,spell)}}
end
function X.view(u,b,p)
 local d=DeltaSimDB;local t=d.target
 local txt,box,btn=u.txt,u.box,u.btn
 box(22,155,475,468,"0F1B2D");box(508,155,502,468,"0F1B2D")
 u.art("school1",22,155,475,43);u.art("school2",508,155,502,43)
 u.title(39,165,406,"PROFILS   /   MODÈLES DE COMBAT")
 u.title(525,165,451,"CIBLES ET DÉPLACEMENT")
 for j,a in ipairs(list) do
  local x,y=36+221*((j-1)%2),210+64*math.floor((j-1)/2)
  local z=D.bosses[a[1]]
  local active=(t.boss or 0)==a[1]
  box(x,y,214,56,active and "103847" or "182941")
  u.art("vista"..(j-1),x+2,y+2,49,52)
  txt(x+59,y+4,151,23,a[2],active and teal or ink,14)
  txt(x+59,y+27,153,22,"Niv. "..(z and z[2] or 63).."   ·   "..a[3].." s",muted,12)
  u.hit(x,y,214,56,function() X.select(j) end,"Niveau, famille et armure de référence. Durée et nombre de cibles proposés par DeltaSim.")
 end
 u.title(39,411,420,"TABLE D’ATTAQUE   /   % RESTANT")
 for j,v in ipairs(X.caps(p)) do
  local y=443+(j-1)*34
  txt(40,y,310,28,v[1],ink,14);txt(342,y,130,28,fmt("%.2f %%",v[2]),teal,14,"RIGHT")
 end
 txt(39,583,446,26,"Estimation de dos, sans effets temporaires.",muted,12)
 for n=1,8 do btn(525+(n-1)*59,213,53,35,tostring(n),function() t.count=n;X.normalize(d);S.changed() end,(t.count or 1)==n) end
 local function field(x,y,k,label,v)
  txt(x,y,145,30,label,ink,13)
  u.input(x+139,y,83,"encounter_"..k,v,function(q)
   local num=tonumber(q)
   if not num or num<0 or num>d.duration then S.message="Valeur entre 0 et "..d.duration.." s.";return end
   t[k]=num
   if k=="addEnd" and num==d.duration then t[k]=nil end
   X.normalize(d);S.changed()
  end)
 end
 if t.count then
  field(525,266,"addStart","Arrivée des renforts",t.addStart or 0)
  field(762,266,"addEnd","Départ",t.addEnd or d.duration)
 else txt(526,266,451,30,"Choisis 2 à 8 cibles pour ajouter des renforts.",muted,13) end
 field(525,308,"pauseLen","Pause de frappe",t.pauseLen or 0)
 if t.pauseLen then field(762,308,"pauseAt","Début de pause",t.pauseAt) end
 local function pos(sec)return math.floor(462*sec/d.duration) end
 local x,y=526,372
 box(x,y,462,9,"2C465F");box(x,y,462,4,teal)
 if t.count then box(x+pos(t.addStart),y+11,max(1,pos(t.addEnd or d.duration)-pos(t.addStart)),6,gold) end
 if t.pauseLen then box(x+pos(t.pauseAt),y,max(1,pos(t.pauseAt+t.pauseLen)-pos(t.pauseAt)),10,"FF948B") end
 txt(x,394,270,24,"0 s     ·     Renforts en violet",muted,12)
 txt(801,394,186,24,d.duration.." s",teal,13,"RIGHT")
 txt(526,426,464,22,"La pause suspend les attaques directes du personnage.",ink,13)
 txt(526,449,464,22,"Les effets périodiques et le familier continuent.",muted,13)
 txt(526,476,464,22,"Même armure et mêmes affaiblissements sur chaque cible.",muted,13)
 if S.class.key=="HUNTER" then
  u.check(526,515,224,"Flèches multiples",not b.options.noMulti,function() b.options.noMulti=not b.options.noMulti;S.changed() end,"À partir de deux cibles, jusqu’à trois.")
  u.check(757,515,230,"Salve",not b.options.noVolley,function() b.options.noVolley=not b.options.noVolley;S.changed() end,"À distance, sur quatre cibles ou plus.")
 else
  txt(526,515,461,30,S.class.key=="ROGUE" and "Déluge de lames réplique les coups sur une autre cible." or "Consécration accorde son bonus aux quatre premières cibles.",teal,13)
 end
 btn(526,566,461,36,"Revenir aux réglages de rotation",function() S.arena=nil end,true)
end
