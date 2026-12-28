"""The four healers from level 10 to 59 (docs/AVANT-60.md, « Les quatre soigneurs »): how much more they give back, and what they read of it.

    python tests/low_healer.py             every check, under a minute
    python tests/low_healer.py --detail    each class and each range of levels beside its real dungeons

1. The formula (DeltaSim/Dungeon.lua) beside the same one written apart, for outfits and talents drawn by lot: to the last digit.
2. The same formula beside real whole dungeons (tests/low_healer_refs.json, made by tools/below60/healing.py): what one point of Intellect,
   Spirit and mana every five seconds was worth there, when the mana was gone and over the whole run, within a third for each class. Then what
   Intellect is worth half-way, as two measures that owe nothing to each other say it.
3. The weights of Path.lua are the middle of that formula for a usual outfit, a quarter more or less, and those of level 60 did not move.
4. The answer: nothing is told for sure when a group in danger and a quiet dungeon disagree; the number and its margin are written, never a DPS or
   HPS; more never gives back less; it goes with the setting."""
import argparse,json,random,statistics as st,sys
from pathlib import Path
import modules
STORED=Path('tests/low_healer_refs.json')
ROLES={'PRIEST':('disc','holy'),'DRUID':('restoration',),'SHAMAN':('restoration',),'PALADIN':('holy',)}
STATS=('int','spi','mp5')
# What the addon says of an outfit: the mana that he has, then what one point of healing, Intellect, Spirit and mana brings when somebody is in
# danger, over a whole dungeon, and when his mana is gone.
MINE=r'''
function mine(level,talents,stats)
 local D=DeltaSimDungeon
 DeltaSim.live={level=level}
 local b,s={race="Human",talents={}},{}
 for k,v in pairs(talents) do b.talents[k]=v end
 for k,v in pairs(stats) do s[k]=v end
 local a,out=D.outfit({stats=s},b),{}
 for _,word in ipairs({"heal","int","spi","mp5"}) do
  local was=s[word];s[word]=(was or 0)+1
  local new,dry=D.outfit({stats=s},b),D.usual.dry
  s[word]=was
  local danger,run=D.gains(a,new,D.usual)
  D.usual.dry=1;local gone=D.gains(a,new,D.usual);D.usual.dry=dry
  out[#out+1]=danger;out[#out+1]=run;out[#out+1]=gone
 end
 return a.mana,unpack(out)
end'''
def worth(vm,level,talents,stats):
    """One point of each of the three, in points of healing: in danger, over the dungeon, when the mana is gone."""
    _,*o=vm.globals().mine(level,vm.table_from(talents),vm.table_from(stats));return {w:[o[3*j+k+3]/o[k] for k in range(3)] for j,w in enumerate(STATS)}

# ---- the formula, written apart
HABITS=dict(dry=.2,bars=1.5,each=66,still=.3,run=11,long=102,calm=.44)
KIND={'DRUID':(.85,.95,0),'PALADIN':(.9,.75,0),'PRIEST':(.7,.9,0),'SHAMAN':(.95,1.6,.02)}
KEEPS={'meditation':(0,.17,.33,.5),'reflection':(0,.17,.33,.5),'mindfulness':(0,.17,.33,.5),'reverence':(0,.15,.3)}
def expected(kind,level,bare,luck,t,old,new):
    fed,strong,globes=KIND[kind];strong*=(50+level**2/4)*(.65 if kind=='SHAMAN' and level>=40 else 1);h=HABITS;v=lambda w:t.get(w,0)
    keep=max(l[v(w)] for w,l in KEEPS.items())
    def him(s):
        mind=(bare['int']+s['int'])*(1+.03*v('mentalStrength')+.02*v('heartOfTheWild')+.02*v('divineIntellect'));soul=(bare['spi']+s['spi'])*(1+.05*v('livingSpirit'));crit=(5+luck*mind+s['cr']/14)/100
        breath=soul/4 if soul<=50 else 12.5+(soul-50)/8
        flow=lambda seconds,still:seconds*(s['mp5']/5+breath*still+breath*keep*(1-still))
        return dict(bar=bare['mana']-280+15*mind,low=flow(h['each'],h['still']),long=flow(h['long'],h['calm']),
            heal=(strong+s['heal']+(.05*v('spiritualGuidance')+.65*v('bloom'))*soul)*(1+crit*(.5+.05*v('holyPower'))),price=1-.14*v('illumination')*crit)
    a,b=him(old),him(new);more=(b['bar']-a['bar'])/a['bar'];size=1+fed*(b['heal']/a['heal']-1);thrift=size*a['price']/b['price']
    gone=thrift*(1+more/h['bars']+more*globes+(b['low']-a['low'])/a['bar'])
    return .8*size+.2*gone-1,thrift*(1+more/h['run']+more*globes+(b['long']-a['long'])/a['bar'])-1
def formula():
    dice=random.Random(7);worst=0
    for kind in ROLES:
        vm=modules.load(kind)
        there=vm.eval('''function(level,talents,old,new) DeltaSim.live={level=level};local t={} for k,v in pairs(talents) do t[k]=v end
 local function him(s) local o={};for k,v in pairs(s) do o[k]=v end;return DeltaSimDungeon.outfit({stats=o},{race="Dwarf",talents=t}) end
 return DeltaSimDungeon.gains(him(old),him(new),DeltaSimDungeon.usual) end''')
        for _ in range(60):
            level=dice.randint(10,59);bare=vm.eval('DeltaSimGrowth.bare("Dwarf",%d)'%level);bare={w:bare[w] for w in ('int','spi','mana')}
            talents={w:dice.randint(0,n) for w,n in dict(mentalStrength=5,heartOfTheWild=5,divineIntellect=5,livingSpirit=3,spiritualGuidance=5,bloom=1,holyPower=5,illumination=5,meditation=3,reflection=3,mindfulness=3,reverence=2).items() if dice.random()<.6}
            draw=lambda:{'int':dice.randint(0,2*level),'spi':dice.randint(0,2*level),'heal':dice.randint(0,4*level),'mp5':dice.randint(0,9),'cr':dice.randint(0,20)}
            old,new=draw(),draw();said=there(level,vm.table_from(talents),vm.table_from(old),vm.table_from(new))
            for a,b in zip(said,expected(kind,level,bare,vm.eval('DeltaSimGrowth.intellect(%d)'%level),talents,old,new)):worst=max(worst,abs(a-b))
    print('240 exchanges beside the same formula written apart: %.1e at most'%worst);assert worst<1e-9

# ---- real dungeons
def real(detail=False):
    D=json.loads(STORED.read_text(encoding='utf8'));rows=[dict(zip(D['columns'],r)) for r in D['rows']];VM={}
    for r in rows:
        vm=VM.get(r['class']) or VM.setdefault(r['class'],modules.load(r['class']));vm.execute(MINE);r['addon']=worth(vm,r['level'],r['talents'],r['stats'])
    groups=[(k,[r for r in rows if r['class']==k]) for k in ROLES]+[('%d to %d'%(a,b-1),[r for r in rows if a<=r['level']<b]) for a,b in ((10,20),(20,30),(30,40),(40,50),(50,60))]
    for name,l in groups:
        for j,w in enumerate(STATS):
            for at,seen in ((2,'gone'),(1,'run')):
                # The dungeon played again, in two ways, and the account of his mana: each is one measure.
                columns=zip(*[r[seen][w] for r in l if r[seen]]);found=[st.median(v for v in c if v is not None) for c in columns]
                mine=st.median(r['addon'][w][at] for r in l)
                if detail:print('%-9s %3d dungeons, one point of %-3s %-28s measured %s, here %.2f'%(name,len(l),w,'when his mana is gone' if at==2 else 'over the whole dungeon',' and '.join('%.2f'%f for f in found),mine))
                # Fewer dungeons in ten levels than in a class: there the measures can be far from each other, and hold it between them.
                low,high=(st.mean(found),)*2 if name in ROLES else (min(found),max(found));assert .67*low<mine<1.5*high,(name,w,seen,found,mine)
        half=[st.median(r['half'][k] for r in l if r['half'][k]) for k in (0,1)];mine=st.median((r['addon']['int'][0]+r['addon']['int'][1])/2 for r in l)
        if detail:print('%-9s one point of Intellect half-way: %.2f played again, %.2f by the account, %.2f here'%(name,*half,mine))
        assert .67<half[0]/half[1]<1.5 and all(.67<mine/h<1.5 for h in half),(name,half,mine)
    print('%d whole dungeons of %d healers, from level %d to %d: what mana is worth there is what the addon says, within a third OK'%(len(rows),len({r['who'] for r in rows}),min(r['level'] for r in rows),max(r['level'] for r in rows)))

# ---- the weights
# A usual healer: what the outfits of the reports give in the middle, by class and level, then the talents that most of them have there.
USUAL={'PRIEST':((25,(8,18,65,0),dict(meditation=1,mentalStrength=2)),(35,(25,34,130,7),dict(meditation=2,mentalStrength=4)),(45,(53,48,208,4),dict(meditation=1,mentalStrength=2,spiritualGuidance=3))),
 'DRUID':((25,(4,9,42,0),dict(reflection=2,heartOfTheWild=3)),(35,(30,28,153,5),dict(reflection=2,heartOfTheWild=4,livingSpirit=1)),(45,(42,45,195,5),dict(reflection=3,heartOfTheWild=4,livingSpirit=2))),
 'SHAMAN':((25,(8,11,26,5),dict(mindfulness=3)),(35,(37,81,105,2),dict(mindfulness=3)),(45,(40,54,134,4),dict(mindfulness=3))),
 'PALADIN':((25,(0,0,8,0),dict(reverence=1,divineIntellect=1,illumination=2)),(35,(13,11,69,2),dict(reverence=1,illumination=3)),(45,(26,37,91,3),dict(reverence=2,divineIntellect=1,illumination=5,holyPower=2)))}
SIXTY={'PRIEST':(2.6,1,3),'DRUID':(1.4,2,2.6),'SHAMAN':(1.8,1,2.1),'PALADIN':(2,.8,2.3)}
def weights():
    for kind,rows in USUAL.items():
        for role in ROLES[kind]:
            vm=modules.load(kind+'.'+role);vm.execute(MINE)
            weigh=vm.eval('function(level,talents) DeltaSim.live={level=level,talents=talents};local w=DeltaSim.path.weights();return w.int/w.heal,w.spi/w.heal,w.mp5/w.heal end')
            for level,worn,talents in rows:
                for more in ({},{'bloom':1}) if kind=='DRUID' else ({},):
                    t=dict(talents,**more);mine=worth(vm,level,t,dict(zip(('int','spi','heal','mp5'),worn)))
                    for w,one in zip(STATS,weigh(level,vm.table_from(t))):assert .75<one/((mine[w][0]+mine[w][1])/2)<1.33,(kind,level,w,one,mine[w])
            assert all(abs(a-b)<1e-9 for a,b in zip(weigh(60,vm.table_from({'bloom':1})),SIXTY[kind])),kind
    print('The weights of the four healers are the middle of that formula from level 25 to 45, and at level 60 what they were OK')

# ---- the answer
ANSWER=r'''
S.beta.set(true)
low={}
local T,D=S.text,DeltaSimDungeon
local function plain(text) return (text:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
local function said(item,v,how) return plain(table.concat((S.verdict.lines(item,v,how)),"\n")) end
local base=S.loot.baseline()
local before=F.total(base)
-- Every piece near his level for a slot, one in so many.
function low.pieces(step,there)
 local ids={};for id,i in pairs(db.items) do if i.ilvl and i.ilvl<=level+4 and i.ilvl>=math.max(1,level-12) and not i.suffix and i.stats and (i.stats.int or i.stats.spi or i.stats.heal or i.stats.mp5) then ids[#ids+1]=id end end
 table.sort(ids)
 local n,sure,torn=0,0,0
 for j=1,#ids,step do
  local item=S.loot.parse("item:"..ids[j])
  local v=item and S.verdict.of(item,(S.loot.plan(item)))
  for _,row in ipairs(v and v.rows or {}) do
   local f=row.facts and row.facts.fights
   if row.facts and row.tilt then
    assert(f and f.side=="heal" and f.margin>=0 and f.delta==f.delta and math.abs(f.delta)<1e3 and not row.delta,ids[j])
    n=n+1
    -- The two ends, asked again.
    local t=S.loot.trial(base,item,row.slot)
    local danger,run=D.gains(D.outfit(before,base),D.outfit(F.total(t),t),D.usual)
    assert(math.abs(50*(danger+run)-f.delta)<1e-9 and (f.torn~=nil)==(danger*run<0) and math.abs(f.delta)+f.margin>=100*math.max(math.abs(danger),math.abs(run))-1e-9,ids[j])
    -- The habits of those who heal at that age are not quite the usual ones: the margin holds what they would give.
    if there then local x,y=D.gains(D.outfit(before,base),D.outfit(F.total(t),t),there);assert(math.abs(50*(x+y)-f.delta)<=f.margin+1e-9,"outside of the margin with the habits of his level: "..ids[j]) end
    local face=S.verdict.answer(row)
    if f.torn then torn=torn+1;assert(face~="up" and face~="down","a quiet dungeon turns it round: "..ids[j]) end
    if face=="up" or face=="down" then sure=sure+1;assert(math.abs(f.delta)<1e-9 or (face=="up")==(f.delta>0),"against its own number: "..ids[j]) end
    if #v.rows==1 and n%5==0 then
     local short,long=said(item,v,"stats"),said(item,v,true)
     assert((math.abs(f.delta)<.05 or short:find(S.facts.cell(f).text,1,true) or S.verdict.against(row) and short:lower():find(T(S.facts.said("tip.even",f),S.facts.within(f)):lower(),1,true)) and long:find(T("tip.beta"),1,true) and not (short..long):find("DPS",1,true) and not (short..long):find("HPS",1,true),short.."\n====\n"..long)
     assert((long:find(T("beta.torn"..f.better),1,true)~=nil)==(f.torn~=nil and row.open=="mixed"),long)
    end
   end
  end
 end
 return n,sure,torn
end
function low.more()
 local function with(word,n)
  local t={stats={},weapons=before.weapons};for k,v in pairs(before.stats) do t.stats[k]=v end
  t.stats[word]=(t.stats[word] or 0)+n
  return D.answer(base,base,5,before,t)
 end
 local same=with("heal",0);assert(same.delta==0 and same.margin==0 and not same.torn)
 for _,word in ipairs({"heal","int","spi","mp5","cr","mana"}) do
  local last=0
  for _,n in ipairs({1,4,12}) do local f=with(word,n);assert(f.delta>last and f.margin<f.delta and not f.torn,word.." "..n);last=f.delta end
  local less=with(word,-1);assert(less.delta<0 and less.margin<-less.delta,word)
 end
end
function low.off()
 assert(S.beta.answers() and S.beta.answer()=="heal" and not S.beta.on())
 S.beta.set(false);assert(S.beta.answers() and S.beta.answer()==nil)
 local item=S.loot.parse("item:"..base.gear[7]);local other=F.row(base,before,item,7)
 assert(not (other.list or {}).fights);S.beta.set(true)
end
'''
def learned(token,level):
    """The usual talents of the nearest level, as a string of the game."""
    vm=modules.load(token);return vm.eval('DeltaSimCharacter.TalentString')(vm.table_from(min(USUAL[token],key=lambda r:abs(r[0]-level))[2]))
# What healers do from level 10 to 19 and from 50 on, where fewer dungeons were read (tools/below60/healing.py prints it): a bar lasts less time for the youngest, more for the oldest.
AGES=((10,20,dict(dry=.2,bars=1.6,each=64,still=.31,run=10.4,long=73,calm=.44,fed=1)),(50,60,dict(dry=.2,bars=1.3,each=90,still=.34,run=15.9,long=128,calm=.48,fed=1)))
def answers():
    sys.path.insert(0,'tools');import advice
    n=sure=torn=0
    for token,role,levels in (('PALADIN','holy',(15,42,59)),('PRIEST','holy',(14,20)),('PRIEST','disc',(45,)),('DRUID','restoration',(12,20,45)),('SHAMAN','restoration',(17,24,45,56))):
        for level in levels:
            code=learned(token,level)
            for lang in ('fr','en')[:1+(level in (42,20))]:
                vm=advice.session(token,role,level,'Horde' if level%2 and token!='PALADIN' else 'Alliance','',level%4+1,lang,code);vm.execute(ANSWER,name='tests/low_healer.py')
                vm.execute('low.off();low.more()')
                habits=next((vm.table_from(h) for a,b,h in AGES if a<=level<b),None)
                got=vm.eval('function(step,there) return {low.pieces(step,there)} end')(5 if lang=='fr' else 23,habits);n+=got[1];sure+=got[2];torn+=got[3]
                assert not vm.eval('S.lastDrawError')
    print('%d exchanges of a healer from level 12 to 59: %.0f %% told for sure, %.0f %% where a danger and a quiet dungeon disagree, never told; no DPS written, more never gives back less OK'%(n,100*sure/n,100*torn/n))
def nobody():
    """Who strikes, who is too young, who is level 60: none of it."""
    sys.path.insert(0,'tools');import advice
    for token,role,level in (('PRIEST','shadow',30),('PALADIN','retribution',30),('PRIEST','holy',9),('PRIEST','holy',60),('DRUID','restoration',60)):
        vm=advice.session(token,role,level);vm.execute('S.beta.set(true)')
        assert vm.eval('S.beta.answer()') is None,(token,role,level)
    code=learned('PRIEST',30)
    vm=advice.session('PRIEST','holy',30,'Alliance','',1,'fr',code);vm.execute('S.beta.set(true);local b=S.loot.baseline();b.needsTalents=nil;local u=F.total(b);assert(DeltaSimDungeon.answer(b,b,5,u,u));b.needsTalents=true;assert(DeltaSimDungeon.answer(b,b,5,u,u)==nil)')
    print('Nothing of it for who strikes, below level 10, at level 60 or without talents OK')
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--zip');args.add_argument('--detail',action='store_true');a=args.parse_args()
    real(a.detail)
    if not a.detail:formula();weights();answers();nobody();print('Low healers OK')
