-- The page "Combat": what the sheet is worth in each fight, where its damage comes from and what
-- would raise it. For a class without an engine it is the page "Rôle": what counts, and how it is compared. F.model() only reads finished results. The fights that are not chosen are
-- simulated by a worker of their own while the page is open, on a copy of the settings.
local S,M=DeltaSim,DeltaSimProfiles
local N,X,T=S.native,S.context,S.text
local fmt,floor,max,min=string.format,math.floor,math.max,math.min
local F={}
S.fight=F
local function combat() return InCombatLockdown() or UnitAffectingCombat("player") end
local comma,whole=S.comma,S.whole
local function one(n) return comma((fmt("%.1f",n):gsub("%.0$",""))) end
-- A margin at 95 %, never written as zero.
local function within(margin) return comma(fmt("± %.1f",max(.1,margin))) end
-- Turns the green hills into neutral ground, for what is neither solo, dungeon nor raid.
local GREY="E6A0FF"
local function letters(text) return select(2,text:gsub("[^\128-\191]","")) end
local function length(seconds)
 local m,s=floor(seconds/60),seconds%60
 return m==0 and T("fight.seconds",s) or s==0 and T("fight.minutes",m) or T("fight.both",m,s)
end
local function who(c)
 if S.measure=="heal" then return T(S.sheet and S.sheet.options.group and "fight.healGroup" or "fight.healOne") end
 if c.key=="solo" or c.key=="beta" then return T("fight.monster") end
 if c.key~="custom" then return T("fight.boss",c.level) end
 local boss=c.targets==1 and c.boss and DeltaSimSources.bosses[c.boss]
 return boss and boss[1] or c.targets>1 and T("fight.many",c.targets,c.level) or T("fight.one",c.level)
end
local function keys(current)
 if current=="beta" then return {"beta"} end
 local list={"solo","dungeon","raid"}
 if current=="custom" or DeltaSimDB.customContext then list[4]="custom" end
 return list
end
-- The settings of a fight, on a copy. DeltaSimDB only changes when the player clicks.
local settings=X.settings

-- ---- finished numbers. Each belongs to one profile, one count of fights and one seed.
local known,measured={},{}
-- Fights already played for a profile that has no final number yet: {profile, play, seed, acc, result}.
local begun={}
local FIRST,WEIGH=20,24 -- a first number for a fight, a first idea of what would help
local taken,heard
local function matches(q,p) return q.n==DeltaSimDB.iterations and q.seed==S.seed and S.same(q.profile,p) end
local function find(list,p) for _,q in ipairs(list) do if matches(q,p) then return q end end end
local function remember(p,r)
 table.insert(known,1,{profile=p,n=r.iterations,seed=S.seed,dps=r.dps,stdev=r.stdev,abilities=r.abilities,dry=r.dry,beside=r.beside})
 known[9]=nil
end
local function hold(p,make)
 S.seed=S.seed or math.floor((time() or 1)%100000)+1
 for _,q in ipairs(begun) do if q.seed==S.seed and S.same(q.profile,p) then return q end end
 if not make then return end
 local ahead=S.worth.fights(p,DeltaSimDB.iterations)
 local q={profile=p,play=M.copy(p),seed=S.seed,acc=ahead and M.copy(ahead) or {}}
 table.insert(begun,1,q);begun[9]=nil
 return q
end
-- A number that still moves: the fights played so far.
local function rough(p)
 local q=hold(p)
 local r=q and q.result
 return r and {dps=r.dps,stdev=r.stdev,n=r.iterations,iterations=r.iterations,abilities=r.abilities,dry=r.dry,beside=r.beside,preview=true} or nil
end
-- The number of the chosen fight stays on its tile once another one is chosen.
local function harvest()
 local last=S.last
 if last and last~=taken then taken=last;remember(last.profile,last.result) end
end
-- S.changed forgets the weights. Kept here with their profile, they come back with it.
local function weighed(p)
 local w=S.weights
 if w and w~=heard then
  heard=w
  -- A better measure of the same sheet takes the place of the first one.
  for j=#measured,1,-1 do if matches(measured[j],p) then table.remove(measured,j) end end
  table.insert(measured,1,{profile=p,n=w.wanted or w.n,fights=w.n,rough=w.rough,seed=S.seed,rows=w});measured[7]=nil
 end
 return find(measured,p),#measured>0
end

-- The weights of this very sheet in this very fight, for Exchange.lua. Nil until they are measured.
function F.weights()
 local q=S.live and S.sheet and not S.ep and weighed(S.profile())
 return q and not q.rough and q.rows or nil
end

-- ---- the worker. The engine has one random stream: this work gives way to every other, and a
-- series cut in the middle of a fight is thrown away, never taken up again.
local worker=CreateFrame("Frame")
local opened,awake,fresh,job,tried,sheet,failed,asked
-- lacking: a fight without any number, or no idea yet of what would help. The total of the window lets that go first.
local lacking
local function rest() awake,lacking=nil,nil;worker:SetScript("OnUpdate",nil) end
function F.hungry() return opened and awake and lacking or false end
local function ready()
 if S.ep or not S.engine or not S.live or not S.sheet or S.stale or not S.beta.plays() then return end
 local p=S.profile()
 return not p.error and p or nil
end
local function further(have,want,steps)
 for _,n in ipairs(steps) do if have<n then return min(n,want) end end
 return want
end
-- One statistic more at a time: two hundred fights settle what can be settled, whatever the total asks for.
local function enough() return min(DeltaSimDB.iterations,200) end
local function weigh(p,n)
 local q=hold(p,true)
 q.others=q.others or {}
 local jobs,kept={},{}
 -- The total of the window played this very profile: its fights serve again.
 local last=S.last
 local total=last and S.same(last.profile,p) and last.result.samples
 q.base=total and #total>=n and total or nil
 if not q.base and (q.acc.n or 0)<n then jobs[1],kept[1]=q.play,q.acc end
 for j,other in ipairs(S.variants(p)) do
  local one=q.others[j] or {acc={}}
  q.others[j]=one
  if (one.acc.n or 0)<n then jobs[#jobs+1],kept[#kept+1]=other,one.acc end
 end
 return {weights=true,profile=p,hold=q,n=n,part=0,advance=S.makeSeries(jobs,n,nil,nil,nil,nil,kept)}
end
local function stoppedFor(p) return asked and matches(asked,p) end
-- What the page still lacks, the most visible first: a number for each fight, what would help most, then precision.
-- first: only what has nothing to show yet.
local function start(first)
 local p=ready()
 if not p then return end
 local n,current=DeltaSimDB.iterations,X.current().key
 local list={}
 for _,key in ipairs(keys(current)) do
  local other=key~=current and M.build(S.sheet,settings(key,current))
  if other and not other.error and not find(known,other) and not (failed and matches(failed,other)) then
   local q=hold(other,true)
   list[#list+1]={key=key,profile=other,hold=q,have=q.result and q.result.iterations or 0}
  end
 end
 local function play(t,upto)
  t.n,t.part=upto,0
  t.advance=S.makeSeries({t.hold.play},max(upto,t.hold.acc.n or 0),nil,nil,nil,nil,{t.hold.acc})
  return t
 end
 for _,t in ipairs(list) do if t.have==0 then return play(t,min(FIRST,n)) end end
 local q=weighed(p)
 local open=not stoppedFor(p) and not (failed and matches(failed,p))
 if open and not q then return weigh(p,min(WEIGH,n)) end
 if first then return end
 if open and q.rough then return weigh(p,further(q.fights,enough(),{WEIGH,60})) end
 for _,t in ipairs(list) do return play(t,further(t.have,n,{FIRST,60,200,500})) end
end
-- The chosen fight goes through the common calculation, once: a player who stops it is obeyed,
-- whoever started it. S.changed makes a new snapshot of the sheet each time.
local function attempt(p) sheet=S.snapshot;tried=p and {profile=p,n=DeltaSimDB.iterations,seed=S.seed} end
-- Another background search (Goals.lua, Bench.lua, Worth.lua) stopped in the middle of a fight.
local function held(other) return other and other.holding end
-- Escape and combat hide the window without leaving the page. The next drawing wakes the worker.
local function hidden() return S.frame and not S.frame:IsShown() end
local function finish(res)
 if job.weights then
  local samples,q={},job.hold
  for j,one in ipairs(q.others) do samples[j]=one.acc.samples end
  local rows=S.weigh(q.base or q.acc.samples,samples,job.n)
  rows.wanted,rows.rough=DeltaSimDB.iterations,job.n<enough() or nil
  S.weights=rows;weighed(job.profile)
 else
  local r=res[1]
  job.hold.result=r
  if r.iterations>=DeltaSimDB.iterations then
   remember(job.profile,r)
   for j,q in ipairs(begun) do if q==job.hold and not q.others then table.remove(begun,j);break end end
  end
 end
end
local function tick()
 if combat() or hidden() then job=nil;rest();return end
 if S.engaged() or S.planner.running or held(S.goals) or held(S.bench) or held(S.worth) then
  job=nil
  if S.busy and not S.comparing and sheet~=S.snapshot then attempt(ready()) end
  return
 end
 -- The total of the chosen fight stands between two fights while the page looks for its first numbers.
 local waiting=S.busy
 if fresh and not waiting then
  fresh=nil
  local p=ready()
  if not p then job=nil;rest();return end
  harvest()
  if (not S.results or S.results.iterations~=DeltaSimDB.iterations) and not (tried and matches(tried,p) and not S.interrupted) then
   lacking=true;S.simulate(false,true,true);attempt(p);return
  end
 end
 if not S.auto.idle() then
  if job then job=nil;S.Draw() end
  return
 end
 -- A series short enough to start and end between two frames leaves only this trace.
 if job and job.turn~=S.turn then job=nil end
 if not job then
  job=start(waiting)
  if not job then
   lacking=nil
   if not waiting then rest() end
   return
  end
  S.Draw()
 end
 local ok,res,part=job.advance(DeltaSimDB.budget or 5)
 job.turn=S.turn
 if ok and not res then job.part=part;S.updateProgress(part);return end
 if ok then finish(res)
 else F.lastError,failed=tostring(res),{profile=job.profile,n=DeltaSimDB.iterations,seed=S.seed} end
 job=nil
 S.Draw()
end
local function update()
 local ok,why=pcall(tick)
 if not ok then F.lastError=tostring(why);job=nil;rest() end
end
local function wake()
 fresh=true
 if not awake and not combat() then awake,lacking=true,true;worker:SetScript("OnUpdate",update) end
end
function F.open()
 if not opened then opened=true;tried,sheet=nil,nil end
 wake()
end
function F.close() opened,job=nil,nil;rest() end
worker:RegisterEvent("PLAYER_REGEN_ENABLED")
worker:SetScript("OnEvent",function() if opened then wake() end end)

-- ---- the model
local function stop() S.stop(T("essential.cancelled")) end
-- The measure of the statistics starts by itself. A player who stops it is obeyed until the next click.
local function halt()
 local p=ready()
 if p then asked={profile=p,n=DeltaSimDB.iterations,seed=S.seed} end
 job=nil;S.Draw()
end
local function again() asked,failed=nil,nil;if S.weighing then S.stop() end;wake();S.Draw() end
local function lab(room) return function() S.essential.lab(room) end end
local function rules(m)
 -- At his own level, one fight only and nothing to prepare: his pieces, and the talents to come.
 if S.beta.on() then
  local go=F.ways()
  m.rules={go.items,go.road};return
 end
 for _,room in ipairs({"target","prep","talents","sets"}) do m.rules[#m.rules+1]={label=T("room."..room),tip=T("room."..room).."\n"..T("room."..room.."Tip"),run=lab(room)} end
end
-- Eight lines at most, the last one for everything else. The whole numbers written beside the bars
-- add up to the whole total, each less than one away from its own value.
local function lines(list,total)
 table.sort(list,function(a,b) if a.value~=b.value then return a.value>b.value end return a.name<b.name end)
 local out,rest={},total
 for j=1,#list>8 and 7 or #list do out[j]=list[j];rest=rest-list[j].value end
 if #list>8 then
  local tip={T("fight.others")}
  for j=8,min(#list,19) do tip[#tip+1]=list[j].name.."   "..one(list[j].value) end
  out[8]={name=T("fight.others"),value=rest,others=true,tip=table.concat(tip,"\n")}
 end
 local left,order=floor(total+.5),{}
 for j,b in ipairs(out) do b.shown=floor(b.value);left=left-b.shown;order[j]=b;b.place=j end
 table.sort(order,function(a,b)
  local u,v=a.value-a.shown,b.value-b.shown
  if u~=v then return u>v end
  return a.place<b.place
 end)
 for j=1,left do if order[j] then order[j].shown=order[j].shown+1 end end
 for _,b in ipairs(out) do b.text=b.shown==0 and "< 1" or whole(b.shown) end
 return out
end
local swings={["Main Hand"]=true,["Off Hand"]=true,["Pet Attack"]=true,["Demon Attack"]=true,Hawk=true}
local function sources(r)
 -- The bars are damage, whatever the number of the fight counts (S.measure).
 local damage=r.beside and r.beside.damage and r.beside.damage.mean or r.dps
 local ask=S.damageIcons(S.sheet)
 local list,sum={},0
 for _,v in pairs(r.abilities) do sum=sum+v.dps end
 for key,v in pairs(S.sources(r.abilities)) do
  if v.dps>0 then
   local visual=ask(key)
   local name,extra=S.sourceName(key,visual)
   local parts={}
   for _,q in ipairs({{v.casts,swings[key] and "swing" or "cast"},{v.crits,"crit"},{v.miss,"miss"},{v.dodge,"dodge"},{v.ticks,"tick"}}) do
    if q[1]>=.05 then parts[#parts+1]=T("fight."..q[2]..(not S.many(q[1],1.95) and "" or q[2]=="miss" and "es" or "s"),one(q[1])) end
   end
   local tip={}
   if #parts>0 then tip[1]=T("fight.each",table.concat(parts,", ")) end
   if extra then tip[#tip+1]=T("fight.extra") end
   tip[#tip+1]=T(r.preview and "fight.rough" or "fight.average",r.n or r.iterations)
   -- Fights of different lengths: the engine averages the total by fight and the sources by second.
   list[#list+1]={name=name,key=key,value=v.dps*damage/sum,native=table.concat(tip,"\n"),item=not visual.spell and visual.id or nil,spell=not visual.picture and visual.spell or nil,icon=visual.picture or visual.icon}
  end
 end
 local out=lines(list,damage)
 for _,b in ipairs(out) do
  if not b.others then
   b.native=T("fight.share",b.text,one(100*b.value/damage)).."\n"..b.native
   b.tip=b.name.."\n"..b.native
  end
 end
 return out
end
local function note(c,r)
 -- What real players of his class did beside the same estimate (docs/AVANT-60.md).
 if c.key=="beta" then
  local real=S.beta.crowd(r and r.dps)
  return T(S.mana and S.mana.caster and "beta.noteCast" or S.mana and S.mana.hunter and "beta.notePet" or "beta.note")..(real and " "..real or "")
 end
 if S.measure=="heal" then return T("fight.noteHeal") end
 local far=S.mana and (S.mana.caster or S.mana.hunter and S.sheet.options.style~="sv_melee")
 -- A cat can say that he is not behind his target (DruidCat.lua).
 local aside=S.sheet and S.sheet.options and S.sheet.options.place or c.key~="solo" and c.front
 if c.key~="solo" then
  local holds=S.mana and S.mana.aims and S.roles.now.side=="hold"
  local text=holds and T(c.targets>1 and "fight.noteHoldMany" or "fight.noteHold",c.targets) or c.targets>1 and T("fight.noteMany",c.targets) or T(far and "fight.noteFar" or aside and "fight.noteAside" or "fight.note")
  text=c.pause and T("fight.notePause",text,c.pause) or T("fight.noteNonstop",text)
  -- What a class pays beside its mana, that no fight counts.
  return S.mana and S.mana.toll and text.." "..T(S.mana.toll(S.sheet,c.targets)) or text
 end
 local text=T(far and "fight.noteSoloFar" or aside and "fight.noteSoloAside" or "fight.noteSolo")
 if not c.raidBuffs and not c.raidDebuffs then return text end
 return text.." "..T(not c.raidDebuffs and "fight.noteBuffs" or not c.raidBuffs and "fight.noteDebuffs" or "fight.noteBoth",(select(3,S.context.helped())))
end
local function describe(c,t,why)
 local span=c.variation and c.variation>0
 local heals=S.measure=="heal" -- nobody to strike: neither armor nor debuffs
 local tip={t.label,heals and T("fight.duringRange",who(c),length(c.duration),c.variation) or who(c)..", "..T(span and "fight.armorRange" or "fight.armor",whole(c.armor),length(c.duration),c.variation)}
 if c.pause then tip[#tip+1]=T("fight.pause",c.pause) end
 if c.follow then tip[#tip+1]=T("fight.follow") end
 if c.biomes then tip[#tip+1]=T("biome.context",c.biomes) end
 if why then tip[#tip+1]=why
 elseif not t.value then tip[#tip+1]=T(t.busy and "fight.computing" or t.on and not S.busy and "fight.asked" or "fight.waiting")
 elseif t.rough then tip[#tip+1]=T("fight.rough",t.n)
 else tip[#tip+1]=(t.aim and T("fight.number."..t.aim) or S.texts["fight.number"]):format(t.text,within(t.margin),t.n) end
 tip[#tip+1]=T(c.raidBuffs and "context.withBuffs" or "context.noBuffs")
 if not heals then tip[#tip+1]=T(c.raidDebuffs and "context.withDebuffs" or "context.noDebuffs") end
 tip[#tip+1]=T(t.on and "fight.chosen" or "fight.choose")
 return table.concat(tip,"\n")
end
local function tile(key,c,current,r,why)
 local on=key==current
 local running=S.busy and not S.comparing and not S.weighing
 local t={key=key,label=T(key=="custom" and "context.own" or "context."..key),on=on,land="land_"..((key=="custom" or key=="beta") and "solo" or key),tint=key=="custom" and GREY or nil,
  lines={who(c),length(c.duration)..((c.raidBuffs or c.raidDebuffs and S.measure~="heal") and " · "..T("fight.helped") or "")}}
 if r then t.value,t.n,t.margin,t.rough=r.dps,r.n or r.iterations,1.96*r.stdev/math.sqrt(r.n or r.iterations),r.preview end
 -- A tank who chose nothing is judged in one fight on how long he holds, in another on his damage: each number has its own unit.
 local aim=S.measure=="heal" and S.measure or S.mana and S.mana.aims and S.roles.now.side=="hold" and S.mana.aim(c)
 t.aim=aim and aim~="damage" and aim or nil
 if t.aim then t.unit=T(aim=="hold" and "unit.time" or "unit."..aim) elseif aim then t.unit="DPS" end
 t.text=t.value and S.figure(t.value,t.aim=="hold")
 if on and running and not r then t.busy,t.part=true,S.progress or 0
 elseif not on and not r and job and job.key==key then t.busy,t.part=true,job.part
 elseif on and not r and not why and not S.busy then t.locked=T("fight.todo") end
 t.tip=describe(c,t,why)
 t.run=function()
  if on then return end
  if key=="custom" then if not X.restore() then return end elseif not X.apply(key) then return end
  if not S.profile().error then S.simulate(false,true,true) end
 end
 return t
end
local function tiles(m,current,r)
 for j,key in ipairs(keys(current.key)) do
  local c,found=current,r
  if key~=current.key then
   local d=settings(key,current.key)
   c=X.describe(d,S.sheet,S.live.level);c.key=key
   local p=not m.blocked and M.build(S.sheet,d)
   found=p and (find(known,p) or rough(p)) or nil
  end
  m.contexts[j]=tile(key,c,current.key,found,m.blocked and m.blocked.text[1])
 end
 -- One fight alone: its tile says all of it, and this line what the page is for.
 m.sub=current.key=="beta" and T("fight.sub") or T("fight.during",who(current),length(current.duration))
end
local function gains(m,p)
 local g={title=T("fight.gains"),rows={}}
 m.weights=g
 if S.busy and S.weighing then
  g.busy,g.part,g.text,g.label,g.run=true,S.progress or 0,T("fight.weighing"),T("home.stop"),stop
  return
 end
 local q,before=weighed(p)
 if not q then
  if job and job.weights then
   g.busy,g.part,g.text,g.label,g.run=true,job.part,T("fight.weighing"),T("home.stop"),halt
   return
  end
  -- The page measures this by itself once its first numbers are there: nothing to click meanwhile.
  if awake and not stoppedFor(p) then
   g.busy,g.part,g.text,g.label,g.run=true,job and job.part or S.progress or 0,T("fight.gainsNext"),T("home.stop"),halt
   return
  end
  g.old=before
  g.text,g.label,g.tip=T(before and "fight.again" or "fight.first"),T(before and "fight.redo" or "fight.run"),T("fight.gainsTip",S.statistics()+1,enough())
  g.run=again
  return
 end
 g.rough=q.rough
 local all={}
 for j,w in ipairs(q.rows) do
  local by=w.by or w.unit=="%" and 1 or 10
  local v,margin=w.value*by,w.margin*by
  local row={name=S.texts["fight.gain."..w.name] or by.." "..w.name,value=v,margin=margin,place=j}
  local number=S.written(fmt("%+.1f",v))
  if v==0 and margin==0 then row.state,row.rank,row.text="zero",3,T("fight.zero")
  elseif math.abs(v)<=margin then row.state,row.rank,row.text="unsure",2,T("fight.unsure")
  else row.state,row.rank,row.text=v>0 and "up" or "down",v>0 and 1 or 4,math.abs(v)<.05 and S.written(T("fight.tiny")) or number end
  -- A sentence for the role whose engine is one of two, for the class, or for everybody.
  local what=S.measure and S.texts["fight.what."..w.name.."."..S.measure] or S.mana and S.mana.key and S.texts["fight.what."..w.name.."."..S.mana.key] or S.texts["fight.what."..w.name.."."..S.class.key] or S.texts["fight.what."..w.name]
  row.tip=row.name.."\n"..(what and what.."\n" or "")..(row.state=="zero" and T("fight.zeroTip") or T("fight.gainTip",row.name,number,"± "..S.written(fmt("%.1f",max(.1,margin)))))
   ..(row.state=="unsure" and "\n"..T("fight.unsureTip") or "").."\n"..T("fight.gainFor",q.fights)
  all[j]=row
 end
 table.sort(all,function(a,b)
  if a.rank~=b.rank then return a.rank<b.rank end
  if a.value~=b.value then return a.value>b.value end
  return a.place<b.place
 end)
 for j=1,min(4,#all) do g.rows[j]=all[j] end
end
-- What is worn has one number wherever it stands, the one with the most fights (Worth.lua): the bottom of the page and the character
-- window show it too.
local function agreed(r)
 local worn=r and not S.workshop.trying() and S.worth()
 if not worn or worn.rough or worn.n<=(r.n or r.iterations) then return r end
 return {dps=worn.dps,n=worn.n,stdev=worn.margin*math.sqrt(worn.n)/1.96}
end
local function simulated(m,p)
 local current=X.current()
 harvest()
 local r=S.results
 if not r or r.preview then r=find(known,p) or r end
 tiles(m,current,agreed(r))
 m.from,m.note=T("fight.from"),note(current,r)
 -- When the mana is nearly gone: from there on, the fight lives on what comes back.
 if r and r.dry then m.note=m.note.." "..T("fight.dry",length(floor(r.dry+.5))) end
 -- What real raiders do of it, when the four lines of the note have room left: the tooltip of the number always says it.
 local real=current.key=="raid" and current.targets==1 and S.beta.crowd(r and r.dps,true)
 if real and letters(m.note)+letters(real)<200 then m.note=m.note.." "..real end
 if r then m.total,m.rough,m.bars=r.dps,r.preview,sources(r)
 elseif S.busy and not S.comparing then m.empty={text=S.weighing and T("fight.coming") or T("fight.running",DeltaSimDB.iterations),label=T("home.stop"),run=stop,busy=true}
 else m.empty={text=T("fight.none"),label=T("fight.run"),run=function() if S.busy then S.stop() end;S.simulate(false,true,true) end} end
 gains(m,p)
 rules(m)
end
-- What no statistic says of a class or of a role, when it was written: "role.DRUID.cat.tip", and ".tip20" for who is not
-- level 20 yet.
local function advised(groups,key)
 local tip=key..".tip"
 for _,level in ipairs({40,20,10}) do if S.live.level<level and S.texts[key..".tip"..level] then tip=key..".tip"..level end end
 if S.texts[tip] then groups[#groups+1]={word=T("role.tip"),text=T(tip)} end
end
-- Where to go from the page of a role, or from that of a class that waits for level 60.
local function ways()
 return {items={label=T("fight.levelItems"),tip=T("home.pickText"),run=function() S.essential.navigate(1) end},
  places={label=T("fight.levelPath"),tip=T("home.searchText"),run=function() S.essential.navigate(2) end},
  road={label=T("room.talents"),tip=T("room.talentsRoadTip"),run=lab("talents")},
  -- His class fights at his level, and he has not asked for it yet (Beta.lua).
  dps=S.beta.possible() and not S.beta.on() and {label=T("beta.try"),tip=T("beta.tryTip"),run=function() S.beta.set(true) end} or nil}
end
F.ways=ways
-- What a Hunter shoots with beside his bow brings more than most pieces: no quiver in his bags, or ammunition that the shops
-- beat at his level. The rule itself when the client does not say, nothing when both are fine.
local function shots()
 local mine=S.class.ammo and DeltaSimCharacter.Shots()
 if not mine then return end
 local lines,sold={},0
 if mine.quiver==false then lines[1]=T("fight.noQuiver") end
 for _,step in ipairs(S.class.shop) do if S.live.level>=step[1] then sold=step[2] end end
 local now=S.class.ammo[mine.ammo]
 if now and now<sold then lines[#lines+1]=T("fight.ammo",S.facts.number(now),S.facts.number(sold)) end
 if #lines==0 and (mine.quiver==nil or not now) then lines[1]=T("fight.quiver") end
 return lines[1] and table.concat(lines," ")
end
-- Below level 60 no fight is simulated, and no number stands here: how far the fights are, what counts for this class
-- meanwhile and what is good to know of it. Classes that have roles read the same on the page of theirs (played).
local function early(m)
 m.sub=T("fight.levelSub")
 m.band={title=T("fight.levelTitle"),part=S.live.level/60,at=T("fight.levelAt",S.live.level),text=T("fight.levelThen")}
 local go=ways()
 local known={title=T("fight.counts"),groups={},how=T("role.how"),text={T("fight.colors"),go.dps and T("beta.offer") or S.beta.hint() or T("fight.levelNow"),not go.dps and S.beta.hint() and T("fight.levelNow") or nil},actions={go.items,go.places,go.road,go.dps}}
 for _,side in ipairs(S.path.ways()) do
  local names=S.path.names(side)
  if #names>0 then known.groups[#known.groups+1]={word=S.path.word(side),text=(table.concat(names,", "):gsub("^%l",string.upper))} end
 end
 local shoots=shots()
 if shoots then known.groups[#known.groups+1]={word=T("fight.shots"),text=shoots} end
 -- Neither a Hunter nor a Rogue has roles: what is good to know follows the way he fights.
 local way=S.path.strikes() or S.path.dagger() and "dagger"
 advised(known.groups,"role."..S.class.key..(way and "."..way or ""))
 m.known=known
end
-- What each statistic of the outfit brings, then what a little more of it would. Weapons and percentages count one by one,
-- the other statistics by ten. A role gives a percentage the worth of its rating (Roles.lua): the rating alone is told. Past
-- its cap a rating is worth less, or nothing.
local function worths(p,name)
 local ep,list,all=S.ep,{},{}
 for _,q in ipairs(ep.parts(p)) do
  local label=ep.labels[q.key] or q.key
  local cap=q.cap and "\n"..(q.now<q.cap and T("points.capAhead",one(q.now),one(q.cap)) or q.weight>0 and T("points.capLess",one(q.now),one(q.cap),comma(fmt("%.2f",q.weight)),comma(fmt("%.2f",q.full)))
   or T("points.capFull",one(q.now),one(q.cap))) or ""
  if q.value>0 then
   list[#list+1]={name=label,key=q.key,value=q.value,mark=q.cap and T("points.mark",one(q.now),one(q.cap)),tip=label.."\n"..T("fight.scoreShare",one(q.amount),comma(fmt("%.2f",q.value/q.amount)),one(q.value),one(100*q.value/max(1,p.score)))..cap}
  end
  if not ep.percent[q.key] then
   local single=S.texts["fight.score."..q.key]
   local gain=q.ten or q.weight*(single and 1 or 10)
   label=single or T("fight.scoreTen",label)
   if gain>0 then all[#all+1]={name=label,value=gain,state="up",text="+"..one(gain),tip=label.."\n"..T("fight.scoreGain",one(gain),name)..cap} end
  end
 end
 table.sort(all,function(a,b) if a.value~=b.value then return a.value>b.value end return a.name<b.name end)
 local best={}
 for j=1,min(4,#all) do best[j]=all[j] end
 return list,best
end
-- The other method: a sum of statistics, for the classes that have weights.
local function score(m,p)
 local ep=S.ep
 local active=ep.profile()
 m.title,m.sub,m.unit=T("fight.scoreTitle"),T("fight.scoreSub"),T("fight.points")
 m.blocked={code="score",title=m.title,text={T("fight.scoreNote")}}
 m.from,m.note,m.total=T("fight.scoreFrom"),p.error or T("fight.scoreNote"),p.score
 for j,q in ipairs(S.roles.now and S.roles.now.profiles or S.class.profiles) do
  local on=q==active
  m.contexts[j]={key=q.key,label=q.name,on=on,value=on and p.score or nil,land="land_solo",tint=GREY,
   locked=q.description,lines=on and {q.description,T("fight.scoreOn")} or {"",T("fight.scoreOff")},
   tip=q.name.."\n"..T("fight.scoreTip"),run=function() if not on then ep.select(q) end end}
 end
 local list,best=worths(p,active.name)
 m.bars=lines(list,p.score)
 m.weights={title=T("fight.scoreGains"),rows=best}
 m.rules={{label=T("room.pieces"),tip=T("room.piecesTip"),run=lab("pieces")},
  {label=T("fight.scoreRule0"),tip=T("fight.scoreRuleTip0"),run=function() S.toggleMode(false);if not S.ep and not S.profile().error then S.simulate(false,true,true) end end}}
end
-- The role of a class that nothing simulates. One tile for each, then what counts for the chosen one: its statistics
-- by side, or at level 60 the points of its published weights.
local grounds={kill="land_raid",hold="land_dungeon",heal="land_solo"}
local function played(m,p)
 local R=S.roles
 local now=R.now
 m.title,m.sub=T("fight.title"),T("role.why."..R.why)
 for j,role in ipairs(R.list) do
  local on=role==now
  local text="role."..S.class.key.."."..role.key
  m.contexts[j]={key=role.key,label=role.name,on=on,land=grounds[role.side],locked=T("role.side."..role.side),lines={T(text..".1"),T(text..".2")},tip=R.about(role),run=function() R.choose(role.key) end}
 end
 local go=ways()
 local items,places,road=go.items,go.places,go.road
 if S.ep and not p.error then
  local active=S.ep.profile()
  for _,t in ipairs(m.contexts) do if t.on then t.value=p.score end end
  m.unit=T("points.unit")
  m.blocked={code="score"}
  m.from,m.note,m.total=T("fight.scoreFrom"),T("fight.scoreNote"),p.score
  local list,best=worths(p,active.name)
  m.bars=lines(list,p.score)
  m.weights={title=T("fight.scoreGains"),rows=best}
  for _,q in ipairs(R.variants() or {}) do m.rules[#m.rules+1]=q end
  if #m.rules>0 then m.rulesTitle=T("set.weights") else m.rules={road,places} end
  return
 end
 local known={title=T("role.counts",now.name),groups={},text={},actions={items,places,road,go.dps}}
 for _,side in ipairs(now.ways) do
  if side~="rest" then
   local names=R.names(now,side)
   if #names>0 then known.groups[#known.groups+1]={word=S.path.word(side),text=(table.concat(names,", "):gsub("^%l",string.upper))} end
  end
 end
 advised(known.groups,"role."..S.class.key.."."..now.key)
 known.how=T("role.how")
 known.text={T("role.colors"),go.dps and T("beta.offer") or S.beta.hint() or S.beta.answer() and T("role.noFight."..S.beta.answer()) or T("role.noFight"),T(R.fights(now) and "role.fightsLater" or S.live.level==60 and (#now.profiles>0 and "role.pointsOff" or "role.noPoints") or #now.profiles>0 and "role.pointsLater" or "role.noPointsLater")}
 m.known=known
end
function F.model()
 local m={title=T("fight.title"),sub="",unit=T("fight.unit"),contexts={},bars={},weights={rows={}},rules={}}
 if not S.live or not S.sheet then
  m.blocked={code="read",title=T("fight.missing"),text={T("fight.unread")},actions={{label=T("fight.read"),run=function() S.read() end}}}
  return m
 end
 if not S.engine then played(m,S.profile());return m end
 local _,_,refusal=S.method()
 if refusal then early(m);return m end
 local p=S.profile()
 if S.ep then score(m,p);return m end
 if not p.error then simulated(m,p);return m end
 local talents=S.sheet.needsTalents and not next(S.sheet.talents)
 m.blocked={code="sheet",title=T("fight.missing"),text={p.error},actions={{label=T(talents and "action.talents" or "action.fix"),run=lab(talents and "talents" or "pieces")}}}
 tiles(m,X.current())
 rules(m)
 return m
end

-- ---- the drawing, for a rectangle of 780 by 508
local TILE,LEFT,RIGHT,TOP,ROW=122,420,336,138,31
local gold="FFCB3C"
local function drawTile(ui,t,x,y,w,unit)
 N.well(ui,x,y,w,TILE,t.on)
 N.stretch(ui,"skin4",t.land,x+2,y+TILE-62,w-4,60,t.tint,t.on and .95 or .7)
 N.text(ui,x+8,y+7,w-16,24,t.label,t.on and N.gold or N.ink,16,"CENTER")
 -- Gold alone would not tell the chosen fight to everyone.
 if t.on then for _,side in ipairs({-1,1}) do N.stretch(ui,"skin6","dot",x+w/2+side*(letters(t.label)*5+17)-4,y+15,8,8,N.gold) end end
 if t.value then
  local number=(t.key=="beta" and "≈ " or "")..(t.text or whole(t.value))
  N.text(ui,x+8,y+29,w-16,40,number,t.rough and N.dim or N.ink,30,"CENTER")
  local side=N.width(number,30)/2+9
  N.text(ui,x+w/2+side,y+42,w/2-side-4,22,N.fit(t.unit or unit,12,w/2-side-4),N.dim,12)
 elseif t.busy then N.timer(ui,x+w/2-70,y+43,140,12,t.part,true)
 else N.text(ui,x+8,y+34,w-16,28,t.locked or T("fight.wait"),N.dim,15,"CENTER") end
 for j=1,2 do local size=N.width(t.lines[j],14)<=w-14 and 14 or 12;N.text(ui,x+6,y+52+j*20,w-12,20,N.fit(t.lines[j],size,w-14),N.ink,size,"CENTER") end
 ui.hit(x,y,w,TILE,t.run,t.tip)
end
local function drawBars(ui,x,y,m)
 N.text(ui,x,y,300,26,m.from,N.gold,17)
 if #m.bars>0 then N.text(ui,x+300,y+4,LEFT-300,22,m.rough and T("fight.estimate") or S.measure and S.measure~="heal" and "DPS" or m.unit,N.dim,12,"RIGHT") end
 local top,left=1,0
 for _,b in ipairs(m.bars) do top=max(top,b.value);if b.spell or b.item or b.icon then left=33 end end
 for j,b in ipairs(m.bars) do
  local at=y+30+(j-1)*ROW
  -- The picture of the spell, or of the weapon for its own blows. What is left over has none.
  if b.spell or b.item or b.icon then ui.icon(x,at+3,25,{id=b.item,icon=b.icon},b.spell) end
  local name,size=N.snug(b.name,14,190-left,10)
  N.text(ui,x+left,at,193-left,ROW,name,b.others and N.dim or N.ink,size)
  -- How far a rating is from its cap: what every player asks. The tooltip says what comes after.
  local room=190-left-N.width(b.name,size)
  local small=b.mark and (N.width(b.mark,12)<=room and 12 or N.width(b.mark,11)<=room and 11)
  if small then N.text(ui,x+90,at+1,100,ROW,b.mark,N.dim,small,"RIGHT") end
  N.nine(ui,"skin4","bar",x+196,at+7,172,17,{4,4},1)
  N.fill(ui,x+197,at+8,170*b.value/top,15,gold)
  N.text(ui,x+LEFT-48,at,48,ROW,b.text,N.ink,15,"RIGHT")
  ui.hit(x,at,LEFT,ROW,nil,b.tip,b.item,nil,b.spell).nativeTip=b.native
 end
 local e=m.empty
 if e then
  N.well(ui,x,y+30,LEFT,ROW*8-6)
  N.text(ui,x+30,y+80,LEFT-60,44,e.text,N.ink,15,"CENTER",2)
  N.button(ui,x+LEFT/2-80,y+146,160,38,e.label,e.run,e.busy and "dark" or "red")
 end
end
local function drawGains(ui,x,y,g,unit)
 N.text(ui,x,y,RIGHT-60,26,g.title,N.gold,17)
 if #g.rows>0 then N.text(ui,x+RIGHT-72,y+4,60,22,unit,N.dim,12,"RIGHT") end
 for j,row in ipairs(g.rows) do
  local at=y+30+(j-1)*47
  N.well(ui,x,at,RIGHT,42)
  local margin=row.margin and (row.state=="up" or row.state=="down")
  N.text(ui,x+12,at,190,42,row.name,N.ink,15)
  N.text(ui,x+RIGHT-(margin and 137 or 162),at,margin and 80 or 150,42,row.text,not g.rough and N.tone[row.state] or N.dim,(margin or row.state=="up") and 19 or 14,"RIGHT")
  if margin then N.text(ui,x+RIGHT-51,at,48,42,within(row.margin),N.dim,13) end
  ui.hit(x,at,RIGHT,42,nil,row.tip)
 end
 if g.text then
  N.well(ui,x,y+30,RIGHT,183)
  N.text(ui,x+22,y+48,RIGHT-44,76,g.text,N.ink,14,"CENTER",4)
  if g.busy then N.timer(ui,x+48,y+134,RIGHT-96,12,g.part,true) end
  N.button(ui,x+RIGHT/2-80,y+158,160,38,g.label,g.run,g.busy and "dark" or "red",g.tip or g.label)
 end
end
local function drawRules(ui,x,y,w,list,across,title)
 N.text(ui,x,y,w,26,title or T("fight.rules"),N.gold,17)
 local each=(w-8*(across-1))/across
 for j,q in ipairs(list) do N.button(ui,x+(j-1)%across*(each+8),y+30+floor((j-1)/across)*46,each,38,q.label,q.run,q.on and "red" or "dark",q.tip) end
end
-- What counts for a role, side by side, and how the pieces are compared.
local function drawKnown(ui,x,y,w,h,k)
 N.well(ui,x,y,LEFT,h)
 N.text(ui,x+16,y+10,LEFT-32,26,N.fit(k.title,17,LEFT-32),N.gold,17)
 local at=y+46
 for _,g in ipairs(k.groups) do
  local rows=N.rows(g.text,14,LEFT-136,6)
  N.text(ui,x+16,at,100,18,g.word,N.gold,13)
  N.text(ui,x+116,at,LEFT-132,rows*18+4,N.lay(g.text,14,LEFT-136,6),N.ink,14,nil,rows,true)
  at=at+rows*18+16
 end
 local side=x+w-RIGHT-6
 local wide=RIGHT+6
 N.well(ui,side,y,wide,h)
 N.text(ui,side+16,y+10,wide-32,26,k.how,N.gold,17)
 at=y+46
 for j,text in ipairs(k.text) do
  local rows=N.rows(text,14,wide-34,4)
  N.text(ui,side+16,at,wide-32,rows*18+4,N.lay(text,14,wide-34,rows),j==2 and N.ink or "E4DCCB",14,nil,rows,true)
  at=at+rows*18+16
 end
 local each=(wide-32-8)/2
 for j,q in ipairs(k.actions) do
  local whole=j==#k.actions and #k.actions%2==1
  N.button(ui,side+16+(j-1)%2*(each+8),y+h-100+floor((j-1)/2)*46,whole and wide-32 or each,38,q.label,q.run,j==1 and "red" or "dark",q.tip,14)
 end
end
-- How far level 60 is, in the place of the fights to choose.
local function drawBand(ui,x,y,w,b)
 N.well(ui,x,y,w,TILE)
 N.text(ui,x+20,y+10,w-40,28,b.title,N.gold,18,"CENTER")
 N.timer(ui,x+w/2-170,y+46,340,14,b.part)
 N.text(ui,x+w/2-170,y+63,340,22,b.at,N.dim,14,"CENTER")
 N.text(ui,x+20,y+87,w-40,24,b.text,N.ink,14,"CENTER")
end
local function drawBlocked(ui,x,y,w,h,b)
 N.well(ui,x,y,w,h)
 y=y+floor((h-34-14-#b.text*30-14-(b.part and 66 or 0)-42)/2)
 N.text(ui,x+30,y,w-60,34,b.title,N.gold,22,"CENTER")
 for j,text in ipairs(b.text) do N.text(ui,x+40,y+48+(j-1)*30,w-80,28,text,N.ink,15,"CENTER") end
 local at=y+48+#b.text*30+14
 if b.part then
  N.timer(ui,x+w/2-170,at+8,340,14,b.part)
  N.text(ui,x+w/2-170,at+28,340,24,b.at,N.dim,14,"CENTER")
  at=at+66
 end
 local each=210
 local left=x+w/2-(#b.actions*(each+12)-12)/2
 for j,q in ipairs(b.actions) do N.button(ui,left+(j-1)*(each+12),at,each,42,q.label,q.run,j==1 and "red" or "dark",q.tip) end
end
function F.draw(ui,x,y,w,h,m)
 local n=#m.contexts
 local each=(w-10*(n-1))/max(1,n)
 for j,t in ipairs(m.contexts) do drawTile(ui,t,x+(j-1)*(each+10),y,each,m.unit) end
 if m.band then drawBand(ui,x,y,w,m.band) end
 local side=x+w-RIGHT
 if m.known then drawKnown(ui,x,y+TOP,w,h-TOP-2,m.known);return end
 local b=m.blocked
 if b and b.code~="score" then
  local top,under=n>0 and TOP or 0,#m.rules>0 and 84 or 0
  drawBlocked(ui,x,y+top,w,h-top-under-2,b)
  if under>0 then drawRules(ui,x,y+h-under+14,w,m.rules,4) end
 else
  drawBars(ui,x,y+TOP,m)
  drawGains(ui,side,y+TOP,m.weights,m.unit)
  drawRules(ui,side,y+TOP+30+183+16,RIGHT,m.rules,2,m.rulesTitle)
  if m.note then N.text(ui,x,y+TOP+30+8*ROW+8,LEFT,min(4,math.ceil(letters(m.note)/50))*17+4,m.note,N.dim,14,nil,4) end
 end
 if opened then wake() end
end
