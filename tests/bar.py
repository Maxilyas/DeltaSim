"""The answer that DeltaSim gives without a fight, and its bar: better, worse or uncertain (S.path.tilt, DeltaSim/Path.lua). What
must be clear, what must stay open, what the bar shows, and a sample of it against the fights of level 60 (tools/tilt.py)."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import advice
ASK='''
V=S.verdict
SKILL={}
C_SkillInfo={GetSkillLineInfoByID=function(id) local n=SKILL[id] or 5*UnitLevel("player");return {name="line "..id,rank=n,maxRank=5*UnitLevel("player"),modifier=0} end}
function skills() mockEvent("SKILL_LINES_CHANGED");mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000) end
function ask(id,slot,suffix)
 local base=S.loot.baseline()
 local item={id=id,info=db.items[id],suffix=suffix,key="k"..id,slots={slot}}
 local row=F.row(base,F.total(base),item,slot);assert(row.list,row.error)
 local v=V.of(item,{facts={level=level,rows={row}}},{method="facts"}).rows[1]
 -- Whatever the answer: the bar never leaves its side, its half holds the gap, and nothing is a number of DPS.
 local gap,low,high,half=V.scale(v)
 assert(gap and low<=gap+1e-9 and high>=gap-1e-9 and half>=math.abs(gap) and not v.delta and v.unit==nil,item.info.name)
 local face=V.tone(v)
 assert(face~="up" or low>=0 and gap>0,item.info.name);assert(face~="down" or high<=0 and gap<0,item.info.name)
 return face,row,v
end
function lines(id,suffix,shift)
 local item=S.loot.parse(suffix and "item:"..id.."::::::"..suffix..":1:38" or mockItem(id))
 return table.concat(V.lines(item,V.of(item,S.loot.plan(item)),shift or "stats"),"\\n"):gsub("|T[^|]*native.tga:10:[^|]*|t","#"):gsub("|T[^|]*|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\\194\\160"," ")
end
'''
PALADIN="16=13042,1=3836,3=4835,5=2870,7=4831,8=4832,10=4833,11=2933"
def paladin():
    """The exchange that a player showed on 23 December 2026: a sword of 36 damage a second against an axe of 20, that said "trade-off"
    for two points of Agility."""
    vm=advice.session('PALADIN','retribution',38,'Alliance',PALADIN)
    vm.execute(ASK+'''
SKILL[44]=1;skills()
local face,row,v=ask(863,16,12751)
assert(face=="down" and row.weighed and row.direction=="loss" and V.reading(v)=="Plus de pertes que de gains",tostring(row.open))
assert(V.phrase(v)=="Moins bien que ton épée" and select(2,V.answer(v))=="Moins bien" and V.lead(v).key=="dps")
-- The short tooltip: the answer, the number that weighs the most, the bar, then what counts. The rest waits for Shift.
local short,whole=lines(863,12751),lines(863,12751,true)
assert(short:find("Moins bien   -16,9 dégâts/s",1,true) and short:find("#",1,true) and short:find("+2 Agilité",1,true) and short:find("-11 Endurance",1,true),short)
assert(not short:find("Esprit",1,true) and not short:find("vitesse",1,true) and not short:find("et non",1,true) and not short:find("DPS",1,true),short)
-- What counts for nobody of his role, like the speed that the tooltip of the worn piece has beside, stays in the window.
assert(whole:find("-11 Endurance",1,true) and whole:find("+2 Agilité",1,true) and not whole:find("vitesse",1,true) and not whole:find("hache, et non épée",1,true) and whole:find("sans combat",1,true),whole)
-- The other way round, and a real upgrade that costs some Stamina.
assert(ask(870,16)=="up")
-- An hour of practice is told, and changes nothing of the answer: the skill rises, the weapon stays.
local _,full=ask(870,16);SKILL[172]=1;skills();local face,row=ask(870,16);assert(face=="up" and row.tilt.gap==full.tilt.gap and row.tilt.low==full.tilt.low)
assert(lines(870,nil,false):find("1/190 : bien plus faible au début, à monter",1,true),lines(870,nil,false));SKILL[172]=nil;skills();assert(not lines(870,nil,false):find("à monter",1,true))
-- A caster's mace of the same level: thirty-one points of spell damage are not worth half of the weapon.
assert(ask(7721,16)=="down")
-- Every chest that this character could wear: the three answers exist, and the clear ones are the most.
local n={up=0,down=0,same=0}
for id,i in pairs(db.items) do local at=W.reach(id);if D.items[id] and not i.suffix and at and at<=38 and at>=30 and M.fits(i,5) and M.canEquip(S.live.gear,5,id) then local face=ask(id,5);n[face]=n[face]+1 end end
assert(n.up>0 and n.down>5 and n.same>3 and n.up+n.down>2*n.same,n.up.." "..n.down.." "..n.same)
''')
    print("The exchange of 23 December: worse, said and drawn; an upgrade, an hour of practice, a caster's mace, every chest OK")
def rules():
    """Each rule alone, on pieces made for it."""
    vm=advice.session('WARRIOR','arms',45,'Alliance',"16=6829,5=7913")
    vm.execute(ASK+'''
local function piece(id,t) t.name,t.q,t.ilvl,t.phase="Piece "..id,2,45,1;t.stats=t.stats or {};db.items[id]=t;return id end
local function wear(slot,id) worn39[slot]=id;mockEvent("PLAYER_EQUIPMENT_CHANGED",slot);mockDrain();S.read(true) end
local old=piece(910,{kind=5,stats={str=20,sta=10}});wear(5,old)
-- Numbers that agree need no weight. What only helps to hold on is an answer too, and its bar says how little is sure.
assert(ask(piece(911,{kind=5,stats={str=21,sta=10}}),5)=="up" and ask(piece(912,{kind=5,stats={str=20,sta=9}}),5)=="down")
-- Strength against Stamina: his to choose, unless one is nothing beside the other.
assert(ask(piece(913,{kind=5,stats={str=24,sta=1}}),5)=="same" and ask(piece(914,{kind=5,stats={str=40,sta=6}}),5)=="up")
-- Rather for it, rather against it, or neither: the words follow the lit part of the bar.
local function word(id) local _,row,v=ask(id,5);assert(row.open=="mixed",id);return V.lean(v) end
assert(word(913)==nil and word(piece(915,{kind=5,stats={str=27,sta=1}}))=="for" and word(piece(916,{kind=5,stats={str=15,sta=17}}))=="against",tostring(word(915)).." "..tostring(word(916)))
-- An effect that nobody reads can turn an answer: nothing is better than a piece that has one, whatever the numbers.
db.items[old].effects=true;local face,row=ask(914,5);assert(face=="same" and not row.weighed);db.items[old].effects=nil
-- White armor alone: it decides, and draws a bar.
DeltaSimArmor[917],DeltaSimArmor[918]=100,150;wear(5,piece(917,{kind=5,stats={}}));assert(ask(piece(918,{kind=5,stats={}}),5)=="up")
-- One weapon in place of a two-handed one: a little stronger is no answer, the talents and the blows that ask for it are lost.
local function arm(id,hand,dps,speed) return piece(id,{kind=13,wt="Sword",hand=hand,low=dps*speed,high=dps*speed,speed=speed}) end
wear(16,arm(920,4,40,3.4));assert(ask(arm(921,1,44,2.6),16)=="same" and ask(arm(922,1,24,2.6),16)=="down" and ask(arm(923,4,44,3.4),16)=="up")
-- The same damage in much quicker blows is no gain for who strikes with the whole of it.
assert(ask(arm(924,4,40.2,2),16)~="up")
-- A weapon of a type that he never learned: no answer at all, even where the weights would have given one, and every page says why.
wear(16,arm(925,4,40,3.4));db.items[925].stats={sta=9}
local can,taught=S.facts.wearable,S.facts.trained;arm(926,4,52,3.4)
local face,row=ask(926,16);assert(face=="up" and row.weighed and V.reading(row)==S.text("fact.weighed.gain"))
S.facts.wearable=function(item) if item.id==926 then return false end return can(item) end
S.facts.trained=function(info) if info==db.items[926] then return false end return taught(info) end
local base,item=S.loot.baseline(),{id=926,info=db.items[926],key="k926",slots={16}}
row=F.row(base,F.total(base),item,16);local v=V.of(item,{facts={level=level,rows={row}}},{method="facts"}).rows[1]
assert(V.answer(v)=="none" and row.open=="untrained" and not row.weighed and not row.direction and V.reading(v)~="" and V.label(v)~="",tostring(row.open))
S.facts.wearable,S.facts.trained=can,taught
-- A tank: his numbers were never measured against fights, his margins are wider.
S.roles.choose("tank");mockDrain(60000);local _,row=ask(923,16);assert(row.tilt)
for id=910,926 do db.items[id]=nil;DeltaSimArmor[id]=nil end
''')
    print("The rules: numbers that agree, Strength against Stamina, the lean, a hidden effect, armor alone, two hands for one, the speed OK")
def reward():
    """Several better rewards: one is the best when it brings more at the least than the others at the most."""
    vm=advice.session('PALADIN','retribution',38,'Alliance',PALADIN)
    vm.execute(ASK+'''
local function e(gap,low,high,slot) return {kind="read",direction="gain",slot=slot or 5,list={},tilt={gap=gap,low=low,high=high}} end
local Q=S.quests
local r=Q.decide({e(4,3,5),e(20,14,26,16),e(9,6,12)});assert(r.status=="best" and r.pick==2)
r=Q.decide({e(4,3,5),e(20,11,29,16),e(9,6,12)});assert(r.status=="several" and r.count==3 and not r.pick)
r=Q.decide({e(9,6,12),e(9,6,12)});assert(r.status=="several")
''')
    print("Several better rewards: the best is named when its margin allows it OK")
def sample(token,role):
    """A few outfits against the fights: the answers that they deny stay rare."""
    import tilt
    rows=[r for n in (21,22) for r in tilt.outfit(token,role,n,40,200,3)]
    clear=[r for r in rows if r[2] in ('gain','loss')]
    wrong=[r for r in rows if tilt.denied(r)]
    assert len(clear)>=.25*len(rows) and len(wrong)<=max(1,.05*len(clear)),(token,role,len(rows),len(clear),wrong)
    print('%s %s: %d exchanges, %d clear answers, %d denied by the fights OK'%(token,role or '',len(rows),len(clear),len(wrong)))
if __name__=='__main__':
    import parallel
    parallel.run('bar',[('paladin',()),('rules',()),('reward',()),*[('sample',w) for w in (('PALADIN','retribution'),('WARRIOR','fury'),('ROGUE',None),('MAGE','frost'),('HUNTER',None))]])
    print('The bar before level 60 OK')
