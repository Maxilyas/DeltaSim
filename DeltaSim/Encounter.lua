-- Boss identities and defenses come from WoWSims. Timings are editable assumptions.
local S,M,D=DeltaSim,DeltaSimProfiles,DeltaSimSources
local X={};S.encounter=X
local max,min=math.max,math.min
-- The client gives no name for a creature that is not there: the demons of WoWSims have theirs in Texts.lua.
for id,b in pairs(D.bosses) do b[1]=S.texts["boss."..id] or b[1] end
local function named(id) return D.bosses[id][1] end
local list={{0,"Cible de raid",180,1,13262},{10184,named(10184),180,1,18423},{259913,named(259913),210,1,12640},
 {265793,named(265793),30,3,11815},{266100,named(266100),45,2,17068},{266079,named(266079),45,3,18646}}
function X.normalize(d)
 local t=d.target
 S.biomes.normalize(t)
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
 -- A preset encounter of WoWSims is in the zone of its first target. "Cible de raid" is nowhere.
 S.biomes.place(t,DeltaSimAreas.bosses[a[1]])
 d.followTarget=false;d.duration=a[3];d.durationVariation=0
 X.normalize(d)
end
function X.select(index)
 X.choose(index)
 local biomes=S.biomes.label(DeltaSimDB.target)
 S.changed(list[index][2].."   ·   durée et nombre de cibles modifiables"..(biomes and "   ·   "..biomes or ""))
end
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
 {ranged and "Critique à distance" or "Esquive de la cible",ranged and p.rangedCrit or dodge},
 {"Critique encore utile",ranged and max(0,100+suppression-p.rangedCrit) or max(0,critCap-(p.crit or 0))},
 {S.class.key=="PALADIN" and "Ratés du Sacré" or "Ratés des sorts",max(0,spell)}}
end
