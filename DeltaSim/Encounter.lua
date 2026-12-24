-- Boss identities and defenses come from WoWSims. Timings are editable assumptions.
local S,M,D=DeltaSim,DeltaSimProfiles,DeltaSimSources
local T=S.text
local X={};S.encounter=X
local max,min=math.max,math.min
local list={{0,"",180,1,13262},{10184,"",180,1,18423},{259913,"",210,1,12640},{265793,"",30,3,11815},{266100,"",45,2,17068},{266079,"",45,3,18646}}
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
-- The client gives no name for a creature that is not there: the demons of WoWSims have theirs in Texts.lua.
S.language.follow(function()
 for id,b in pairs(D.bosses) do b[1]=S.texts["boss."..id] or b[1] end
 for _,q in ipairs(list) do q[2]=q[1]==0 and T("encounter.raid") or D.bosses[q[1]][1] end
end)
function X.choose(index)
 local d=DeltaSimDB;local t=d.target
 local a=list[index];local boss=D.bosses[a[1]]
 t.boss=boss and a[1] or nil
 t.level=boss and boss[2] or 63;t.mob=boss and boss[3] or nil;t.armor=boss and boss[4] or 3731
 t.family=nil;t.addStart=nil;t.addEnd=nil;t.pauseAt=nil;t.pauseLen=nil;t.front=nil;t.count=a[4]
 -- A preset encounter of WoWSims is in the zone of its first target. The first one is nowhere.
 S.biomes.place(t,DeltaSimAreas.bosses[a[1]])
 d.followTarget=false;d.duration=a[3];d.durationVariation=0
 X.normalize(d)
end
function X.select(index)
 X.choose(index)
 local biomes=S.biomes.label(DeltaSimDB.target)
 S.changed(list[index][2].."   ·   "..T("encounter.open")..(biomes and "   ·   "..biomes or ""))
end
function X.label(t)
 local boss=D.bosses[t.boss]
 local n=t.count or 1
 return (boss and boss[1] or T("review.fight")).."   ·   "..T(n>1 and "context.targets" or "encounter.target",n)..(t.pauseLen and "   ·   "..T("encounter.pause",t.pauseLen) or "")
end
-- Current white attack table. These are ceilings before temporary effects.
function X.caps(p)
 if S.mana and S.mana.caps then return S.mana.caps(p) end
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
 -- In front of him it also parries, and what it blocks is no critical strike: expertise takes both the dodges and the parries away.
 local front=a.front and not ranged and S.context.strikes()
 local parry=front and max(0,5+5*diff*(diff>2 and .6 or .1)-(p.expertise or 0)) or 0
 local critCap=100-white-dodge-parry-(front and max(0,min(5,5+.1*gap)) or 0)-(10+10*diff)+suppression
 local spell=(diff==3 and 17 or 4+diff)-(p.spellHit or 0)
 if S.class.key=="PALADIN" then spell=spell-4*(p.talents.divinePrecision or 0)-(p.stats.holyHit or 0) end
 -- white: with a weapon in each hand, the automatic blows go on missing long after the techniques stopped.
 return {{T(ranged and "caps.shots" or "caps.techniques"),max(0,miss-hit)},
 {T(ranged and "caps.rangedCrit" or front and "caps.avoid" or "caps.dodge"),ranged and p.rangedCrit or dodge+parry},
 {T("caps.room"),ranged and max(0,100+suppression-p.rangedCrit) or max(0,critCap-(p.crit or 0)-(p.stanceCrit or 0))},
 {T(S.class.key=="PALADIN" and "caps.holy" or "caps.spells"),max(0,spell)},white=p.oh and not ranged and white>.05 and white or nil}
end
