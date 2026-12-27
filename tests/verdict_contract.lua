-- The verdict contract on the examples, on live comparisons and through the main window.
-- Run by tests/display.py after a Rogue login, with `examples` loaded from verdict_examples.lua.
local S,M=DeltaSim,DeltaSimProfiles
local V,I,L=S.verdict,S.insights,S.loot
local known={}
for _,status in ipairs(V.statuses) do known[status]=true end
assert(#V.statuses==11)
local function near(a,b) return type(a)=="number" and type(b)=="number" and math.abs(a-b)<1e-9 end
local function check(got,want,where)
 for k,v in pairs(want) do
  if k=="absent" then
   for _,field in ipairs(v) do assert(got[field]==nil,where.." keeps "..field) end
  elseif k=="rows" then
   assert(#got.rows==#v,where.." rows "..#got.rows)
   for j,row in ipairs(v) do check(got.rows[j],row,where.." row "..j) end
  elseif type(v)=="table" then
   assert(S.same(got[k],v),where.." "..k.." : "..tostring(difference(got[k],v)))
  else
   assert(got[k]==v or near(got[k],v),where.." "..k.." : "..tostring(got[k]).." vs "..tostring(v))
  end
 end
end
-- What the player reads on the short tooltip of each example, without colours and pictures.
local said={
 ["gain"]="Mieux   +36 DPS / À 3 DPS près",
 ["loss"]="Moins bien   -12 DPS / À 3 DPS près",
 ["equal"]="Pareil / Aucun écart de DPS",
 ["uncertain at the boundary"]="Trop proche   +2 DPS / À 2 DPS près",
 ["uncertain around zero"]="Trop proche   0 DPS / À 0,5 DPS près",
 ["two hands"]=" Mieux   +40 DPS / À 14 DPS près /  Trop proche   -1,5 DPS",
 ["one hand partial"]=" À vérifier   +9 DPS / À 3 DPS près / Un effet n’est pas compté /  Mieux   +6 DPS",
 ["partial effect"]="À vérifier   -20 DPS / À 4 DPS près / Un effet n’est pas compté",
 ["preview"]="Estimation en cours   +4,2 DPS / À 9,8 DPS près",
 ["fast estimate"]="Moins bien   -130 DPS / Estimation à 11 DPS près",
 ["stopped"]="Calcul arrêté   +4,2 DPS / À 9,8 DPS près",
 ["stopped before a result"]="Calcul arrêté / Comparaison interrompue.",
 ["pending"]="Calcul en cours…",
 ["pending series"]="Calcul en cours…",
 ["one slot refused"]=" Mieux   +7,5 DPS / À 2,5 DPS près /  Objet unique déjà équipé.",
 ["unusable"]="Incompatible / Objet unique déjà équipé. / Anneau 2 · Limite de catégorie atteinte.",
 ["unusable with this build"]="Incompatible / Mutilate exige deux dagues.",
 ["worn enchant does not fit"]="Indisponible / L’enchantement porté ne va pas sur cet objet.",
 ["missing worn enchant"]="Données manquantes / Enchantement porté en attente de lecture.",
 ["missing talents"]="Données manquantes / Renseigne tes talents dans la fiche.",
 ["missing suffix"]="Données manquantes / Suffixe du butin illisible.",
 ["sheet error"]="Données manquantes / Choisis une arme en main droite.",
 ["unavailable below 60"]="Indisponible / Comparaison disponible au niveau 60. / La comparaison pendant la progression n’est pas encore disponible.",
 ["unavailable plan"]="Indisponible / Comparaison disponible au niveau 60. / La comparaison pendant la progression n’est pas encore disponible.",
 ["score gain"]="Mieux   +12,5 EP / Statistiques seules, sans combat simulé",
 ["score loss"]="Moins bien   -4,1 EP / Statistiques seules, sans combat simulé",
 ["score equal"]="Pareil / Statistiques seules, sans combat simulé",
 ["score partial"]="À vérifier   +6 EP / Statistiques seules, sans combat simulé / Un effet n’est pas compté",
 ["score without a base"]="Mieux qu’un emplacement vide   +5 EP / Statistiques seules, sans combat simulé",
}
local function words(line) return (line:gsub("|T.-|t ?",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
-- The pieces of an inline gauge: what is lit and what is dim on each side of the mark, in pixels.
local function pieces(text)
 local out,side={left={0,0},right={0,0}},"left"
 for w,crop,r,g,b in text:gmatch("|T[^:]+:%d+:(%d+):0:0:1024:1024:(%d+):%d+:%d+:%d+:(%d+):(%d+):(%d+)|t") do
  local function on(name) local p=DeltaSimNative[name];return tonumber(crop)>=p[1]*1024-1 and tonumber(crop)<=p[2]*1024 end
  if on("tick") then assert(side=="left","one mark");side="right"
  elseif on("gloss") then
   local tint={tonumber(r),tonumber(g),tonumber(b)}
   local bright=math.max(unpack(tint))>=140
   out[side][bright and 1 or 2]=out[side][bright and 1 or 2]+w
   if bright then out.tint=tint end
  end
 end
 assert(side=="right","no mark")
 return out
end
-- The gauge of the windows, at the same scale: both must light the same places in the same colour.
local function window(v,half)
 local out={left={0,0},right={0,0}}
 local ui={add=function(k,x,y,w,h,t)
  if k=="skin5" then
   local side=x+w<=half+1.01 and "left" or "right"
   out[side][t.alpha and 2 or 1]=w
   if not t.alpha then out.tint=t.color end
  end
  return t
 end}
 S.native.gauge(ui,0,0,2*half+2,10,(V.answer(v)),v.delta,v.margin,V.span(v))
 return out
end
local globals=0
for _ in pairs(_G) do globals=globals+1 end
local states={}
for _,x in ipairs(examples) do
 local before=serialize({x.item,x.plan or false,x.env})
 local v=V.item(x.item,x.plan,x.env)
 local again=V.item(x.item,x.plan,x.env)
 -- Pure: same answer twice and arguments left as they were.
 assert(S.same(v,again),x.name)
 assert(serialize({x.item,x.plan or false,x.env})==before,x.name.." changed its arguments")
 check(v,x.expect,x.name)
 assert(known[v.status] and v.id==x.item.id and v.key==x.item.key and v.method==x.env.method and v.unit==x.env.unit,x.name)
 assert(#v.rows==#x.item.slots,x.name)
 for j,row in ipairs(v.rows) do
  assert(known[row.status] and row.slot==x.item.slots[j] and row.unit==x.env.unit and type(row.partial)=="boolean",x.name)
  assert(type(row.reasons)=="table" and type(row.warnings)=="table")
  for _,text in ipairs(row.reasons) do assert(type(text)=="string") end
  for _,text in ipairs(row.warnings) do assert(type(text)=="string") end
  states[row.status]=true
  -- No number without a result, no margin without a fight sample, no percentage without a base.
  if row.delta==nil then assert(row.margin==nil and row.samples==nil and row.percent==nil and row.direction==nil,x.name) end
  if x.env.method=="score" then assert(row.margin==nil and row.samples==nil,x.name) end
  if row.percent then assert(row.base>0 and near(row.percent,100*row.delta/row.base),x.name) end
  if row.margin then
   assert(row.samples and row.samples>0,x.name)
   -- A margin that touches zero never reads as a gain or a loss.
   if math.abs(row.delta)<=row.margin and not (row.delta==0 and row.margin==0) then
    assert(row.direction=="uncertain" and row.status~="gain" and row.status~="loss",x.name)
   end
  end
  if row.partial then assert(row.status=="partial" and #row.warnings>0,x.name) end
  -- Same rule as Insights, row by row.
  local source=x.plan and x.plan.rows and x.plan.rows[j]
  if source and source.delta and x.env.method=="simulation" then
   local _,kind=I.summary(x.plan,source)
   assert(row.status==kind,x.name.." "..row.status.." vs "..kind)
  end
 end
 -- The short tooltip: a thin line, the answer about the piece worn, a gauge, how sure it is.
 local lines=V.lines(x.item,v,"stats")
 local read={}
 for _,line in ipairs(lines) do if words(line)~="" then read[#read+1]=words(line) end end
 read=table.concat(read," / ")
 assert(read==said[x.name],x.name.." : "..read)
 -- The mark of the answer starts the line: an arrow, a sign, or the one of DeltaSim while there is none.
 local face,word=V.answer(v.rows[v.best or 1])
 assert(words(lines[1])=="" and lines[2]:find(v.delta and face~="none" and "|TInterface\\AddOns\\DeltaSim\\Art\\native.tga:16:16:" or V.sign,1,true)==1,x.name.." "..lines[2])
 for _,line in ipairs(lines) do assert(not line:find("±",1,true) and not line:find("combats",1,true),line) end
 if x.env.method=="score" then assert(not read:find("DPS",1,true),read) end
 -- "Mieux" and "Moins bien" are for a gap that its margin cannot cancel, and nothing is left out of it.
 local order={v.rows[v.best or 1]}
 for _,row in ipairs(v.rows) do if row~=order[1] then order[#order+1]=row end end
 local at=2
 for j,row in ipairs(v.delta and order or {}) do
  local text,face=words(lines[at]),(V.answer(row))
  assert((text:find("Mieux",1,true)~=nil)==(face=="up" and row.status~="preview") and (text:find("Moins bien",1,true)~=nil)==(face=="down"),x.name.." "..text)
  if text:find("Mieux",1,true) or text:find("Moins bien",1,true) then assert(not row.partial and math.abs(row.delta)>(row.margin or 0),text) end
  if row.delta and row.status~="equal" then
   -- The number in the colour of the answer, at most half a unit from the measure, and still outside its margin.
   local sign,n=lines[at]:match("|cff"..S.native.tone[face].."([+-]?)([%d,]+) "..row.unit.."|r$")
   n=tonumber((n:gsub(",",".")));if sign=="-" then n=-n end
   assert(n and math.abs(n-row.delta)<=.5 and (math.abs(row.delta)>=10 or math.abs(n-row.delta)<=.05+1e-9),x.name.." "..text)
  end
  if j==1 then
   local a,b=pieces(lines[at+1]),window(row,101)
   for _,side in ipairs({"left","right"}) do for k=1,2 do assert(math.abs(a[side][k]-b[side][k])<=1.01,x.name.." "..side.." "..a[side][k].." vs "..b[side][k]) end end
   if a.tint and b.tint then for i=1,3 do assert(a.tint[i]==tonumber(b.tint:sub(i*2-1,i*2),16),x.name) end end
   at=at+(row.partial and 4 or 3)
  end
 end
 -- Shift keeps the exact numbers and every reason, limit and slot. The chat gets the same in words.
 -- A sum of points stands in two columns, without its dot.
 local function told(long,text) return mockTold(long,x.env.method=="score" and text:gsub("%s+·%s+"," ") or text) end
 -- Numbers stand on two sides, what is won and what is lost: each of them is there, in any order. The tooltip of the worn piece, that
 -- the client opens beside, has the speed of its weapon.
 local function reason(long,text,plain)
  if not text:find("|cff",1,true) then return told(long,text) end
  for color,part in text:gmatch("|cff(%x%x%x%x%x%x)([^|]+)|r") do if (plain or color~="ffffff") and not told(long,part) then return false end end
  return true
 end
 for _,plain in ipairs({false,true}) do
  local long=table.concat(V.lines(x.item,v,true,plain),"\n")
  if v.delta then
   for _,row in ipairs(v.rows) do
    if row.delta then
     -- Pictures stand for the slot, the place and the number of fights, except in the chat.
     assert(mockTold(long,(V.phrase(row,nil,not plain))) and (#v.rows==1 or not plain or mockTold(long,M.slotNames[row.slot])) and (row.status=="equal" or mockTold(long,V.amount(row))),x.name.." "..long)
     if row.margin and row.status~="equal" then
      local near
      for n in mockSaid(long):gmatch(plain and " ([%d,]+) DPS près" or "± ([%d,]+) DPS") do near=near or math.abs(tonumber((n:gsub(",",".")))-row.margin)<=((math.abs(row.delta)>=10 or row.margin>=10) and .5 or .05)+1e-9 end
      assert(near and mockTold(long,row.samples.." combats")==plain,long)
     end
     if row.enchant then assert(mockTold(long,row.enchant),long) end
     for _,list in ipairs({row.reasons,row.warnings}) do for _,text in ipairs(list) do assert(reason(long,text,plain),x.name.." "..text.."\n"..long) end end
    end
   end
   if x.env.method=="score" then assert(not long:find("±",1,true) and not long:find("combats",1,true) and long:find("Les effets spéciaux ne comptent pas.",1,true),long) end
  end
  for _,text in ipairs(v.reasons) do assert(reason(long,text,plain),x.name.." "..text.."\n"..long) end
  if plain then assert(not long:find("|T",1,true) and long:find("DeltaSim",1,true),long) end
 end
end
for status in pairs(known) do assert(states[status],"no example for "..status) end
-- Waiting keeps the places of the answer, with an empty gauge. Only once the character is known to be level 60.
do
 local x=examples[1]
 local env={method="simulation",unit="DPS",context=S.context.current()}
 local wait=V.lines(x.item,V.item(x.item,nil,env),false)
 local gauge=pieces(wait[3])
 assert(#wait==4 and words(wait[2])=="Calcul en cours…" and words(wait[4]):find("^Combats simulés "),table.concat(wait,"\n"))
 for _,side in ipairs({"left","right"}) do assert(gauge[side][1]+gauge[side][2]==0) end
 local level=S.live.level
 S.live.level=27;assert(#V.lines(x.item,V.item(x.item,nil,env),false)==2);S.live.level=level
 -- The kind of fight ends the line of the precision.
 local text=table.concat(V.lines(x.item,V.item(x.item,x.plan,{method="simulation",unit="DPS",context={key="dungeon",warnings={}}}),"stats"),"\n")
 assert(text:find("À 3 DPS près, en donjon",1,true),text)
 -- Rounding never brings a gain down to its margin, nor lifts one out of it.
 for _,q in ipairs({{10.4,10.3,"+10,4","10,3"},{12.6,12.4,"+13","12"},{12.4,12.6,"+12","13",true},{99.7,3.2,"+100","3"},{38.4,16.2,"+38","16"},{3.46,14.2,"+3,5","14",true},{25,.02,"+25","0,1"}}) do
  local plan={n=200,dps=1000,notes={},rows={{slot=16,old=17068,index=2,delta=q[1],margin=q[2],dps=1000+q[1]}}}
  plan.best=plan.rows[1]
  local out=table.concat(V.lines(x.item,V.item(x.item,plan,env),"stats"),"\n")
  assert(out:find(q[3].." DPS",1,true) and out:find("À "..q[4].." DPS près",1,true) and (out:find("Trop proche",1,true)~=nil)==(q[5]==true),out)
 end
end
local now=0
for _ in pairs(_G) do now=now+1 end
assert(now==globals,"the contract wrote a global")

-- Live comparisons: the numbers are those of the plan and the status that of Insights.
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("");mockDrain(60000)
local env=V.env()
assert(env.method=="simulation" and env.unit=="DPS" and env.context and not env.unavailable)
local compared=0
for _,item in ipairs(L.bags) do
 local r=item.result
 local v=V.current(item)
 assert(S.same(v,V.item(item,r,env)) and v.context.key==S.context.current().key)
 for j,row in ipairs(r.rows) do
  local got=v.rows[j]
  if row.delta then
   local _,kind=I.summary(r,row)
   assert(got.status==kind and got.delta==row.delta and got.margin==row.margin and got.samples==r.n and got.value==row.dps and got.base==r.dps)
   assert(near(got.percent,row.percent) and got.enchantId==S.live.ench[row.slot] and got.old.id==S.live.gear[row.slot])
   compared=compared+1
  else assert(got.status=="unusable" or got.status=="missing" or got.status=="unavailable") end
 end
 assert(v.slot==r.best.slot and v.delta==r.best.delta and v.rows[v.best].slot==r.best.slot)
end
assert(compared>=7,compared)
-- The partial hat keeps its limit, on the item and in the long tooltip.
local hat
for _,item in ipairs(L.bags) do if item.id==9492 then hat=V.current(item) end end
assert(hat.status=="partial" and hat.partial and hat.delta and #hat.warnings>0 and hat.direction)
-- /dsim verdict prints the same reading in the chat and leaves the sheet alone.
local sheet,count=M.copy(S.sheet),#printed
SlashCmdList.DELTASIM("verdict "..mockItem(19019));mockDrain(60000)
local report=table.concat(printed,"\n",count+1)
local thunder=V.current(L.parse(mockItem(19019)))
assert(thunder.delta and thunder.samples==60 and mockTold(report,V.phrase(thunder.rows[thunder.best])) and mockTold(report,"60 combats") and mockTold(report,"niv. 63"),report)
assert(S.same(S.sheet,sheet) and S.live.gear[16]~=19019)
count=#printed
SlashCmdList.DELTASIM("verdict 9999999")
assert(printed[#printed]:find("absent du catalogue",1,true))
SlashCmdList.DELTASIM("verdict")
assert(printed[#printed]:find("/dsim verdict",1,true))

-- Every example through the real view, on the list of pieces: the word follows V.answer, never more.
local controller=S.essentialModel
SlashCmdList.DELTASIM("essentiel");S.essential.navigate(1)
local view=S.essential.model()
function S.essentialModel() return view end
for _,x in ipairs(examples) do
 local v=V.item(x.item,x.plan,x.env)
 local focus=v.rows[v.best or 1]
 for _,row in ipairs(v.rows) do row.selected=row==focus end
 local entry={id=x.item.id,name=x.item.name,caption=M.slotNames[x.item.slots[1]],origin="Sac à dos   ·   case 1",rows=v.rows,focus=focus,tip=v.reasons[1]}
 view.items={entry};view.selected=entry;view.unit=x.env.unit;view.sub="Exemple"
 S.open()
 assert(not S.lastDrawError,x.name.." "..tostring(S.lastDrawError))
 local face,word=V.answer(focus)
 local found,sure=false,false
 for _,cmd in ipairs(S.layout()) do
  assert(cmd.x>=0 and cmd.y>=0 and cmd.x+cmd.w<=S.extent()+.01 and cmd.y+cmd.h<=select(2,S.extent())+.01,x.name)
  if cmd.k=="label" and cmd.text==word then found=true end
  if cmd.k=="label" and cmd.text=="C’est mieux" then sure=true end
  -- The view never shows a margin for a score, nor a confident gain for an open result.
  if cmd.k=="label" and x.env.method=="score" then assert(not cmd.text:find("±",1,true) and not cmd.text:find("DPS",1,true) and not cmd.text:find("%d près"),cmd.text) end
  if cmd.k=="label" and #v.rows==1 and focus.status~="gain" then assert(not cmd.text:find("Gain probable",1,true) and not cmd.text:find("dégâts en plus",1,true),x.name) end
 end
 assert(found and sure==(face=="up"),x.name.." : "..word.." not drawn")
end
S.essentialModel=controller
echo("Verdict contract: "..#examples.." examples, 11 states, purity, Insights parity, tooltips, chat report and the main window OK")
