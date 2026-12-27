-- The Paladin who heals, at level 60: the numbers of his heals and the way he casts them. What every healer shares is in Healers.lua, the
-- clock in CasterEngine.lua. When he strikes he has another engine (PaladinCombat.lua, Stage.lua). The numbers are those of WoWSims Forever
-- a04b1478e8bd6305b8d318d51195fcb369f7fe2c (MIT); tests/heals.py compares them with the spell rows of that revision, and
-- tests/heal_paladin.py the fights with its own. docs/VOLEUR-CHASSEUR-PALADIN.md
local class=DeltaSimClasses and DeltaSimClasses.active
if not class or class.key~="PALADIN" or not class.combat or not class.combat.healer then return end
local D,X=class.combat,DeltaSimCasters
local H,V=D.healer,D.V
local min,max,floor=math.min,math.max,math.floor
-- This engine only heals: its side is in place for good, and Stage.lua keeps it so.
D.turn(true);D.turn=nil
local C={auras={}}
X.class=C
C.spells={divineFavor={id=20216,name="Divine Favor",school="holy",share=4,cd=120}}
-- The same layout as in PriestHeal.lua. oath: what Oath of Light adds to this heal on the ally who bears it, before what multiplies it and
-- without a roll (EV-0267 of the reference). The fifth rank of Flash of Light has all of it, for less mana than the last one. The heal of Light's Vigil is another
-- spell, that a Holy Shock sets off.
C.heals={
holyLight={id=10329,name="Holy Light",school="holy",base=1217,gain=26,spread=.1078208,coef=.714,cost=580,cast=2.5,gcd=1.5,oath=600},
holyLightBook={id=25292,name="Holy Light",school="holy",base=1580,spread=.1071429,coef=.714,cost=660,cast=2.5,gcd=1.5,oath=600},
flashOfLight={id=19943,name="Flash of Light",school="holy",base=303,gain=5.2,spread=.1101928,coef=.429,cost=140,cast=1.5,gcd=1.5,oath=350},
flashOfLightFive={id=19942,name="Flash of Light (R5)",school="holy",base=223,gain=11,spread=.1130742,coef=.429,cost=115,cast=1.5,gcd=1.5,oath=350},
holyShock={id=20930,heal=25903,name="Holy Shock",school="holy",base=768,spread=.07894737,coef=.429,cost=325,gcd=1.5,cd=10,category=892,oath=600},
lightsVigil={id=1311595,name="Light's Vigil",school="holy",cost=1070,cast=1.5,gcd=1.5,cd=6,category=2576,dur=30},
lightsVigilHeal={id=1311596,name="Light's Vigil",school="holy",base=704,spread=.05621302,coef=.143},
}
local talents={direct={healingLight=1},bonus={holyPower=1}}
for _,key in ipairs({"holyLight","holyLightBook","flashOfLight","flashOfLightFive"}) do C.heals[key].talents=talents end
C.heals.holyShock.talents={direct=talents.direct,bonus=talents.bonus,cost={benediction=1}}
C.heals.lightsVigilHeal.talents={bonus=talents.bonus}
C.talents={benediction={{-2,-4,-6,-8,-10}},boundlessLight={{15,30}},conviction={{2,4,6}},divineIntellect={{2,4,6,8,10}},healingLight={{4,8,12}},holyPower={{10,20,30,40,50}},
 illumination={{20,40,60,80,100},{70,70,70,70,70}},infusionOfLight={{-500,-1000}},reverence={{15,30}}}
D.books={bookHolyLight=25292}

-- ---- his pieces. Read by number in the fight: three librams, gloves for Flash of Light, boots that make every spell cheaper.
local LIBRAM={light=23006,alacrity=228175,economy=272436,infusion=279248}
local GLOVES={[273329]=true,[273363]=true,[274250]=true,[274256]=true}
local BOOTS=278238
X.uses[19343]={spell=23733,dur=20,cd=300,category=1141,categoryCd=20,stats={cast=33}}
X.uses[19952]={spell=24498,dur=15,cd=180,category=1141,categoryCd=20,stats={sc=10}}
X.uses[20512]={spell=24865,cd=300,mana={319,361},areas={[6]={times=2},[7]={times=2}}}
-- Lightforge and Soulforge: healing power, once a minute on average for who casts.
local wrath={id=450625,on="cast",ppm=1,every=true,kind="buff",spell=27499,stats={heal=65},dur=10}
X.bonuses[188],X.bonuses[1673]={[5]=wrath},{[4]=wrath}
X.bonuses[187]={[5]={id=450626,on="cast",ppm=1,every=true,kind="buff",spell=27775,stats={heal=65},dur=10}}
X.bonuses[185]={[5]={id=450608,on="cast",ppm=1,every=true,kind="mana",spell=27782,mana={200,200}}}
-- Holy Power of Redemption, whose spell says neither what it gives nor for how long, and the Furbolgs, that the reference never saw answer to a heal.
X.unread[528],X.unread[2071]={[6]=true},{[2]=true}
-- What only serves who strikes, judges, is struck or runs gives nothing to his heals. A judgement that heals the party is said: nothing here judges.
for _,list in ipairs({class.harmless,class.unrated}) do for _,id in ipairs(list) do X.idle[id]=true end end
for _,list in ipairs({class.effects,class.missing}) do for id in pairs(list) do X.idle[id]=true end end
for _,id in ipairs({867,2243,4264,8348,9449,14554,16410,16471,22332,23203,23274,249397,249442,272434,272435,277844,277910,278264,278278}) do X.idle[id]=true end
for _,id in pairs(LIBRAM) do X.idle[id],X.read[id]=true,true end
for id in pairs(GLOVES) do X.read[id]=true end
X.idle[BOOTS],X.read[BOOTS]=true,true
X.idle[23201],H.open[23201]=nil,true
DeltaSim.language.follow(function()
 local tips,texts=DeltaSimEffectInfo.tips,DeltaSim.texts
 for _,id in ipairs({22400,22401,22402,23006,23203,228175,249397,249442,272434,272435,272436,278278,279247,279248}) do tips[id]=texts["relic."..id] end
 for id in pairs(GLOVES) do tips[id]=texts["relic.flash"] end
 tips[BOOTS]=texts["effect.cheapSpells"]
end)

-- ---- how he counts his mana. His Flash of Light of the fifth rank heals the most for its mana: what he can spend each second until the end
-- is weighed against what chaining it takes (need). A quarter more and he is at ease, a little less (EARLY) while a potion drunk now would be
-- back before the end; three times as much and he gives everything to a party; less than half of it and he rests in one go rather than between
-- two heals, because his Spirit only comes back five seconds after a spell.
local EASE,EARLY,PLENTY,SHORT,REST=1.25,.85,3,.5,.1
-- The answer: spell, the last rank of Flash of Light, its strength (heal) and the seconds that his mana would last if he chained it (lasts);
-- need and regen, in mana per second.
function H.plan(options,p,k,springs)
 local last,low=options[1],options[2]
 local burn=max(1e-6,H.burn(last.mana,last.time,p,k))
 return {springs=springs,spell=last.spell,heal=last.heal,lasts=min(600,k.left()/burn),need=low.mana/low.time,regen=low.mana/low.time-H.burn(low.mana,low.time,p,k)}
end

-- ---- the fight. His heals go to the one who bears his Oath of Light: the only person that he heals, or the one of the party who takes the blows
-- (options.group). Light's Vigil heals the whole party.
function H.fight(c,f,own,k)
 local p=c.profile
 local T,o=p.talents,p.options
 local BEFORE,AFTER,BUSY=D.BEFORE,D.AFTER,D.BUSY
 local now,usable,wear=k.now,k.usable,k.wear
 local people=o.group or 1
 local relic,oath=p.equipment[18],T.oathOfLight
 local function wears(id,pieces) return (p.sets[id] or 0)>=pieces end
 local S={}
 -- Infusion of Light: after a critical Flash of Light or Holy Shock, Holy Light takes a second less for fifteen seconds, however many he casts.
 local sooner,infused=-V(T,"infusionOfLight")/1000,{dur=15}
 local function infuse() wear(infused) end
 local alacrity=relic==LIBRAM.alacrity and {dur=10} or nil
 local span=C.heals.holyLight.cast
 -- Dormant Heart of the Mountain: each Holy Light gives healing power to the next heals.
 local heart=(p.equipment[13]==249473 or p.equipment[14]==249473) and {stats={heal=40},dur=15}
 local function quick() return (span-(infused.on and sooner or 0)-(alacrity and alacrity.on and .2 or 0))/span end
 -- Divine Favor: the next heal is critical. aim: the one that he keeps it for. Revelation, the enchant, does the same for Holy Light and Flash of
 -- Light; the two others spend it for nothing (EV-0149). Its charge leaves an instant after the heal: a Holy Shock that follows at once is critical too.
 local favored,kept,aim=false,false,nil
 local function spent() favored=false end
 local surely={dur=15}
 own.sure=function(dur) wear(surely,dur) end
 local function sure() return (favored or surely.on) and 100 or 0 end
 local function blessed() return favored and 100 or 0 end
 -- Illumination: a critical heal gives back a share of its price before any discount.
 local chance,back=V(T,"illumination")/100,V(T,"illumination",2)/100
 local function heal(key,how)
  local row=C.heals[key]
  local one=k.spell(row,how)
  if oath and row.oath then one.gain=one.gain+row.oath end
  if relic==LIBRAM.light and how.kind=="flash" then one.gain=one.gain+83 end
  if p.equipment[10] and GLOVES[p.equipment[10]] and how.kind=="flash" then one.critStatic=one.critStatic+2 end
  if p.equipment[8]==BOOTS then one.cost=one.cost*.99 end
  one.refund=function() k.gain(one.raw*back) end
  S[key]=one
  return one
 end
 local light=heal(o.bookHolyLight and "holyLightBook" or "holyLight",{kind="light",sure=sure,quick=quick})
 if relic==LIBRAM.economy then light.cost=light.cost*.95 end
 if wears(475,3) then light.castTime=light.castTime-.1 end
 local flash,low=heal("flashOfLight",{kind="flash",sure=sure}),heal("flashOfLightFive",{kind="flash",sure=sure})
 local shock,vigil,ward
 if T.holyShock then
  shock=heal("holyShock",{kind="shock",sure=blessed,act=function()
   -- On who bears the Vigil it heals his whole party and comes back at once.
   if vigil and vigil.on then
    k.shed(vigil);shock.clock.at=now()
    for _=1,people do k.send(ward) end
   end
   k.send(shock)
  end})
  if relic==LIBRAM.infusion then shock.critStatic=shock.critStatic+6 end
  if not oath then shock.critStatic=shock.critStatic+V(T,"boundlessLight") end
  if wears(2107,5) then shock.cd=shock.cd-1 end
  if T.lightsVigil and people>1 then
   vigil={dur=C.heals.lightsVigil.dur}
   ward=heal("lightsVigilHeal",{})
   heal("lightsVigil",{harmful=false,act=function() wear(vigil) end})
  end
 end
 own.landed=function(one,_,critical)
  if critical and one.kind then
   if chance>0 and (chance>=1 or k.roll("illumination")<chance) then k.soon(one.refund) end
   if sooner>0 and one~=light then k.soon(infuse) end
  end
 end
 own.done=function(one)
  if favored and one.kind then kept=false;k.soon(spent) end
  if one.raw>0 and one~=S.divineFavor then k.shed(surely) end
  if heart and one==light then k.wear(heart) end
  if alacrity then if one==light then k.shed(alacrity) elseif one==shock then wear(alacrity) end end
 end
 if T.divineFavor then S.divineFavor=k.spell(C.spells.divineFavor,{harmful=false,act=function() favored,kept=true,true end}) end

 -- ---- the list
 local springs=H.springs(k)
 local plan
 local function count()
  local instant,net=max(1,k.hasted(1.5)),1-min(1,max(0,k.crit()+flash.critStatic)/100)*chance*back
  local options={}
  for i,one in ipairs({flash,low}) do options[i]={spell=one,heal=k.expect(one),mana=one.cost-one.raw*(1-net),time=max(instant,k.castTime(one))} end
  return H.plan(options,p,k,springs)
 end
 local function usher(one) local at=one and usable(one);if at then return one,at end end
 -- A potion, a rune or a trinket drunk now would be back before the end: he makes room for it sooner, and has it once more.
 local function again(t,remain)
  for i=1,#springs do
   local m=springs[i].m
   if m.at<=t and (not m.clock or m.clock.at<=t) and max(m.cd or 0,m.categoryCd or 0)<remain then return true end
  end
 end
 local resting
 own.list=function(mode)
  if mode==BUSY then return end
  if mode~=BEFORE then
   if resting and plan.springs.ready(now())>0 then resting=false end -- a potion is back: it ends his rest, even drunk at once
   if k.others() then return true end
   if mode==AFTER then return end
  end
  if kept and mode~=BEFORE then return usher(aim) end -- the running cast is the one that spends it
  local t=now()
  local remain,waits=f.duration-t,plan.springs.ready(t)
  local have=k.left()+waits
  local rate=(have/remain+plan.regen)/plan.need
  local easy=rate>=EASE or rate>=EARLY and again(t,remain)
  -- Holy Shock is worth his Divine Favor: critical, it leaves fifteen seconds of quick Holy Lights behind it. When he counts, he keeps it for a
  -- Holy Light that is quick already.
  if S.divineFavor and S.divineFavor.clock.at<=t and have>=light.cost+S.divineFavor.cost then
   aim=(infused.on or sooner==0) and light or easy and shock and k.ready(shock) and shock or nil
   if aim then
    if mode==BEFORE then return end -- once the running cast is over
    return S.divineFavor,t
   end
  end
  local one,at
  if vigil then
   if vigil.on or k.casting()==S.lightsVigil then one,at=usher(shock)
   elseif rate>=PLENTY and remain>2 and k.ready(shock,1.5) then one,at=usher(S.lightsVigil) end
   if one then return one,at end
  end
  if easy then
   if infused.on then one,at=usher(light) end
   if not one then one,at=usher(shock) end
   if not one then one,at=usher(sooner==0 and light or flash) end
   if one then return one,at end
  end
  if resting or rate<SHORT then
   local ahead=k.left()/k.full()-remain/f.duration
   resting=waits==0 and ahead<(resting and REST or 0)
   if resting then return end
  end
  return usher(low)
 end
 local beside={}
 c.beside=beside
 own.reset=function()
  favored,kept,resting=false,false,false
  k.regen()
  plan=plan or count()
  beside.spell,beside.lasts=plan.heal,floor(plan.lasts+.5)
 end
end

-- ---- the sheet, and what the pages ask
function D.value(T) return {int=V(T,"divineIntellect"),crit=V(T,"conviction"),casting=V(T,"reverence")/100} end
function D.finish(p)
 if (p.sets[490] or 0)>=3 then p.castingRegen=p.castingRegen+.15 end -- Green Dragon Mail
 H.settle(p)
end
D.fight=H.fight
function D.habits(b,flag,words)
 local text=DeltaSim.text
 local out={words("group",{{nil,text("play.groupOne")},{5,text("play.groupFive")}},nil,nil,true),flag("bookHolyLight",false,D.books.bookHolyLight,true)}
 out[1].spell=1311595
 return out
end
local icons={["Holy Light"]=10329,["Flash of Light"]=19943,["Flash of Light (R5)"]=19942,["Holy Shock"]=20930,["Light's Vigil"]=1311595,["Divine Favor"]=20216}
function D.icon(name,b) return name=="Holy Light" and b.options.bookHolyLight and D.books.bookHolyLight or icons[name] end
