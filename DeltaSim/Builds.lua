-- Compare the current sheet with published talent strings. Keep the same weapons,
-- poisons, stones, buffs, rank books, fight, seed and race across every candidate.
local S,M=DeltaSim,DeltaSimProfiles
local T={}
S.builds=T
local function candidate(index)
 local b=M.copy(S.sheet)
 local example=M.preset(index,true,b.race)
 local old=b.options
 b.options=example.options
 for _,key in ipairs({"backstabRank9","eviscerateRank9"}) do b.options[key]=old[key] end
 b.talents=example.talents;b.needsTalents=nil;b.fallback=nil
 return b
end
function T.compare()
 if S.busy or InCombatLockdown() or UnitAffectingCombat("player") then return end
 local current=S.profile()
 if current.error then S.message=current.error;return end
 local jobs={current};local list={}
 for i=1,#DeltaSimPresets,2 do
  local b=candidate(i)
  local p=M.build(b,DeltaSimDB)
  local row={name=DeltaSimPresets[i].name:match("^(.-) ·") or DeltaSimPresets[i].name,index=i,error=p.error,note=p.warnings[1],code=DeltaSimPresets[i].code}
  if not p.error then jobs[#jobs+1]=p;row.job=#jobs end
  list[#list+1]=row
 end
 local count=DeltaSimDB.iterations
 local function update(results,n)
  local rows={}
  for i,q in ipairs(list) do
   local r=results[q.job]
   if r then
    q.dps=r.dps;q.delta,q.margin=S.pairedDiff(results[1].samples,r.samples,n)
   end
   rows[i]=q
  end
  table.sort(rows,function(a,b)
   if a.dps==b.dps then return a.index<b.index end
   return (a.dps or -1)>(b.dps or -1)
  end)
  S.buildRows=rows;T.n=n;T.partial=n<count;T.dps=results[1].dps
  S.Draw()
 end
 S.buildRows=nil;S.buildView=true
 S.runSeries(jobs,count,count>=60 and 24 or nil,function(results) update(results,24) end,update)
end
function T.choose(index)
 if S.busy or not S.buildRows or T.partial then return end
 for _,row in ipairs(S.buildRows) do
  if row.index==index and row.job then
   local b=candidate(index)
   if M.build(b,DeltaSimDB).error then return end
   S.buildView=nil;S.replace(b);S.tab=3;S.message="Talents et priorités du modèle appliqués à la fiche."
   return
  end
 end
end
function T.view(ui)
 local box,txt,btn=ui.box,ui.txt,ui.btn
 box(22,114,570,508,"0F1B2D")
 ui.title(38,125,378,"TALENTS ET ROTATION   /   MA FICHE")
 btn(470,123,105,30,"Retour",function() if S.busy and not S.comparing then S.stop() end;S.buildView=nil end,true)
 local rows=S.buildRows
 local intro=rows and string.format("Ma fiche    %.1f DPS    ·    %d combats%s",T.dps,T.n,T.partial and "    ·    Estimation" or "") or "Simulation à équipement et préparation identiques…"
 txt(39,160,526,26,intro,"9CB2CA",14)
 for j,row in ipairs(rows or {}) do
  local y=193+(j-1)*51
  box(36,y,542,46,j%2==1 and "182941" or "152439")
  local spec=({1,2,2,3,1,3,3})[(row.index+1)/2]
  ui.art("spec"..spec,44,y+8,29,29)
  txt(82,y,159,46,row.name,"F0F7FF",14)
  if row.dps then
   local amount,color=S.deltaDisplay(row.delta)
   txt(241,y,101,46,string.format("%.1f DPS",row.dps),"F0F7FF",14,"RIGHT")
   txt(351,y+1,118,22,amount.." DPS",color,14,"RIGHT")
   local note=row.note and "Partiel" or math.abs(row.delta)<=row.margin and row.margin>0 and "Incertain" or string.format("± %.1f",row.margin)
   txt(351,y+22,118,21,note,"A5BCD2",12,"RIGHT")
   if not S.busy and not T.partial then
    btn(485,y+8,83,30,"Essayer",function() T.choose(row.index) end,nil,"Appliquer les talents et la rotation à la fiche simulée.")
   end
   ui.hit(36,y,445,46,nil,row.name.."\n"..row.code..string.format("\nÉcart sur la fiche   %+.2f ± %.2f DPS",row.delta,row.margin)..(row.note and "\n"..row.note or ""))
  else
   txt(230,y,331,46,"Arme incompatible","A5BCD2",13,"RIGHT")
   ui.hit(36,y,542,46,nil,row.error)
  end
 end
 txt(38,553,536,24,"Les variantes utilisent les mêmes armes et les mêmes poisons.","9CB2CA",13)
 btn(38,581,536,30,S.busy and "Arrêter" or "Comparer à nouveau",function()
  if S.busy then S.stop();S.buildView=nil else T.compare() end
 end,true)
end
