"""What each statistic of an exchange is worth, beside it, with Shift (Shares.lua): only where a player has to wonder, never a line more, and
values that hold against fights of their own. Add the names of the parts to run."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tests'),str(root/'tools')]
import advice,beta,parallel,ui

LUA=r'''
S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
V,L,Q,K=S.verdict,S.loot,S.guess,S.shares
db,lv=DeltaSimCatalog,S.live.level
DeltaSimDB.lootAuto=true;S.auto.collect()
function rest(n) for i=1,n or 12 do pcall(mockDrain,3000) end;assert(not S.auto.lastError and not S.auto.lastGuessError and not S.beta.lastError,tostring(S.auto.lastError)..tostring(S.auto.lastGuessError)..tostring(S.beta.lastError)) end
-- Pieces near his level, that he can wear, one in so many.
function pieces(most)
 local ids={};for id,i in pairs(db.items) do if type(i)=="table" and i.ilvl and i.kind and i.stats and not i.suffix and i.ilvl<=lv+(lv<60 and 4 or 12) and i.ilvl>=lv-(lv<60 and 9 or -2) and i.kind<=((db.items[S.live.gear[5]] or {}).kind or 4) then ids[#ids+1]=id end end
 table.sort(ids);local out={}
 for j=1,#ids,math.max(1,math.floor(#ids/most)) do out[#out+1]=ids[j] end
 return out
end
-- The answer once every step that it needs has its fights.
function answer(id)
 local item=L.parse(mockItem(id));if not item then return end
 local function read() local r=L.plan(item);if not r.facts then r=item.result end;return r and V.of(item,r) or nil end
 S.facts.near=item.key
 if not L.plan(item).facts then L.calculate(item,60) end
 rest()
 local v=read();if v then K.of(v.rows[v.best or 1]);rest();v=read() end
 S.facts.near=nil
 return v,item,v and v.rows[v.best or 1]
end
function bare(lines) local out={};for j,line in ipairs(lines) do out[j]=line:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","") end;return out end
VALUE="%([%+%-][%d.,]+[ DPS]*%)"
'''
def exact(vm):
    vm.execute(LUA,name='tests/shares.py')
    if ui.FONTS:vm.globals().mockWidth=ui.game_width
    return vm
def raider(token,role):
    """A character of level 60 with an outfit of the page."""
    side='Horde' if token=='SHAMAN' else 'Alliance'
    vm=advice.session(token,role,60,side,'',lang='fr')
    worn,code=vm.execute('''local S,M=DeltaSim,DeltaSimProfiles;local b;for _,x in ipairs(S.class.builds or {}) do if not S.roles.now or x.role==S.roles.now.key then b=x;break end end
if not b then local z=M.preset(1,true);b={gear=z.gear,code=DeltaSimCharacter.TalentString(z.talents)} end
local t={};for k,v in pairs(b.gear) do t[#t+1]=k.."="..v..(b.suffix and b.suffix[k] and "/"..b.suffix[k] or "") end;return table.concat(t,","),b.code''')
    return exact(advice.session(token,role,60,side,worn,lang='fr',talents=code))

def boots():
    """The question of a player, 28 December 2026: are three points of Strength worth more than half a point of critical strikes?"""
    vm=advice.session('PALADIN','retribution',42,'Alliance','1=274959,2=281321,3=4705,15=281305,5=273035,9=6040,10=8139,6=273023,7=7455,8=273042,11=1156,12=273806,13=273298,14=280766,16=13042',talents='50320015202111--05032001')
    vm.execute('DeltaSim.beta.set(true)');exact(vm)
    print(vm.execute(r'''
local v,item,row=answer(275003)
local text=table.concat(bare(V.lines(item,v,true)),"\n")
assert(text:find("%+3 Force %(%+0,%d[ DPS]*%)") and text:find("%-7 [%a ]+%(%-0,%d%)") and text:find("+8 Intelligence",1,true) and not text:find("Intelligence %("),text)
-- Neither the tooltip of two lines, nor the statistics alone, nor the chat.
for _,way in ipairs({{false},{"stats"},{true,true}}) do local other=table.concat(bare(V.lines(item,v,way[1] or nil,way[2])),"\n");assert(not other:find(VALUE),other) end
return "The boots of a player: "..text:match("[^\n]*%+3 Force[^\n]*").." OK"'''))

def exchanges(name,level):
    """Every exchange: one line more is never taken, both sides are there, the values add up to the number, and fights agree with them."""
    vm=raider(*(name.split('.')+[None])[:2]) if level==60 else exact(beta.session(name,level))
    print(vm.execute(r'''
local name=...
local n,said,played,wrong=0,0,0,{}
for _,id in ipairs(pieces(lv<60 and 45 or 20)) do
 local v,item,row=answer(id)
 if row and (row.margin or row.facts and row.facts.fights) then
  n=n+1
  local with=V.lines(item,v,true);local by=K.of(row)
  K.mute=true;local without=V.lines(item,v,true);K.mute=nil
  local text=table.concat(bare(with),"\n")
  assert(#with<=#without,"a line more: "..text)
  if not by then assert(not text:find(VALUE),text)
  else
   said=said+1
   local up,down,sum=0,0,0
   for word,x in pairs(by) do if type(x)=="number" then sum=sum+x;if x>0 then up=up+x else down=down-x end end end
   if not by.lines then
    local total=row.facts.fights.delta
    assert(up>0 and down>0 and math.min(up,down)>=.2*math.max(up,down)-1e-9 and math.abs(sum-total)<=math.max(.1,.15*(up+down))+.05*#row.facts,text)
    -- One of them, alone, in fights that no estimate has seen.
    if played<3 then
     local base,foe=L.baseline(),nil
     for _,fact in ipairs(row.facts) do if by[fact] and fact.key~="dps" and not fact.parts and math.abs(by[fact])>.5 then
      local b={};for k,x in pairs(base) do b[k]=x end;b.more={[fact.key]=fact.delta,[fact.both or fact.key]=fact.delta}
      local a,c=E.Run(M.build(base,DeltaSimDB),4000,424242),E.Run(M.build(b,DeltaSimDB),4000,424242)
      local gap,margin=S.pairedDiff(a.samples,c.samples,4000)
      played=played+1
      if math.abs(gap-by[fact])>margin+math.max(.003*a.dps,.4*math.abs(gap)) then wrong[#wrong+1]=item.info.name.." "..fact.key.." "..by[fact].." for "..gap end
      break
     end end
    end
   elseif played<3 then
    local base=L.baseline();local ref,p=M.build(base,DeltaSimDB),L.replacement(base,item,row.slot)
    for _,word in ipairs({"crit","ap","sp"}) do local x=by.fields[word]
     if x and math.abs(x)>3 then
      local q=M.copy(ref);q[word]=p[word];if word=="crit" then q.rangedCrit=p.rangedCrit;if not (S.mana and S.mana.lines) then q.spellCrit=p.spellCrit end elseif word=="ap" then q.rap=p.rap end
      local gap,margin=S.pairedDiff(E.Run(ref,2000,424242).samples,E.Run(q,2000,424242).samples,2000)
      played=played+1
      if math.abs(gap-x)>margin+.35*math.abs(gap) then wrong[#wrong+1]=item.info.name.." "..word.." "..x.." for "..gap end
      break
     end
    end
   end
  end
 end
end
assert(#wrong==0,table.concat(wrong,"; "))
assert(n>15,n)
return string.format("%d: %d exchanges, %d tell what their statistics are worth, %d of them against thousands of fights, never a line more OK",lv,n,said,played)'''))

def silent():
    """Who holds or heals reads his own number: no damage beside his statistics."""
    for name,level in (('PALADIN.tank',40),('PRIEST.holy',40)):
        token,role=name.split('.')
        vm=advice.session(token,role,level,'Alliance','',lang='fr');vm.execute('DeltaSim.beta.set(true)');exact(vm)
        vm.execute(r'''for _,id in ipairs(pieces(12)) do local v,item,row=answer(id);if row then assert(not K.of(row));local text=table.concat(bare(V.lines(item,v,true)),"\n");assert(not text:find(VALUE),text) end end''')
    print("A tank who holds, a healer: nothing beside their statistics OK")

def weapons(name,level):
    """What a weapon is worth: never within the margin of its fights, never against the way that its damage goes."""
    vm=raider(*(name.split('.')+[None])[:2]) if level==60 else exact(beta.session(name,level))
    print(vm.execute(r'''
local ids={};for id,i in pairs(db.items) do if type(i)=="table" and i.low and i.ilvl and i.stats and not i.suffix and i.ilvl<=lv+(lv<60 and 4 or 12) and i.ilvl>=lv-(lv<60 and 9 or -2) then ids[#ids+1]=id end end
table.sort(ids)
local n,said=0,0
for j=1,#ids,math.max(1,math.floor(#ids/(lv<60 and 60 or 20))) do
 local v,item,row=answer(ids[j])
 if row and (row.margin or row.facts and row.facts.fights) then
  n=n+1
  local by=K.of(row)
  if by and by.lines then
   if by.fields.blow then said=said+1;assert(math.abs(by.fields.blow)>row.margin,item.info.name.." "..by.fields.blow.." within "..row.margin) end
  elseif by then for _,fact in ipairs(row.facts) do if fact.key=="dps" and by[fact] then
   said=said+1
   assert(by[fact]*fact.delta>0 and math.abs(by[fact])>row.facts.fights.margin,("%s: %+.1f damage a second are worth %+.1f, fights %+.1f within %.1f"):format(item.info.name,fact.delta,by[fact],row.facts.fights.delta,row.facts.fights.margin))
  end end end
 end
end
assert(n>10,n)
return ("%s %d: %d weapons, %d tell what they are worth, the way that they go and past their margin OK"):format(DeltaSim.class.key,lv,n,said)'''))

def changed():
    """He asks with Shift, changes his helmet before the fights are over, and puts the first one back: what was learned stays true."""
    vm=raider('ROGUE',None)
    print(vm.execute(r'''
local before,other=worn39[1],nil
for _,id in ipairs(pieces(200)) do local i=db.items[id];if i.kind==db.items[before].kind and id~=before and not i.effects then other=other or id end end
local function model() return Q.model(M.build(L.baseline(),DeltaSimDB)) end
local wait,m={}
for _,id in ipairs(pieces(200)) do
 if db.items[id].kind~=db.items[before].kind then
  local it=L.parse(mockItem(id));L.calculate(it,60);rest()
  local v=V.of(it,it.result);local r=v.rows[v.best or 1]
  if r and r.margin then
   Q.forget();v=V.of(it,it.result);r=v.rows[v.best or 1];K.of(r)
   for f=1,400 do pcall(mockDrain,1);local all=true;for _,s in pairs(model().steps) do if s.n==0 then all=false end end;if all then break end end
   m=model();for _,s in pairs(m.steps) do if s.n>0 and s.n<200 then wait[#wait+1]=s end end
   K.lean(function() K.of(r);return {},nil,0 end)
   if #wait>0 then break end
  end
 end
end
assert(#wait>0 and other)
worn39[1]=other;mockEvent("PLAYER_EQUIPMENT_CHANGED",1);S.read(true);rest(20);S.auto.weigh({});rest(40)
worn39[1]=before;mockEvent("PLAYER_EQUIPMENT_CHANGED",1);S.read(true)
local ref=M.build(L.baseline(),DeltaSimDB);assert(Q.model(ref)==m)
for _,s in ipairs(wait) do
 local p=M.copy(ref);s.apply(p)
 local gap,margin=S.pairedDiff(E.Run(ref,3000,91).samples,E.Run(p,3000,91).samples,3000)
 assert(math.abs(gap-s.mean)<=margin+3*math.sqrt(s.var)+.1*math.abs(gap),s.name.." "..s.mean.." for "..gap)
end
return "A helmet changed while they are measured, then put back: "..#wait.." steps still true OK"'''))

def kept():
    """The values come to a page and to a link of the chat that were there before them, and not to an outfit on trial."""
    vm=raider('ROGUE',None)
    print(vm.execute(r'''
DeltaSimDB.detailed=true
local id=12103 -- a neck
local v,item,row=answer(id);assert(K.of(row))
-- The same row, read too early once.
local z=setmetatable({},{__index=row});K.piece[z]=item
for j,one in ipairs(v.rows) do if one==row then v.rows[j]=z end end
Q.forget()
local function has() return table.concat(bare(V.lines(item,v,true)),"\n"):find(VALUE)~=nil end
assert(not has(),"known already");rest(60);assert(has(),"a row read too early never has its values")
local link=mockItem(id)
S.auto.reset();rest(20);Q.forget()
ItemRefTooltip:hover(link,"GetHyperlink");rest(60)
assert(table.concat(bare({ItemRefTooltip:body()}),"\n"):find(VALUE),"a link of the chat never has them")
return "A row read too early, a link of the chat: the values come OK"'''))
    vm=exact(beta.session('PALADIN',40))
    print(vm.execute(r'''
local base=L.baseline()
local tried=M.copy(base);tried.gear=M.copy(base.gear);tried.gear[5]=nil
local n,worn=0,0
for _,sheet in ipairs({base,tried}) do for _,id in ipairs(pieces(40)) do local item=L.parse(mockItem(id))
 for _,slot in ipairs(item and item.slots or {}) do do if slot~=5 then
   local function ask() local r=S.facts.row(sheet,S.facts.total(sheet),item,slot);return r.list and r.list.fights and V.of(item,{facts={level=lv,rows={r}}},{method="facts"}).rows[1] or nil end
   local r=ask();if not r then rest(12);r=ask() end;if r then K.of(r);rest(6);r=ask() end
   K.lean(function() return {},nil,0 end)
   local by=r and K.of(r)
   if sheet==base then worn=worn+(by and 1 or 0) elseif r then n=n+1;assert(not by,item.info.name.." on trial") end
 end end end
end end
assert(worn>0 and n>10,worn.." "..n)
return "An outfit on trial: its statistics are not worth what those of the worn one are, nothing is said OK"'''))

PARTS=("boots","exchanges","weapons","changed","kept","silent")
if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in PARTS] or PARTS
    each=dict(exchanges=[('PALADIN',40),('ROGUE',40),('MAGE',40),('DRUID.cat',40),('WARLOCK',20),('PALADIN.retribution',60),('ROGUE',60),('WARRIOR.fury',60),('MAGE.frost',60),('SHAMAN.enhancement',60),('HUNTER',60)],
     weapons=[('WARRIOR',40),('SHAMAN.enhancement',40),('HUNTER',40),('PALADIN',40),('ROGUE',60),('WARRIOR.fury',60)])
    parallel.run("shares",[(name,args) for name in names for args in each.get(name,[()])])
