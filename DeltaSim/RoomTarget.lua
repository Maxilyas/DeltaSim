-- Fourth room of the workshop: who is fought, for how long, and how the character plays. Every
-- choice of the rotation shows what it brings in this very fight.
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local F,T,B,W,X=S.native,S.text,S.bench,S.workshop,S.encounter
local R={first=1,needs="fights"}
W.rooms.target=R
local LEFT=384

-- ---- the fight. Steps of a dial, never a value that the engine refuses.
local function nearest(list,v,step)
 local at=1
 for j,q in ipairs(list) do if math.abs(q-v)<math.abs(list[at]-v) then at=j end end
 return list[math.max(1,math.min(#list,at+step))]
end
local seconds={10,15,20,30,45,60,90,120,150,180,240,300,420,600,900,1200}
local armors={0,1000,2000,2500,3000,3400,3731,4200,4700,5500,7000}
local function set(fn) return function() W.fight(fn) end end
local function creature(t)
 for index,pair in pairs(M.families) do if pair[2]==t.family then return index end end
 return (t.mob or 0)+1
end
local function another(step)
 return function(d)
  local t=d.target
  local index=(creature(t)-1+step)%#M.mobNames+1
  local pair=M.families[index]
  d.followTarget=false;t.boss=nil
  if pair then t.mob,t.family=pair[1],pair[2] else t.mob,t.family=index-1,nil end
 end
end
local function dial(ui,x,y,w,label,value,less,more,tip)
 F.text(ui,x,y,w-172,30,label,F.dim,13)
 F.button(ui,x+w-170,y+1,28,28,"-",less,"dark",label,17)
 local size=F.width(value,14)<=108 and 14 or 12
 F.text(ui,x+w-140,y,110,30,F.fit(value,size,108),F.ink,size,"CENTER")
 F.button(ui,x+w-28,y+1,28,28,"+",more,"dark",label,17)
 if tip then ui.hit(x,y,w-172,30,nil,tip) end
end
-- A target or a place with its picture: recognised before it is read. note stands at the right, in its color.
local function tile(ui,x,y,w,h,icon,name,on,fn,tip,note,color)
 F.well(ui,x,y,w,h,on)
 local m,around=math.min(36,h-6),12
 local right=note and note~="" and F.width(note,12)+14 or 0
 -- A long word takes a little of the picture and of the space around it.
 local long=0
 for word in name:gmatch("%S+") do long=math.max(long,F.width(word,11)) end
 if long>w-m-around-right then around=7;m=math.max(math.min(m,30),math.min(m,math.floor(w-around-right-long))) end
 F.medal(ui,x+around/3,y+(h-m)/2,m,icon,on and "FFD21A" or "B49A66")
 local wide=w-m-around-right
 -- The longest word decides: it is never cut when a smaller letter saves it.
 local size=F.width(name,13)<=wide and 13 or 12
 for word in name:gmatch("%S+") do if F.width(word,size)>wide then size=11 end end
 local lines=F.width(name,size)>wide and h>=36 and 2 or 1
 F.text(ui,x+m+around*2/3,y,wide,h,lines>1 and F.lay(name,size,wide,2) or F.fit(name,size,wide),on and F.gold or F.ink,size,nil,lines>1 and 2 or nil)
 if right>0 then F.text(ui,x+w-right-8,y,right,h,note,color or F.dim,12,"RIGHT") end
 return ui.hit(x,y,w,h,fn,tip or name)
end
local function fight(ui,X0,Y,w,h)
 local d=DeltaSimDB
 local t=d.target
 F.well(ui,X0,Y,w,h)
 F.text(ui,X0+14,Y+5,w-28,24,T("target.fight"),F.gold,15)
 -- Six fights to start from. Each one can be changed below: the first lights only while it is still that target.
 local function chosen(a) if a[1]==0 then return not t.boss and t.level==63 and t.armor==3731 and not t.family and not t.mob end return t.boss==a[1] end
 for j,a in ipairs(X.presets) do
  tile(ui,X0+10+((j-1)%3)*122,Y+32+math.floor((j-1)/3)*50,118,46,S.emblem.target(a[1]),a[2],chosen(a),set(function() X.choose(j) end),a[2].."\n"..T("target.presetTip"))
 end
 -- Where it takes place: some pieces are worth more in a forest, in the snow or in a city.
 local zone=R.at()
 local where=zone and S.insights.zone(zone) or S.biomes.label(t)
 tile(ui,X0+10,Y+134,w-20,40,S.emblem.of(zone) or "inv_misc_spyglass_01",where and T("place.at",where) or T("place.none"),R.where,
  function() R.where,R.pets,R.first=not R.where or nil,nil,1;R.quit() end,T("place.tip")..(where and "\n"..(S.biomes.label(t) or "") or ""),T(R.where and "play.petsBack" or "place.change"))
 local x,wide=X0+14,w-28
 local y=Y+182
 if R.more then
  dial(ui,x,y,wide,T("target.count"),tostring(t.count or 1),set(function(q) q.target.count=math.max(1,(q.target.count or 1)-1) end),set(function(q) q.target.count=math.min(8,(q.target.count or 1)+1) end),T("target.countTip"))
  if t.count then
   dial(ui,x,y+34,wide,T("target.adds"),T("target.window",t.addStart or 0,t.addEnd or d.duration),
    set(function(q) q.target.addStart=math.max(0,(q.target.addStart or 0)-5) end),set(function(q) q.target.addStart=math.min(q.duration-5,(q.target.addStart or 0)+5) end),T("target.addsTip"))
  else F.text(ui,x,y+34,wide,30,T("target.alone"),"8C857A",12) end
  dial(ui,x,y+68,wide,T("target.pause"),t.pauseLen and T("target.pauseAt",t.pauseLen,t.pauseAt or 0) or T("target.noPause"),
   set(function(q) q.target.pauseLen=math.max(0,(q.target.pauseLen or 0)-5) end),
   set(function(q) q.target.pauseLen=math.min(q.duration-1,(q.target.pauseLen or 0)+5);q.target.pauseAt=q.target.pauseAt or math.floor((q.duration-q.target.pauseLen)/2) end),T("target.pauseTip"))
  if S.context.strikes() then
   local turn=set(function(q) q.target.front=not q.target.front or nil end)
   dial(ui,x,y+102,wide,T("play.place"),T(t.front and "play.place.front" or "play.place.back"),turn,turn,T("target.frontTip"))
  end
 else
  dial(ui,x,y,wide,T("target.length"),T("context.duration",d.duration),set(function(q) q.duration=nearest(seconds,q.duration,-1);q.durationVariation=math.min(q.durationVariation,q.duration-1) end),
   set(function(q) q.duration=nearest(seconds,q.duration,1) end),T("target.lengthTip"))
  dial(ui,x,y+34,wide,T("target.level"),tostring(t.level),set(function(q) q.target.level=math.max(60,q.target.level-1);q.target.boss=nil;q.followTarget=false end),
   set(function(q) q.target.level=math.min(63,q.target.level+1);q.target.boss=nil;q.followTarget=false end),T("target.levelTip"))
  dial(ui,x,y+68,wide,T("target.armor"),tostring(t.armor),set(function(q) q.target.armor=nearest(armors,q.target.armor,-1);q.manualArmor=q.target.armor;q.target.boss=nil end),
   set(function(q) q.target.armor=nearest(armors,q.target.armor,1);q.manualArmor=q.target.armor;q.target.boss=nil end),T("target.armorTip"))
  dial(ui,x,y+102,wide,T("target.kind"),M.mobNames[creature(t)],set(another(-1)),set(another(1)),T("target.kindTip"))
 end
 -- The rare settings wait behind one button, which tells them when they are used.
 local told={}
 if t.count then told[1]=T("context.targets",t.count) end
 if t.pauseLen then told[#told+1]=T("encounter.pause",t.pauseLen) end
 if t.front and S.context.strikes() then told[#told+1]=T("context.front") end
 F.button(ui,X0+10,y+138,w-20,28,R.more and T("target.less") or #told>0 and table.concat(told,"   ·   ") or T("target.more"),function() R.more=not R.more or nil end,not R.more and #told>0 and "red" or "dark",T(R.more and "target.lessTip" or "target.moreTip"),13)
 -- What the character suffers, and the creature it looks at.
 local row=y+172
 local options={{"follow",d.followTarget,function(q) q.followTarget=not q.followTarget;if q.followTarget then q.manualArmor=q.target.armor;S.insights.target() end end}}
 if S.class.key=="ROGUE" then options[2]={"bleeding",t.bleeding,function(q) q.target.bleeding=not q.target.bleeding or nil end} end
 for j,o in ipairs(options) do F.check(ui,x-4+(j-1)*(w-20)/2+(j-1)*2,row,(w-20)/2-2,28,T("target."..o[1]),o[2],set(o[3]),T("target."..o[1].."Tip",S.names.of(276743))) end
 -- What is left to gain against this target: four numbers players look for.
 if not S.ep then
  local caps=X.caps(S.profile())
  F.text(ui,x,row+34,wide,20,T("target.caps"),F.dim,12)
  for j,c in ipairs(caps) do
   local cx=x+((j-1)%2)*(wide/2+3)
   local cy=row+53+math.floor((j-1)/2)*19
   local box=wide/2-52
   local size=F.width(c[1],12)<=box and 12 or 11
   F.text(ui,cx,cy,box,19,F.fit(c[1],size,box),F.dim,size)
   F.text(ui,cx+box,cy,46,19,S.percent(string.format("%.1f",c[2])),c[2]<.05 and F.tone.up or F.ink,12,"RIGHT")
  end
  ui.hit(x,row+34,wide,58,nil,T("target.capsTip")..(caps.white and "\n"..T("target.capsWhite",S.percent(string.format("%.1f",caps.white))) or ""))
 end
end

-- ---- how the character plays. A row is one option of the sheet, on or off, or a list of words.
-- on(sheet) reads it, put(sheet,value) writes it. plain marks a fact about the character, not a choice. shared
-- helps the group too: once the player does it, the search of the best habits leaves it alone.
local function flag(key,negative,spell,plain)
 return {key=key,name=T("play."..key),tip=T("play."..key.."Tip"),spell=spell,plain=plain,
  on=function(b) local v=b.options[key];if negative then return not v end return v and true or false end,
  put=function(b,v) if negative then b.options[key]=not v or nil else b.options[key]=v or nil end end}
end
local function words(key,values,read,write,plain)
 return {key=key,name=T("play."..key),tip=T("play."..key.."Tip"),values=values,plain=plain,read=read or function(b) return b.options[key] end,write=write or function(b,v) b.options[key]=v end}
end
-- Where a Hunter stands decides the list of priorities of WoWSims.
local function place(b) local s=b.options.style;return s=="sv_melee" and "melee" or s=="sv_weave" and "weave" or "ranged" end
local function stand(b,v)
 local t=b.talents
 b.options.style=v=="melee" and "sv_melee" or v=="weave" and "sv_weave" or t.bestialWrath and "bm" or t.loneWolf and "sv" or "mm"
end
R.place,R.stand=place,stand
local function hunter(b)
 local many=DeltaSimDB.target.count or 1
 local list={words("stand",{{"ranged",T("play.ranged")},{"weave",T("play.weave")},{"melee",T("play.melee")}},place,stand)}
 list[2]={key="pet",name=T("play.pet"),tip=T("play.petTip"),pets=true}
 if b.options.pet~="PetNone" then
  list[3]=words("uptime",{{1,S.percent(100)},{.9,S.percent(90)},{.75,S.percent(75)},{.5,S.percent(50)}},function(z) return z.options.uptime or 1 end,nil,true)
  list[4]=flag("cobra",false,25076,true)
 end
 local function add(...) list[#list+1]=flag(...) end
 add("noSting",true,13555);add("noAimed",true,20904);add("noArcane",true,14287)
 if many>1 then add("noMulti",true,2643) else add("multi",false,2643) end
 if many>3 then add("noVolley",true,14295) end
 add("noRapid",true,3045)
 if b.talents.intimidation and place(b)=="ranged" then add("intimidation",false,19577) else add("noTrap",true,14305) end
 add("noQuiver",true,nil,true)
 -- The first one is what the others are measured against: thorium, then Doomshot, Swiftstrike Shot and Swiftfeather Arrow, and
 -- what a shop sells (sim/hunter/ammo_auto_gen.go).
 local kinds,own={{17.5,S.comma("17.5")},{20,"20"},{24.5,S.comma("24.5")},{13,"13"}},b.options.ammo
 -- What only an earlier version offered stays on the page of who chose it.
 if type(own)=="number" and own<13 then kinds[5]={own,S.comma(tostring(own))} end
 list[#list+1]=words("ammo",kinds,function(z) return z.options.ammo or 17.5 end,nil,true)
 return list
end
local function paladin(b)
 -- He who holds has a seal that only he plays, and no hammer in his list. Another Paladin of his group can bring the judgement.
 if S.roles.now.side=="hold" then
  local list={words("seal",{{nil,T("play.auto")},{"righteous",T("play.righteous")}}),flag("noCrusader",true,20308),flag("noConsecration",true,20924)}
  list[1].tip=T("play.sealHold")
  if b.talents.holyShock then list[4]=flag("noShock",true,20930) end
  return list
 end
 local list={words("seal",{{nil,T("play.auto")},{"command",T("play.command")},{"righteous",T("play.righteous")}}),
  flag("noCrusader",true,20308),flag("noConsecration",true,20924),flag("noHammer",true,24239)}
 if b.talents.holyShock then list[#list+1]=flag("noShock",true,20930) end
 return list
end
-- What the reference does by itself is on, until the player says otherwise. Each of its lists has its own switches.
local function warrior(b)
 local two=(DeltaSimCatalog.items[b.gear[16]] or {}).hand==4
 local many,arms=DeltaSimDB.target.count or 1,S.mana.style(b.talents,two)=="arms"
 local list={}
 local function add(key,spell,usual,plain)
  list[#list+1]={key=key,name=T("play."..key),tip=T("play."..key.."Tip"),spell=spell,plain=plain,
   on=function(z) local v=z.options[key];if v==nil then return usual end return v end,
   put=function(z,v) z.options[key]=v;if v==usual then z.options[key]=nil end end}
 end
 if S.roles.now.side=="hold" then
  -- What a tank can leave to another of his group, or not play.
  add("rend",11574,true);add("thunder",11581,true);add("demo",11556,true)
  list[1].tip=T("play.rendHold")
  list[4]=words("sunder",{{nil,T("play.auto")},{"none",T("play.never")}})
  list[4].tip,list[4].spell,list[4].shared,list[4].on=T("play.sunderHold"),11597,true,function(z) return z.options.sunder~="none" end
  add("shoutRank7",25289,false,true);add("heroicRank9",25286,false,true)
  return list
 end
 if arms then if many>1 or b.options.recklessness or b.options.dance==false then add("dance",2457,true) end else add("overpower",11585,true);add("rend",11574,true) end
 -- Hamstring only hits often enough to matter with the totem that answers it.
 if b.buffs.windfuryTotem and many<2 then add("hamstring",7373,true) end
 add("recklessness",1719,false)
 if many<2 then
  local o=words("sunder",{{nil,T("play.auto")},{"keep",T("play.sunderKeep")},{"none",T("play.never")}})
  o.spell,o.shared,o.on=11597,true,function(z) return z.options.sunder~="none" end
  list[#list+1]=o
 end
 add("shoutRank7",25289,false,true);add("heroicRank9",25286,false,true)
 return list
end
local function switches(sheet)
 -- A class that casts names its own (MageCombat.lua).
 if S.mana and S.mana.habits then return S.mana.habits(sheet or S.sheet,flag,words) end
 if S.mana then return (S.mana.hunter and hunter or S.mana.warrior and warrior or paladin)(sheet or S.sheet) end
 local list={}
 local function option(key,spell,default,rival)
  local function read(b)
   local v=b.options[key]
   if v==nil then return default(b) end
   return v and true or false
  end
  list[#list+1]={key=key,name=T("play."..key),tip=T("play."..key.."Tip"),spell=spell,on=read,put=function(b,v)
   b.options[key]=v
   if v and rival then rival(b) end
   if not v and key=="stealth" then b.options.ambush=false end
  end}
 end
 local no=function() return false end
 option("useSnD",6774,function(b) return (b.talents.ImprovedSliceAndDice or 0)>=3 end)
 option("prioSlice",6774,no)
 -- Refreshing early a buff that is never cast only saves energy for nothing.
 list[#list].needs=function(b) if not list[1].on(b) then return "play.needsSlice" end end
 option("backstab",11281,function(b) return M.build(b,DeltaSimDB).options.backstab and true or false end)
 option("useVanishGarrote",1857,function() return not DeltaSimDB.target.front end)
 option("stealth",1787,no);option("ambush",11269,no,function(b) b.options.stealth=true end)
 option("ambushVanish",1857,no);option("ambushGhost",14278,no);option("expose",11198,no);list[#list].shared=true
 for _,o in ipairs(list) do
  if o.key=="backstab" or o.key:find("^ambush") then o.needs=function(b)
   -- In front of the target, only what opens from stealth still finds its back.
   if o.key~="ambush" and DeltaSimDB.target.front then return "play.needsBack" end
   local i=db.items[b.gear[16]];if not i or i.wt~="Dagger" then return "play.needsDagger" end
  end elseif o.key=="useVanishGarrote" then o.needs=function() if DeltaSimDB.target.front then return "play.needsBack" end end end
 end
 list[#list+1]={key="evisCP",spell=11300,name=T("play.evisCP"),tip=T("play.evisCPTip"),values={{nil,T("play.auto")},{3,"3"},{4,"4"},{5,"5"}},read=function(b) return b.options.evisCP end,write=function(b,v) b.options.evisCP=v end}
 list[#list+1]={key="ruptureMode",spell=11275,name=T("play.ruptureMode"),tip=T("play.ruptureModeTip"),values={{nil,T("play.auto")},{1,T("play.first")},{2,T("play.never")}},read=function(b) return b.options.ruptureMode end,write=function(b,v) b.options.ruptureMode=v end}
 for _,q in ipairs({{"backstabRank9",25300},{"eviscerateRank9",31016}}) do
  local key=q[1]
  list[#list+1]={key=key,name=T("play."..key),tip=T("play."..key.."Tip"),plain=true,spell=q[2],on=function(b) return b.options[key] and true or false end,put=function(b,v) b.options[key]=v or nil end}
 end
 return list
end
R.switches=switches
-- What differs between two sheets, in words. A switch explains itself, a word says what it replaces.
function R.compare(a,b)
 local list=switches(b)
 local function add(o,x,y,switch) list[#list+1]={name=o.name,from=x,to=y,text=switch and o.tip or T("tune.instead",x)} end
 local options=list;list={}
 for _,o in ipairs(options) do
  if o.pets then
   local function family(z) local pet=S.class.families[z.options.pet];return pet and pet.name or T("play.noPet") end
   if a.options.pet~=b.options.pet then add(o,family(a),family(b)) end
  elseif o.values then
   local function word(z) local now=o.read(z);for _,v in ipairs(o.values) do if v[1]==now then return v[2] end end return type(now)=="number" and S.comma(tostring(now)) or "?" end
   if o.read(a)~=o.read(b) then add(o,word(a),word(b)) end
  elseif o.on(a)~=o.on(b) then add(o,T(o.on(a) and "play.yes" or "play.no"),T(o.on(b) and "play.yes" or "play.no"),true) end
 end
 return list
end
-- What each choice is worth: a switch against its opposite, a word against the first of its list.
local function rows(list)
 local out={}
 for _,o in ipairs(list) do
  if o.pets then -- its own list
  elseif o.values then
   for j,v in ipairs(o.values) do
    if j>1 then out[#out+1]={key="o"..o.key..tostring(v[1]),option=o,index=j,base=function(b) o.write(b,o.values[1][1]) end,apply=function(b) o.write(b,v[1]) end} end
   end
  elseif not (o.needs and o.needs(S.sheet)) then out[#out+1]={key="o"..o.key,option=o,base=function(b) o.put(b,false) end,apply=function(b) o.put(b,true) end} end
 end
 return out
end
-- Nineteen families, or none: each one simulated with this very sheet.
local function petRows()
 local list={}
 for key,pet in pairs(S.class.families) do
  local skills={}
  for _,k in ipairs(pet.skills) do local a=S.class.petSkills[k];skills[#skills+1]=S.names.spell(a.id) or S.texts["source."..a.name] or a.name end
  list[#list+1]={key="pet"..key,pet=key,name=T("pet."..key),text=S.percent(string.format("%+d",pet.bonus)).."   ·   "..table.concat(skills,", ")}
 end
 list[#list+1]={key="petPetNone",pet="PetNone",name=T("play.noPet"),text=T("play.noPetText")}
 table.sort(list,function(a,b) return a.name<b.name end)
 for _,row in ipairs(list) do row.apply=function(b) b.options.pet=row.pet end end
 return list
end
local function pets(ui,X0,Y,w,h)
 F.text(ui,X0+14,Y+6,w-150,24,T("play.pet"),F.gold,15)
 F.button(ui,X0+w-126,Y+5,116,26,T("play.petsBack"),function() R.pets=nil;R.first=1 end,"dark",nil,12)
 local id="target|pets"
 if not B.current(id) then
  R.families=R.families or petRows()
  for _,row in ipairs(R.families) do row.fixed=S.sheet.options.pet==row.pet and {n=0,delta=0,margin=0,same=true} or nil;row.error=nil end
  B.show(id,R.families)
 end
 local list={}
 for _,row in ipairs(R.families) do if not row.error then list[#list+1]=row end end
 table.sort(list,function(a,b)
  local u,v=a.value,b.value
  if (u~=nil)~=(v~=nil) then return u~=nil end
  if u and u.delta~=v.delta then return u.delta>v.delta end
  return a.name<b.name
 end)
 R.shown=list
 W.window(ui,R,list,X0,Y+36,w,h-36,function(row,x,y,wide,full)
  local q,v=ui,row.value
  local on=v and v.same
  if on then F.well(q,x,y,wide,W.LINE-3,true) end
  F.stretch(q,"skin4","rim",x+5,y+3,37,37,"7E9ED6");q.icon(x+8,y+6,31,{icon=row.pet~="PetNone" and "Ability_Hunter_Pet_"..row.pet or nil},row.pet=="PetNone" and 415370 or nil)
  F.text(q,x+50,y+2,wide-190,22,F.fit(row.name,14,wide-190),F.ink,14);F.text(q,x+50,y+23,wide-190,18,F.fit(row.text,12,wide-190),F.dim,12)
  if on then F.text(q,x+wide-150,y,140,W.LINE-4,T("play.petNow"),"9FD8FF",13,"RIGHT") else W.value(q,v,x+wide-8,y,W.LINE-4,full,58) end
  q.hit(x,y,wide,W.LINE-3,function() if not on then W.change(row.apply) end end,row.name.."\n"..row.text..(v and not on and "\n"..W.explain(v) or "")).answer=v and not on and W.answer(v,{notes=row.text}) or nil
 end)
end
-- ---- where the fight takes place. Some items are worth more in a forest, in the snow or in a city.
local function same(target,zone)
 local want=M.areas({biomes={}})
 for _,id in ipairs(S.biomes.of(zone) or {}) do want[id]=true end
 for id,b in ipairs(S.biomes.list) do if b.kind=="terrain" and (M.areas(target)[id] or false)~=(want[id] or false) then return false end end
 return (target.zone or false)==(DeltaSimAreas.flasks[zone] and zone or false)
end
-- The instances of today: raids, then the dungeons whose loot is made for level 60.
local function places()
 if R.places and R.phase==S.planner.defaultPhase() then return R.places end
 R.phase=S.planner.defaultPhase()
 local all,list={},{}
 for id,i in pairs(DeltaSimCatalog.items) do
  if i.ilvl and S.planner.fitsPhase(i,R.phase) then
   for _,src in ipairs(DeltaSimSources.items[id] or {}) do
    local zone=S.goals.zone(src[2])
    if src[1]<=2 and DeltaSimSources.kind[zone] and S.biomes.of(zone) then all[zone]=all[zone] or {};table.insert(all[zone],i.ilvl) end
   end
  end
 end
 for zone,levels in pairs(all) do
  table.sort(levels)
  list[#list+1]={zone=zone,raid=DeltaSimSources.kind[zone]==2,level=levels[math.ceil(#levels/2)]}
 end
 table.sort(list,function(a,b)
  if a.raid~=b.raid then return a.raid end
  if a.level~=b.level then return a.level>b.level end
  return a.zone<b.zone
 end)
 while #list>8 do table.remove(list) end
 R.places=list
 return list
end
-- The place whose biomes are exactly those of the fight, when one was chosen.
function R.at()
 local t=DeltaSimDB.target
 if not S.biomes.label(t) then return end
 if R.zone and same(t,R.zone) then return R.zone end
 for _,q in ipairs(places()) do if same(t,q.zone) then return q.zone end end
end
local function spots(ui,X0,Y,w,h)
 local t,B2=DeltaSimDB.target,S.biomes
 F.well(ui,X0,Y,w,h)
 F.text(ui,X0+14,Y+6,w-150,24,T("place.title"),F.gold,15)
 F.button(ui,X0+w-126,Y+5,116,26,T("play.petsBack"),function() R.where=nil;R.first=1 end,"dark",nil,12)
 local id="target|where"
 if not B.current(id) then
  R.spots={}
  for _,q in ipairs(places()) do
   R.spots["z"..q.zone]={key="z"..q.zone,base=function(_,fight) B2.clear(fight.target) end,apply=function(_,fight) B2.clear(fight.target);B2.place(fight.target,q.zone) end}
  end
  for index in ipairs(B2.list) do
   R.spots["b"..index]={key="b"..index,base=function(_,fight) B2.set(fight.target,index,false) end,apply=function(_,fight) B2.set(fight.target,index,true) end}
  end
  local list={}
  for _,row in pairs(R.spots) do list[#list+1]=row end
  table.sort(list,function(a,b) return a.key>b.key end)
  B.show(id,list)
 end
 local seen={}
 local function note(row)
  seen[#seen+1]=row
  return W.note(row.value)
 end
 local function worth(row) return row.value and "\n"..T("place.brings",W.explain(row.value)) or "" end
 local half=(w-26)/2
 local y=Y+36
 F.button(ui,X0+10,y,half,28,T("place.here"),function()
  local _,zone,name=B2.here()
  if not zone then S.message=T("place.lost");return end
  R.zone=zone;W.fight(function(d) d.target.boss=nil;B2.place(d.target,zone) end,T("place.moved",name))
 end,"dark",T("place.hereTip"),12)
 F.button(ui,X0+16+half,y,half,28,T("place.clear"),function() R.zone=nil;W.fight(function(d) B2.clear(d.target) end) end,"dark",T("place.clearTip"),12)
 y=y+34
 for j,q in ipairs(places()) do
  local row=R.spots["z"..q.zone]
  local on=B2.label(t) and same(t,q.zone) or false
  local x,top=X0+10+((j-1)%2)*(half+6),y+math.floor((j-1)/2)*39
  local text,color=note(row)
  local name=S.insights.zone(q.zone) or "?"
  local names={}
  for _,index in ipairs(B2.of(q.zone)) do names[#names+1]=B2.list[index].name end
  local area=tile(ui,x,top,half,36,S.emblem.of(q.zone) or "inv_misc_spyglass_01",name,on,function() R.zone=not on and q.zone or nil;W.fight(function(d) d.target.boss=nil;if on then B2.clear(d.target) else B2.place(d.target,q.zone) end end) end,
   name.."\n"..table.concat(names,", ")..(DeltaSimAreas.flasks[q.zone] and "\n"..T("place.flasks") or "")..worth(row),text,color)
  if row.value then area.answer=W.answer(row.value,{notes=table.concat(names,", ")..(DeltaSimAreas.flasks[q.zone] and "\n"..T("place.flasks") or "")},nil,nil,"place.brings") end
 end
 y=y+math.ceil(#places()/2)*39+1
 F.text(ui,X0+14,y,w-28,18,T("place.oneByOne"),F.dim,12)
 y=y+19
 -- The ground, then what changes with the hour and the season.
 local here=M.areas(t)
 for index,b in ipairs(B2.list) do
  local row=R.spots["b"..index]
  local text,color=note(row)
  if text=="…" then text="" end
  F.check(ui,X0+10+((index-1)%2)*(half+6),y+math.floor((index-1)/2)*23,half,21,b.name,here[index] or false,function()
   R.zone=nil;W.fight(function(d) B2.set(d.target,index,not here[index]) end)
  end,b.name..worth(row),nil,text=="=" and "" or text,color).answer=row.value and W.answer(row.value,nil,nil,nil,"place.brings") or nil
 end
 B.look(seen)
end
-- ---- the best way to play for this sheet (Search.lua): which habits change, and what they bring together
function R.quit() R.tune=nil;S.search.stop() end
function R.enter() R.tune=nil end
function R.leave() S.search.stop() end
local function tune(ui,X0,Y,w,h)
 local Q=S.search
 local running,job=Q.running("habits"),Q.habits
 local found,on=Q.found("habits")
 if running then found=nil end
 F.well(ui,X0,Y,w,h)
 F.text(ui,X0+14,Y+6,w-150,24,T("target.play"),F.gold,15)
 F.button(ui,X0+w-126,Y+5,116,26,T("play.petsBack"),R.quit,"dark",nil,12)
 local a=found and found.answers[1]
 local so=running and job.best
 local list
 if so then
  list=R.compare(S.sheet,setmetatable({options=so.q.options},{__index=S.sheet}))
  W.head(ui,X0,Y+34,w,so,T(S.many(#list) and "tune.many" or "tune.one",#list),nil,T("seek.soFar"),true)
 elseif a then
  list=a.habits
  W.head(ui,X0,Y+34,w,a,T(S.many(#list) and "tune.many" or "tune.one",#list),nil,W.precise(a))
  local why=S.verdict.because(a)
  ui.hit(X0+10,Y+40,w-20,66,nil,T("tune.about")..(why and "\n"..why or ""))
 else
  F.mark(ui,found and "same" or "none",X0+w/2,Y+150,44)
  F.text(ui,X0+34,Y+190,w-68,60,T(running and "tune.wait" or found and "tune.none" or Q.halted("habits") and "seek.halted" or "tune.how"),F.ink,15,"CENTER",3)
 end
 local top=Y+112
 for _,c in ipairs(list or {}) do
  local lines=F.width(c.text,12)<=w-46 and 1 or 2
  local tall=26+lines*15
  if top+tall>Y+h-56 then break end
  F.well(ui,X0+10,top,w-20,tall)
  F.text(ui,X0+22,top+2,w-130,21,F.fit(c.name,14,w-132),F.ink,14)
  F.text(ui,X0+w-104,top+2,84,21,F.fit(c.to,14,84),F.gold,14,"RIGHT")
  F.text(ui,X0+22,top+21,w-44,lines*15+2,lines>1 and F.lay(c.text,12,w-46,2) or c.text,F.dim,12,nil,lines>1 and 2 or nil)
  top=top+tall+4
 end
 local y=Y+h-46
 if running then
  F.text(ui,X0+14,y-2,w-150,18,T("seek.trying",job.tried),F.gold,12);F.timer(ui,X0+14,y+20,w-156,10,job.part)
  F.button(ui,X0+w-130,y,120,36,T("home.stop"),Q.stop,"dark",nil,14)
 elseif a then
  F.button(ui,X0+10,y,w-20,36,T(on and "seek.on" or "tune.put"),not on and function()
   W.change(function(b) b.options=M.copy(a.options) end,T("tune.done"));R.tune=nil
  end or nil,on and "dark" or "red",T(on and "seek.onTip" or "tune.putTip"),15)
 else F.button(ui,X0+10,y,w-20,36,T(found and "seek.again" or Q.halted("habits") and "seek.resume" or "tune.start"),function() Q.start("habits") end,found and "dark" or "red",T("tune.startTip"),15) end
end
local function play(ui,X0,Y,w,h)
 if R.where then spots(ui,X0,Y,w,h);return end
 if R.pets and S.mana and S.mana.hunter then pets(ui,X0,Y,w,h);return end
 if R.tune then tune(ui,X0,Y,w,h);return end
 F.well(ui,X0,Y,w,h)
 F.text(ui,X0+14,Y+6,w-150,24,T("target.play"),F.gold,15)
 F.button(ui,X0+w-126,Y+5,116,26,T("play.reset"),function() W.change(function(b)
  if S.mana then S.mana.auto(b,true) else b.options={backstabRank9=b.options.backstabRank9,eviscerateRank9=b.options.eviscerateRank9} end
 end,T("play.resetDone")) end,"dark",T("play.resetTip"),12)
 local list=switches()
 local sign={}
 for j,o in ipairs(list) do sign[j]=o.key end
 local id="target|"..table.concat(sign,",")
 if not B.current(id) then R.rows=rows(list);B.show(id,R.rows) end
 local by={}
 for _,row in ipairs(R.rows) do by[row.key]=row end
 -- A choice between words needs two lines in its buttons: the word, then what it is worth.
 -- The poisons are chosen with the weapons, for both hands at once: a door leads there.
 local poisons=S.class.key=="ROGUE" and not S.ep
 local space=h-88-(poisons and 34 or 0)
 local function high(o) return o.values and 46 or 34 end
 local function count(from,step)
  local n,used=0,0
  while list[from+n*step] and used+high(list[from+n*step])<=space do used=used+high(list[from+n*step]);n=n+1 end
  return n
 end
 if poisons then
  local words={}
  for j,hand in ipairs({"mh","oh"}) do local p=S.describe.poison(S.sheet.poisons[hand]);words[j]=p and p.name or T("aspect.none") end
  local text=table.concat(words,"   /   ")
  local size=F.width(text,13)<=w-36 and 13 or 11
  F.button(ui,X0+10,Y+h-80,w-20,30,F.fit(text,size,w-34),function() W.enter("pieces");W.rooms.pieces.pick(16,"poison") end,"dark",T("play.poisons").."\n"..T("play.poisonsTip"),size)
 end
 F.button(ui,X0+10,Y+h-46,w-20,36,T("tune.start"),function() R.tune=true;if not S.search.found("habits") then S.search.start("habits") end end,"red",T("tune.startTip"),15)
 -- The names of the choices take what they need, their buttons share the rest.
 local from=0
 for _,o in ipairs(list) do if o.values then from=math.max(from,math.min(128,F.width(o.name,12)+4)+(o.spell and 26 or 0)) end end
 R.first=math.max(1,math.min(R.first,#list-count(#list,-1)+1))
 local shown=count(R.first,1)
 local seen={}
 local y=Y+38
 for j=0,shown-1 do
  local o=list[R.first+j]
  local tall=high(o)
  local function note(row)
   if not row or row.error then return "",F.dim end
   return W.note(row.value)
  end
  if o.pets then
   local pet=S.class.families[S.sheet.options.pet]
   F.button(ui,X0+10,y,w-26,tall-4,o.name.."   ·   "..(pet and T("pet."..S.sheet.options.pet) or T("play.noPet")),function() R.pets=true;R.first=1 end,"dark",o.tip,13)
  elseif o.values then
   F.well(ui,X0+10,y,w-26,tall-4)
   local left=o.spell and 26 or 0
   if o.spell then ui.icon(X0+15,y+9,24,nil,o.spell) end
   F.text(ui,X0+20+left,y,from+2-left,tall-4,F.fit(o.name,12,from-left),F.dim,12)
   local now=o.read(S.sheet)
   local wide=math.floor((w-42-from)/#o.values)
   for k,v in ipairs(o.values) do
    local row=by["o"..o.key..tostring(v[1])]
    if row then seen[#seen+1]=row end
    local text,color=note(k>1 and row or nil)
    local x=X0+24+from+(k-1)*wide
    F.button(ui,x,y+3,wide-4,tall-10,"",function() W.change(function(b) o.write(b,v[1]) end) end,now==v[1] and "red" or "dark",
     o.name.."   ·   "..v[2]..(row and row.value and "\n"..T("play.against",o.values[1][2],W.explain(row.value)) or "").."\n"..o.tip).answer=row and row.value and W.answer(row.value,{notes=o.tip},nil,nil,"play.against",o.values[1][2]) or nil
    local has=k>1 and text~=""
    -- A long word gets smaller letters before it loses its end.
    local size=F.width(v[2],12)<=wide-8 and 12 or F.width(v[2],11)<=wide-8 and 11 or 10
    local room=wide-(size==10 and 5 or 8)
    F.text(ui,x+(wide-4-room)/2,y+(has and 5 or 3),room,has and 16 or tall-10,F.fit(v[2],size,room),now==v[1] and "FFE28A" or "EFE8DA",size,"CENTER")
    if has then F.text(ui,x+2,y+20,wide-8,16,text,color,12,"CENTER") end
   end
  else
   local row=by["o"..o.key]
   seen[#seen+1]=row
   local on=o.on(S.sheet)
   local text,color=note(row)
   local why=o.needs and o.needs(S.sheet)
   if why then text,color=T(why),F.dim end
   F.check(ui,X0+10,y,w-26,tall-4,o.name,on,function() W.change(function(b) o.put(b,not on) end) end,
    o.name.."\n"..o.tip..(row and row.value and "\n"..T("prep.brings",W.explain(row.value)) or ""),o.spell and {spell=o.spell} or nil,text,color).answer=row and row.value and W.answer(row.value,{from=o.name,notes=o.tip},nil,nil,"prep.brings") or nil
  end
  y=y+tall
 end
 B.look(seen)
 F.scroll(ui,X0+w-9,Y+38,y-Y-42,R.first,shown,#list,function(step) R.first=R.first+step end)
end
function R.draw(ui,X0,Y,w,h)
 fight(ui,X0,Y,LEFT,h)
 play(ui,X0+LEFT+8,Y,w-LEFT-8,h)
end
