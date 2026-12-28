"""What stays when something else changes: a role, what a tank asks for, the switch of the beta, a level, a step back, a version. Each case was a
page lost or a sentence of somebody else (0.43.0).

    python tests/turns.py          all of them, half a minute. Add --zip <archive> to test a release, or some of: sum met healed switch words undo older sides"""
import sys
from pathlib import Path
import parallel
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
HELP=r'''
T=S.text
function plain(t) return (tostring(t):gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
function rest() for _=1,80 do pcall(mockDrain,400);if not S.beta.awake and S.auto.idle() then return end end end
function tip(link,shift)
 function IsShiftKeyDown() return shift or false end
 GameTooltip:hover(link);rest();local b=plain(GameTooltip:body());GameTooltip:Hide()
 function IsShiftKeyDown() return false end
 return b
end
function sight() S.Draw();assert(not S.lastDrawError,S.lastDrawError);local o={};for _,c in pairs(S.layout()) do if c.text and c.text~="" then o[#o+1]=plain(c.text) end end;return table.concat(o," | ") end
function myFights() S.open();S.essential.navigate(3);S.essential.face("real");return sight() end
function has(text,key) return text:find(T(key):sub(1,40),1,true)~=nil end
'''
CODE=r'''
local code;for _,b in ipairs(S.companion.builds(true)) do if b.role==wantRole and not code then code=b.code end end
local talents={};for i,s in ipairs(S.companion.steps(DeltaSimCharacter.ParseTalentString(code),{},nil)) do if i<=S.live.level-9 then local k=s.talent.key;talents[k]=(talents[k] or 0)+1 end end
return DeltaSimCharacter.TalentString(talents)'''
# A tank holds a shield, and a bear what he finds.
FITS,SHIELD='M.fits(i,slot) and not taken[id]','(S.class.key=="DRUID" or (slot~=17 or i.wt=="Shield") and (slot~=16 or i.hand~=4)) and '
def full(token,role,level,fights=False):
    import advice
    usual=advice.SETUP;assert FITS in usual
    code=advice.session(token,role,level).execute(CODE) if level<60 else ''
    if role in ('tank','bear'):advice.SETUP=usual.replace(FITS,SHIELD+FITS)
    try:vm=advice.session(token,role,level,'Alliance','',1,'fr',code)
    finally:advice.SETUP=usual
    vm.execute(HELP,name='tests/turns.py')
    if fights:
        import logbook
        vm.execute(logbook.CLIENT,name='tests/logbook.py');vm.execute('T=S.text;S.beta.set(true)')
    return vm
def sum():
    """The fights of a level added up have a lowest one, which is no simulation without help."""
    full('PALADIN','retribution',38,True).execute(r'''
S.logbook.set(true)
for j=1,4 do battle{target={level=38,name="Ogre",id=100+j,rank="normal"},spells=dealt{[6603]=500+90*j,[20424]=300},seconds=20,gap=9,casts={20271},swings={[0]=8}};wait(2) end
S.review.whole=true;assert(not has(myFights(),"real.blind"))
S.review.compare();for i=1,20000 do if not S.busy then break end;advance() end;assert(not has(sight(),"real.blind"))
S.beta.set(false);myFights();S.beta.set(true)
for _,role in ipairs({"tank","holy","retribution"}) do S.roles.choose(role);myFights() end
''')
def met():
    """A fight simulated as one role, read as another that has no simulation to put beside it."""
    for token,role,other,level in (('WARRIOR','tank',None,30),('PALADIN','retribution','holy',40),('PALADIN','retribution','holy',60)):
        vm=full(token,role,level,True);vm.globals().other=other
        vm.execute(r'''
if not other then S.roles.aim("damage") end
battle{target={level=UnitLevel("player"),name="Ogre",id=101,rank="normal"},spells=dealt{[6603]=590},seconds=20,gap=9,casts={20271},swings={[0]=8}};wait(2)
myFights();S.review.compare();for i=1,20000 do if not S.busy then break end;advance() end
sight();assert(S.state.reviews[1].model and next(S.state.reviews[1].predicted))
if other then S.roles.choose(other) else S.roles.aim("hold") end
myFights();assert(#S.review.techniques(S.state.reviews[1])>#S.review.techniques(S.state.reviews[1],true))
''')
def healed():
    """Two fights, one struck and one healed, a change of role in between: each keeps what it was, whatever he plays when he reads them again."""
    for token,strikes,heals,level in (('PALADIN','retribution','holy',60),('PRIEST','shadow','disc',60),('DRUID','balance','restoration',60),('SHAMAN','enhancement','restoration',40)):
        vm=full(token,strikes,level,True);g=vm.globals();g.strikes,g.heals=strikes,heals
        vm.execute(r'''
friend={name="Coéquipière",player=true,friend=true,id=1,level=60,target={level=60,id=11,rank="elite",name="Garde"}}
S.logbook.set(true);grouped=true
battle{target={level=60,name="Ogre",id=101,rank="normal"},spells=dealt{[6603]=5900},heals=dealt{[19750]=9000},seconds=20,gap=9,casts={20271},swings={[0]=8}};wait(2)
S.roles.choose(heals);rest()
battle{target=friend,spells=dealt{[20271]=70},heals=dealt{[19943]=8000},seconds=20,gap=9,mana=50,casts={19943}};wait(2)
local list=S.state.reviews;local healed,struck=list[1],list[2]
assert(#list==2 and healed.heals and healed.dps==400 and healed.label=="Garde" and not struck.heals and struck.dps==295 and struck.label=="Ogre")
local at60=S.live.level==60
for _,role in ipairs({heals,strikes,heals,"other",strikes}) do
 S.roles.choose(role=="other" and (S.class.key=="DRUID" and "bear" or S.class.key=="PRIEST" and "holy" or S.class.key=="PALADIN" and "tank" or "elemental") or role);rest()
 local side=S.roles.now.side
 for j,row in ipairs({healed,struck}) do
  S.review.choose(j);local page=myFights();local mine=(row.heals or false)==(side=="heal")
  assert(page:find("400 HPS",1,true) and page:find("295 DPS",1,true),"the list does not say which is which: "..page)
  assert(has(page,"healed.each")==(row.heals or false) and has(page,"healed.only")==(row.heals or false),role.." "..j.." "..page)
  local had=row.model;S.review.compare();for i=1,20000 do if not S.busy then break end;advance() end
  assert(mine and (at60 or side=="kill") or row.model==had,"played as somebody else: "..role.." "..j)
  sight()
 end
end
assert(#S.logbook.levels()==1 and S.logbook.level(S.live.level).total==5900 and S.logbook.level(S.live.level,true).total==8000)
''')
def switch():
    """The switch of the beta is heard by the tooltips and the lists of who holds and of who heals."""
    for token,role in (('PRIEST','holy'),('WARRIOR','tank')):
        vm=full(token,role,30)
        vm.execute(r'''
S.auto.set(true);DeltaSimDB.goalsAuto=true
local side=S.roles.now.side
local cell=T("cell.fights."..side):gsub("^.-%%s",""):gsub("%%","")
local links={};for id,i in pairs(db.items) do if i.ilvl and i.ilvl<=30 and i.ilvl>=24 and i.slot==db.items[S.live.gear[5]].slot and not i.suffix and i.stats and M.canEquip(S.live.gear,5,id) then links[#links+1]=mockItem(id) end end
table.sort(links)
local function told() local n=0;for j=1,math.min(#links,8) do if tip(links[j]):find(cell,1,true) then n=n+1 end end return n end
local function slot() S.open();S.essential.navigate(1);S.essential.pickSlot(5);rest();return sight():find(cell,1,true)~=nil end
S.beta.set(true);local n=told();assert(n>0 and slot(),n)
S.beta.set(false);assert(told()==0 and not slot(),"it stays once switched off")
S.beta.set(true);assert(told()==n and slot(),"it does not come back")
''')
def words():
    """The sentences of a tank leave with him, those of who strikes too."""
    for token,first,second in (('WARRIOR','tank','arms'),('WARRIOR','arms','tank'),('PALADIN','tank','retribution')):
        vm=full(token,first,30);g=vm.globals();g.first,g.second=first,second
        vm.execute(r'''
S.beta.set(true);S.state.aim="damage"
local function look(role) S.roles.choose(role);rest();S.open();S.essential.navigate(3);S.Draw();rest();local p=sight();return p,S.text("beta.note"),p:find(S.text("beta.note"):sub(1,30),1,true)~=nil end
for _,role in ipairs({first,second,first}) do
 local p,note,there=look(role);local holds=S.roles.now.side=="hold"
 assert(there and (note==S.texts["beta.note.dungeon"])==holds,role..": "..note)
end
''')
def undo():
    """Nobody to help twice in a row: each step back gives one of them."""
    full('WARRIOR','fury',60).execute(r'''
local W,d=S.workshop,DeltaSimDB.target
S.open();S.essential.lab("prep");W.rooms.prep.part="enemy";S.Draw()
local function press(key) for _,c in pairs(S.layout()) do if c.k=="hit" and c.fn and c.tip==T(key) then c.fn();S.Draw();return end end error(key) end
local function state() local n=0;for _ in pairs(S.sheet.buffs) do n=n+1 end return (d.sunder and "on" or "off")..n end
local start=state();press("prep.noneTip");assert(state()=="off0" and start~="off0",start)
press("prep.enemyBackTip");assert(state()=="on0",state())
press("prep.noneTip");assert(state()=="off0",state());W.undo();assert(state()=="on0",state());W.undo();assert(state()==start,state())
-- Nothing to take off any more is no step.
press("prep.noneTip");local n=#S.past;press("prep.noneTip");assert(#S.past==n)
''')
def older():
    """A fight that an older version compared with a whole raid, without knowing what he had on him, asks to be simulated again."""
    full('PALADIN','retribution',60).execute(r'''
local function row(more) local r={at=1,dps=300,total=36000,duration=120,label="Vieux boss",spells={[0]=36000},model=790,sd=9,n=200,predicted={[0]=300}};for k,v in pairs(more or {}) do r[k]=v end return r end
S.state.reviews={row(),row({carried={3,1}}),row({bare=500}),row({bare=false})}
myFights();local l=S.state.reviews
assert(not l[1].model and not l[1].predicted and l[2].model==790 and l[3].model==790 and l[4].model==790)
assert(sight():find(T("real.ask"):sub(1,30),1,true))
''')
def sides():
    """No sentence of two sides stands against the number over it."""
    n=0
    for token,role,level,aim in (('PALADIN','holy',45,None),('SHAMAN','restoration',59,None),('PRIEST','holy',30,None),('PALADIN','tank',44,'damage')):
        vm=full(token,role,level);vm.globals().aim=aim
        n+=vm.execute(r'''
S.beta.set(true);if aim then S.roles.aim(aim) end;rest()
local ids={};for id,i in pairs(db.items) do if i.ilvl and i.ilvl<=level+6 and i.ilvl>=level-10 and not i.suffix and i.stats then ids[#ids+1]=id end end
table.sort(ids);local n=0
for pass=1,aim and 2 or 1 do for j=1,#ids,9 do
 local item=S.loot.parse(mockItem(ids[j]));local plan=item and S.loot.plan(item);local v=plan and S.verdict.of(item,plan)
 for _,row in ipairs(v and v.rows or {}) do
  local f=row.facts and row.facts.fights;local said=f and S.verdict.sides(row)
  if f then n=n+1 end
  if said then
   local job,hold=S.path.sides(row.facts);local mine=f.side=="hold" and hold or f.side~="hold" and job
   assert(not (mine=="gain" and f.delta<0 or mine=="loss" and f.delta>0),item.info.name..": "..f.delta.." "..said)
  end
 end
end;rest() end
return n''')
    assert n>250,n;print('%d numbers, no sentence against them OK'%n)
PARTS=('sum','met','healed','switch','words','undo','older','sides')
if __name__=='__main__':
    parallel.run('turns',[(p,()) for p in PARTS if p in sys.argv or not any(q in sys.argv for q in PARTS)])
    print('What stays when something else changes: nothing that should not OK')
