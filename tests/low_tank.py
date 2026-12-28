"""The three tanks from level 10 to 59 (docs/AVANT-60.md, « Les trois tanks »): how much longer they hold, and what they read of it.

    python tests/low_tank.py             every check, under a minute
    python tests/low_tank.py --detail    each outfit beside the reference. Add --zip <archive> to test a release

1. What a blow takes on average, how often each thing happens to it, and his life: the same as in a copy of WoWSims that accepts another
   level (tests/low_tank_refs.json, made by tools/below60/tank.py), within half a hundredth.
2. The answer: a fight tells it nowhere, no DPS is written, the number is there for the three roles from level 10 on and for them alone,
   it goes with the setting, and the same piece twice says the same.
3. More of what helps to hold never says less. Two pieces whose order a healer turns round are never told apart, and Shift says why.
4. A weapon that strikes harder and holds less stays a trade-off."""
import argparse,json,sys
from pathlib import Path
import display
STORED=Path('tests/low_tank_refs.json')
LUA=r'''
S,F,C,M,db=DeltaSim,DeltaSimFoe,DeltaSimCharacter,DeltaSimProfiles,DeltaSimCatalog
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain();S.read(true)
low={}
local own={};low.own=own
local function look(f) for i=1,40 do local name,v=debug.getupvalue(f,i);if name then own[name]=v end end end
look(F.outlasts);look(own.longer)
function low.sheet(race,talents,gear)
 return {gear=gear,ench={},suffix={},talents=C.ParseTalentString(talents) or {},race=race,buffs={},consumes={},options={}}
end
-- The blow of a creature of the table, as it lands on average, and the life.
function low.stands(b,gap)
 local x=own.outfit(S.facts.total(b),b)
 return own.takes(x,{gap,false,0,1,0})*x.every,x.life,x.worn,x.agility or 0
end
'''
def lua(token,level,**more):
    vm=display.session(token,level=level,**more);vm.execute(LUA,name='tests/low_tank.py');return vm
def table(vm,x):return vm.table_from({k:v for k,v in x})

# ---- what the reference is asked (tools/below60/tank.py)
# A tank holds a shield, and a bear what he finds.
FITS,SHIELD='M.fits(i,slot) and not taken[id]','(S.class.key=="DRUID" or (slot~=17 or i.wt=="Shield") and (slot~=16 or i.hand~=4)) and '
# The talents of his way to 60, as far as his level takes him.
TALENTS=r'''
local code;for _,b in ipairs(S.companion.builds(true)) do if b.role==wantRole and not code then code=b.code end end
local talents={};for i,s in ipairs(S.companion.steps(DeltaSimCharacter.ParseTalentString(code),{},nil)) do if i<=S.live.level-9 then local k=s.talent.key;talents[k]=(talents[k] or 0)+1 end end
'''
DRAW=TALENTS+r'''
talents.redoubt=nil -- read in the game instead: what it adds depends on how often he is struck
local gear={};for slot,id in pairs(S.live.gear) do gear[#gear+1]=slot..","..id end
local t=DeltaSimGrowth.bare("Human",S.live.level) -- the reference adds what sets another people apart
return DeltaSimCharacter.TalentString(talents),table.concat(gear," "),t.str,t.agi,t.sta,t.hp,DeltaSimGrowth.agility(S.live.level),DeltaSimGrowth.blows(S.live.level-3),DeltaSimGrowth.blows(S.live.level+1)
'''
def drawn():
    sys.path.insert(0,'tools');import advice
    # An effect on a piece is said beside the number, never counted in it.
    assert advice.SETUP.count(FITS)==1
    advice.SETUP=advice.SETUP.replace(FITS,'not i.effects and '+SHIELD+FITS)
    rows=[]
    for token,role,races in (('WARRIOR','tank',('Human','Tauren','NightElf')),('PALADIN','tank',('Human','Dwarf','Human')),('DRUID','bear',('NightElf','Tauren','NightElf'))):
        for level in (12,20,35,50):
            for luck,race in enumerate(races,1):
                vm=advice.session(token,role,level,'Horde' if luck%2 else 'Alliance','',luck,'en')
                talents,gear,*t=vm.execute(DRAW)
                for gap,blow in ((-3,t[5]),(1,t[6])):
                    rows.append({'class':token,'level':level,'race':race,'talents':talents,'gear':sorted([int(x) for x in q.split(',')] for q in gear.split()),'foe':level+gap,'blow':2*blow,
                        'bare':dict(zip(('str','agi','sta','hp','critagi'),t[:5]))})
    return rows

# ---- the checks
def reference(detail=False):
    rows=json.loads(STORED.read_text(encoding='utf8'));worst=[0,0];n=0
    for key in sorted({(r['class'],r['level']) for r in rows}):
        vm=lua(*key)
        for r in rows:
            if (r['class'],r['level'])!=key:continue
            taken,life,armor,_=vm.globals().low.stands(vm.globals().low.sheet(r['race'],r['talents'],table(vm,r['gear'])),r['foe']-r['level'])
            gap=100*(taken/r['taken']-1);more=100*(life/r['life']-1);n+=1
            if detail:print('%-8s %d against %d: a blow takes %.2f here, %.2f there (%+.2f %%); life %.0f, %.0f; armor %.0f, %.0f'%(*key,r['foe'],taken,r['taken'],gap,life,r['life'],armor,r['armor']))
            worst=[max(worst[0],abs(gap)),max(worst[1],abs(more))]
    print('%d tanks below level 60 beside WoWSims: a blow takes the same within %.2f %%, their life within %.2f %%'%(n,*worst))
    if not detail:assert worst[0]<.5 and worst[1]<.1,worst
ANSWER=r'''
S.beta.set(true)
low={}
local T=S.text
local function plain(text) return (text:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
local function said(item,v,how) return plain(table.concat((S.verdict.lines(item,v,how)),"\n")) end
-- Every piece near his level for a slot, one in so many.
local base=S.loot.baseline()
local before=F.total(base)
function low.pieces(step)
 local ids={};for id,i in pairs(db.items) do if i.ilvl and i.ilvl<=level+4 and i.ilvl>=math.max(1,level-12) and not i.suffix and i.stats then ids[#ids+1]=id end end
 table.sort(ids)
 local n,sure,torn,weapon=0,0,0,0
 for j=1,#ids,step do
  local item=S.loot.parse("item:"..ids[j])
  local v=item and S.verdict.of(item,(S.loot.plan(item)))
  for _,row in ipairs(v and v.rows or {}) do
   local f=row.facts and row.facts.fights
   if row.facts and row.tilt then
    assert(f and f.side=="hold" and f.margin>=0 and f.delta==f.delta and math.abs(f.delta)<1e3 and not row.delta,ids[j])
    n=n+1
    local face=S.verdict.answer(row)
    if n%5==0 then local g=F.row(base,before,item,row.slot).list.fights;assert(g and g.delta==f.delta and g.margin==f.margin,"twice the same: "..ids[j]) end
    -- He strikes a tenth harder with the one, and holds longer with the other.
    local struck,held=0,db.items[base.gear[16]];for _,fact in ipairs(row.facts) do if fact.key=="dps" and not fact.neutral then struck=struck+fact.delta end end
    if held and held.low and struck*f.delta<0 and math.abs(struck)>.1*(held.low+held.high)/2/held.speed then weapon=weapon+1;assert(face~="up" and face~="down","a trade-off: "..ids[j]) end
    if f.torn then torn=torn+1;assert(face~="up" and face~="down","a healer turns it round: "..ids[j]) end
    if face=="up" or face=="down" then sure=sure+1 end
    -- What the lines say of it: its number, never a DPS.
    if #v.rows==1 and n%5==0 then
     local short,long=said(item,v,"stats"),said(item,v,true)
     assert((math.abs(f.delta)<.05 or short:find(S.facts.cell(f).text,1,true) or S.verdict.against(row) and short:lower():find(T(S.facts.said("tip.even",f),S.facts.within(f)):lower(),1,true)) and long:find(T("tip.beta"),1,true) and not short:find("DPS",1,true) and not long:find("DPS",1,true),short.."\n====\n"..long)
     assert((long:find(T("beta.torn"),1,true)~=nil)==(f.torn~=nil and row.open=="mixed"),long)
    end
   end
  end
 end
 return n,sure,torn,weapon
end
-- One more of something never leaves him weaker; the same outfit is worth nothing more.
function low.more()
 local function with(word,n)
  local t={stats={},weapons=before.weapons};for k,v in pairs(before.stats) do t.stats[k]=v end
  t.stats[word]=(t.stats[word] or 0)+n
  return DeltaSimFoe.outlasts(base,base,5,before,t)
 end
 local same=with("sta",0);assert(same.delta==0 and same.margin==0 and not same.torn)
 for _,word in ipairs({"sta","armorValue","def","dodge","dodgep","parry","parryp","block","blockp","blockv","agi","hp","hp5"}) do
  local last=0
  for _,n in ipairs({1,4,12}) do
   local f=with(word,n)
   local serves=not (S.class.key=="DRUID" and (word:find("^parry") or word:find("^block")) or word:find("^block") and not (db.items[base.gear[17]] or {wt="Shield"}).wt=="Shield")
   assert(f.delta>=last-1e-9 and (not serves or f.delta>last or word=="blockv" and last>0),word.." "..n..": "..f.delta.." after "..last)
   assert(not f.torn or word=="hp5",word)
   last=f.delta
  end
  local back=with(word,-1);assert(back.delta<=1e-9)
 end
end
function low.off()
 assert(S.beta.answers() and S.beta.answer()=="hold" and not S.beta.on())
 S.beta.set(false);assert(S.beta.answers() and S.beta.answer()==nil)
 local item=S.loot.parse("item:"..base.gear[7]);local other=F.row(base,before,item,7)
 assert(not (other.list or {}).fights);S.beta.set(true)
end
'''
def answers():
    sys.path.insert(0,'tools');import advice
    advice.SETUP=advice.SETUP.replace(FITS,SHIELD+FITS)
    n=sure=torn=weapon=0
    for token,role,levels in (('WARRIOR','tank',(10,34,59)),('PALADIN','tank',(16,45)),('DRUID','bear',(10,19,41))):
        for level in levels:
            code=advice.session(token,role,level).execute(TALENTS+'return DeltaSimCharacter.TalentString(talents)')
            for lang in ('fr','en')[:1+(level in (34,45,19))]:
                vm=advice.session(token,role,level,'Horde' if level%2 else 'Alliance','',level%4+1,lang,code);vm.execute(ANSWER,name='tests/low_tank.py')
                vm.execute('low.off();low.more()')
                got=vm.eval('{low.pieces(%d)}'%(9 if lang=='fr' else 31));n+=got[1];sure+=got[2];torn+=got[3];weapon+=got[4]
                assert not vm.eval('S.lastDrawError')
    assert weapon>20 and torn>20
    print('%d exchanges of a tank from level 10 to 59: %.0f %% told for sure, %.0f %% left to his healer, %d weapons against what he holds; no DPS written, more never holds less OK'%(n,100*sure/n,100*torn/n,weapon))
def elites():
    """The elites that his survival is worked out with and those of his fights are the same, and it is their own level that makes them strong."""
    vm=lua('DRUID',41) # no shield: what a blow takes goes as its strength
    for level in range(10,60):
        met,strong=vm.execute('''local b=low.sheet("Tauren","",{});local x,level=low.own.outfit(S.facts.total(b),b),%d;x.level=level
local m=F.meets(level);return m,low.own.takes(x,{-3,1,0,1,0})/low.own.takes(x,{-3,false,0,1,0})'''%level)
        assert met.level==level-3 and met.hard==(1.5 if level-3<40 else 2.3) and abs(strong-met.hard)<1e-9,(level,met.level,met.hard,strong)
    print('The elites of a dungeon strike as hard in his survival as in his fights, from level 10 to 59 OK')
def nobody():
    """Who strikes, who is too young, who is level 60: none of it."""
    sys.path.insert(0,'tools');import advice
    for token,role,level in (('WARRIOR','arms',30),('WARRIOR','tank',9),('DRUID','cat',30),('WARRIOR','tank',60),('PALADIN','tank',60)):
        vm=advice.session(token,role,level);vm.execute('S.beta.set(true)')
        assert not vm.eval('S.beta.answers()') and vm.eval('S.beta.answer()') is None,(token,role,level)
    # Without his talents nothing is known of what he takes.
    vm=advice.session('WARRIOR','tank',30,talents='--05');vm.execute('S.beta.set(true);local b=S.loot.baseline();local u=F.total(b);assert(DeltaSimFoe.outlasts(b,b,5,u,u));b.needsTalents=true;local t=F.total(b);local f=DeltaSimFoe.outlasts(b,b,5,t,t);assert(f==nil)')
    print('Nothing of it for who strikes, below level 10, at level 60 or without talents OK')
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--zip');args.add_argument('--detail',action='store_true');a=args.parse_args()
    reference(a.detail)
    if not a.detail:elites();answers();nobody();print('Low tanks OK')
