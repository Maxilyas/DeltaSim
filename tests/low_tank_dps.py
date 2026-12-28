"""What the three tanks deal from level 10 to 59, when they ask for it (docs/AVANT-60.md, « Les dégâts d’un tank »).

    python tests/low_tank_dps.py             every check, about two minutes
    python tests/low_tank_dps.py --detail    each fight, then each technique, beside the reference. Add --zip <archive> to test a release

1. The same fights as in a copy of WoWSims that accepts another level (tests/low_tank_dps_refs.json, made by tools/below60/tank.py --fights):
   character by character, level by level, technique by technique, and the same sheets.
2. No talents, no missing shield, no missing rank and no creature ever break a fight, a fight is the same twice, and nothing is played that
   he has not learned.
3. The choice (tests/beta.py asks the estimates and the pages): « Ton but » offers to hold or his damage, no threat, and each answer is of the kind that he asked for. What he chose for level
   60 is not lost below it. Who holds reads the same as before."""
import argparse,json,math,statistics as st,sys
from pathlib import Path
import display
REFS=Path('tests/low_tank_dps_refs.json')
LUA=r'''
S,F,C,M,E,db=DeltaSim,DeltaSimFoe,DeltaSimCharacter,DeltaSimProfiles,DeltaSimEngine,DeltaSimCatalog
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
S.beta.set(true);S.roles.choose(role);S.roles.aim("damage");mockDrain(60000)
low={}
function low.sheet(level,race,talents)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs={},consumes={},stones={},poisons={},options={},race=race,level=level,at=level,warnings={},name="low",loose=true}
end
function low.settings(seconds,spread,level)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=DeltaSimGrowth.creature(level),front=true}}
end
function low.play(b,d,n,seed)
 assert(F.on(),"no fight of a tank here")
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do out[#out+1]=string.format("%s|%.9g|%.9g|%.9g|%.9g|%.9g|%.9g|%.9g",name,a.dps,a.casts,a.hits,a.crits,a.miss,a.dodge,a.ticks) end
 return r.dps,r.stdev,table.concat(out,";"),p
end
-- ---- any legal talents: seed, then how many points
local seed=1
local function u() seed=seed*16807%2147483647;return seed/2147483647 end
function low.any(level,k)
 seed=(level*104729+k*1299709+7919)%2147483647;for _=1,4 do u() end
 local own,t,left={},{},level-9
 for _,tree in ipairs(DeltaSimData.talentTrees) do for _,q in ipairs(tree.talents) do own[#own+1]={q.key,q.max} end end
 for _=1,6000 do
  if left<=0 then break end
  local q=own[math.floor(u()*#own)+1];local had=t[q[1]]
  if (had or 0)<q[2] then t[q[1]]=(had or 0)+1;if M.validTalents(t) then left=left-1 else t[q[1]]=had end end
 end
 return C.TalentString(t)
end
'''
STORM=r'''
-- Any piece of his level in any place, with or without a shield, any habit, ranks that he lacks, one creature or eight.
local function pick(t) return t[math.floor(u()*#t)+1] end
local arms={}
function low.storm(level,k)
 local b=low.sheet(level,pick({"Human","Tauren","NightElf","Dwarf"}),low.any(level,k))
 if not arms[level] then
  local a={};arms[level]=a
  for id,i in pairs(db.items) do local at=DeltaSimLevels[id] or 60;if at<=level and at>=level-15 then for _,slot in ipairs(M.slots) do if M.fits(i,slot) then a[slot]=a[slot] or {};table.insert(a[slot],id) end end end end
  for _,l in pairs(a) do table.sort(l) end
 end
 for _,slot in ipairs(M.slots) do local l=arms[level][slot];if l and (slot==16 or u()<.6) then local id=pick(l);if M.canEquip(b.gear,slot,id) then b.gear[slot]=id end end end
 for _,o in ipairs({"rend","thunder","cooldowns","noConsecration","noShock","noFaerie","noLacerate","bloodless","noEnrage","noRoar"}) do if u()<.2 then b.options[o]=u()<.5 end end
 if u()<.2 then b.options.sunder=pick({"keep","none"}) end
 if u()<.2 then b.options.seal="righteous" end
 if u()<.4 then b.lack={[16]=math.floor(u()*5*level)} end
 if u()<.4 then b.unlearned={};for _,rows in pairs(ranks) do if type(rows)=="table" and type(rows[1])=="table" then for _,r in ipairs(rows) do if u()<.4 then b.unlearned[r[1]]=true end end end end end
 local d=low.settings(3+u()*40,u()*3,math.max(1,math.min(63,level+math.floor(u()*9)-5)))
 d.target.mob,d.target.count,d.target.hard=math.floor(u()*11),pick({1,2,2,3,5,8}),pick({1,1.5,2.3})
 local p=M.build(b,d)
 if p.error then return p.error end
 local r,again=E.Run(p,3,k),E.Run(M.build(b,d),3,k)
 assert(r.dps==r.dps and r.dps>=0 and r.dps<1e5,"a strange number")
 for i=1,3 do assert(r.samples[i]==again.samples[i],"not the same twice") end
 assert(not r.beside,"a measure that nobody checked")
 local known=S.class.combat.known(p)
 for name,a in pairs(r.abilities) do assert(a.casts==0 or not words[name] or known[words[name]],name.." is not learned at level "..level) end
 return r.dps
end
'''
ROLE={'WARRIOR':'tank','PALADIN':'tank','DRUID':'bear'}
def lua(token,level):
    vm=display.session(token,level=level);vm.globals().role=ROLE[token];vm.execute(LUA,name='tests/low_tank_dps.py');return vm
def sheet(vm,r):
    b=vm.globals().low.sheet(r['level'],r['race'],r['talents'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for k,v in r.get('options',{}).items():b.options[k]=v
    if r['class']=='PALADIN':
        for k in ('noCrusader','noConsecration'):
            if b.options[k] is None:b.options[k]=True # the beta says so (Beta.lua, habits)
    d=vm.globals().low.settings(r['seconds'],5,r['foe'])
    if r.get('count'):d.target.count=r['count']
    if r.get('mob'):d.target.mob=r['mob']
    return b,d
NAMES={'other_id:OtherActionAttack tag:14':'Main Hand','other_id:OtherActionAttack tag:1':'Main Hand','412609':'Deep Wounds','456544':'Shieldsworn','other_id:OtherActionAttack tag:1326084':'Reckoning','1311015':"Templar's Bulwark",'414647':'Lacerate'}
RANKS={'WARRIOR':dict(heroic='Heroic Strike',cleave='Cleave',rend='Rend',sunder='Sunder Armor',bash='Shield Slam',revenge='Revenge',clap='Thunder Clap',guard='Shield Block'),
 'PALADIN':dict(strike='Holy Strike',ground='Consecration',exorcism='Exorcism',shock='Holy Shock',shield='Holy Shield',aura='Retribution Aura'),
 'DRUID':dict(maul='Maul',gore='Primal Bite',swipe='Swipe',lacerate='Lacerate')}
TABLE={'WARRIOR':'DeltaSimWarriorRanks','PALADIN':'DeltaSimPaladinRanks','DRUID':'DeltaSimStrikeRanks'}
MORE={'PALADIN':{**dict.fromkeys(map(str,(1311647,1311654,20231,20415,20416,20417,20418)),'Seal of Fury'),**dict.fromkeys(map(str,(1311650,1311655,20183,20411,20412,20413,20414)),'Judgement of Fury'),
 **dict.fromkeys(map(str,(1280345,1280346,1280347,1280348,1280349)),'Consecration'),**dict.fromkeys(map(str,(1311604,25912,25911,25902)),'Holy Shock'),
 **dict.fromkeys(map(str,(20187,*range(20280,20287))),'Judgement of Righteousness'),**dict.fromkeys(map(str,(25713,*range(25735,25743))),'Seal of Righteousness')}}
def named(vm,token):
    out=dict(NAMES,**MORE.get(token,{}))
    for word,name in RANKS[token].items():
        for q in vm.globals()[TABLE[token]][word].values():out[str(int(q[1]))]=name
    return out
def gaps(n,detail=False,file=REFS):
    data=json.loads(Path(file).read_text(encoding='utf8'));by,parts,count={},{},{}
    for key in sorted({(r['class'],r['level']) for r in data}):
        vm=lua(*key);low=vm.globals().low
        for j,r in enumerate(data):
            if (r['class'],r['level'])!=key:continue
            theirs={}
            for k,v in r['by'].items():
                k=MORE.get(r['class'],{}).get(k,k);theirs[k]=[a+b for a,b in zip(theirs.get(k,[0]*len(v)),v)]
            r['by']=theirs
            b,d=sheet(vm,r);got=low.play(b,d,n*20//r['seconds'],1000+j)
            assert not isinstance(got,str),(r['kind'],r['level'],got)
            dps,sd,names,p=got;mine={}
            for x in names.split(';'):
                name,*v=x.split('|');name='Main Hand' if name=='Paw' else name
                mine[name]=[float(q) for q in v]
            gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/(n*20//r['seconds'])**.5,r['sd']/r['n']**.5)/r['dps']
            if detail:
                print('%3d %-7s %-14s level %d against %d, %d s x%d %-22s WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(j,r['class'],r['kind'],r['level'],r['foe'],r['seconds'],r.get('count') or 1,r['talents'],r['dps'],dps,gap,chance))
                if detail=='full':
                    for name in sorted(set(mine)|set(r['by']),key=lambda k:-(r['by'].get(k) or mine[k])[0]):
                        for who,v in (('WoWSims',r['by'].get(name)),('here',mine.get(name))):
                            if v:print('      %-18s %-8s dps %.3f casts %.3f hits %.3f crits %.3f miss %.3f avoided %.3f ticks %.3f'%(name,who,*v))
            for k,w in zip(('strength','agility','stamina','ap','sp','maxHealth','mana','hit','crit'),r['stats']):
                if p[k] is not None and not (k in('mana','sp') and r['class']!='PALADIN'):assert abs(p[k]+(r.get('shout') or 0)*(k=='ap')-w)<{'stamina':1.01,'maxHealth':16}.get(k,.06),(r['class'],r['kind'],r['level'],k,'WoWSims',w,'here',p[k])
            assert detail or abs(gap)<.5+3*chance,(r['class'],r['kind'],r['level'],r['foe'],'WoWSims',r['dps'],'here',dps,'gap',gap,'chance',chance)
            by.setdefault(r['class'],[]).append((gap,chance));count[r['class']]=count.get(r['class'],0)+1
            for name in set(r['by'])|set(mine):
                q=parts.setdefault((r['class'],name),[0,0]);q[0]+=(mine.get(name,[0])[0]-r['by'].get(name,[0])[0])/r['dps'];q[1]+=r['by'].get(name,[0])[0]/r['dps']
    for token,l in by.items():
        mean=st.mean(g for g,_ in l);chance=math.hypot(*(c for _,c in l))/len(l)
        print('%s: %d fights beside WoWSims, %+.2f %% (chance %.2f), %.2f %% apart on average, %.2f %% at most, each %.2f times its chance (0.80 for chance alone)'%(token,len(l),mean,chance,st.mean(abs(g) for g,_ in l),max(abs(g) for g,_ in l),st.mean(abs(g)/c for g,c in l)))
        assert detail or abs(mean)<.2+3*chance,(token,mean)
    for (token,name),(off,share) in sorted(parts.items(),key=lambda q:(q[0][0],-q[1][1])):
        off,share=100*off/count[token],100*share/count[token]
        if detail:print('  %-8s %-20s %5.1f %% of the damage, %+.2f points apart'%(token,name,share,off))
        assert detail or abs(off)<.25,(token,name,'points of the whole',off)
def storm(each=5):
    n=0;said=set()
    for token in ROLE:
        for level in range(10,60,3):
            vm=lua(token,level);g=vm.globals()
            g.ranks,g.words=g[TABLE[token]],vm.table_from({v:k for k,v in RANKS[token].items() if k!='aura'})
            vm.execute(LUA.split('-- ---- any legal talents')[1].join(('-- ',STORM)),name='tests/low_tank_dps.py')
            for k in range(each):
                got=g.low.storm(level,k+1)
                if isinstance(got,str):said.add(got)
                else:n+=1
    assert n>.8*len(ROLE)*17*each and len(said)<=2,(n,said)
    print('%d tanks of any talents, levels 10 to 58: no error, the same fights twice, nothing that is not learned OK'%n)
CHOICE=r'''
local T=S.text
local function plain(text) return (text:gsub("|T.-|t",""):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")) end
local base=S.loot.baseline()
local ids={};for id,i in pairs(db.items) do if i.ilvl and i.ilvl<=level+9 and i.ilvl>=level-8 and not i.suffix and i.stats then ids[#ids+1]=id end end
table.sort(ids)
local function rest() for _=1,60 do pcall(mockDrain,300);if not S.beta.awake and S.auto.idle() then return end end error("the beta never rests") end
local function told()
 local out={}
 for pass=1,2 do
  for j=1,#ids,23 do
   local item=S.loot.parse(mockItem(ids[j]));local v=item and S.verdict.of(item,(S.loot.plan(item)))
   out[ids[j]]=v and v.rows and {rows=v.rows,short=plain(table.concat((S.verdict.lines(item,v,"stats")),"\n")),long=plain(table.concat((S.verdict.lines(item,v,true)),"\n"))} or nil
  end
  rest()
 end
 return out
end
local function row()
 local rows={};S.roles.settings(rows)
 for _,r in ipairs(rows) do if r.key=="aim" then return r end end
end
-- To hold is the usual one, and the two answers that are proven are offered: no threat.
S.beta.set(true)
local first=row();assert(first and #first.options==2 and first.options[1].on and first.options[1].label==T("aim.hold") and first.options[2].label==T("aim.damage") and not first.options[2].on)
assert(S.beta.answer()=="hold" and not S.beta.on() and S.engine==nil and S.unit~="DPS")
local before=told()
first.options[2].run();rest()
local now=row();assert(now.options[2].on and S.beta.on() and S.engine==S.class.engine and S.unit=="DPS" and S.measure==nil and S.beta.answer()==nil and S.fought==S.roles.now)
assert(not S.profile().error and S.profile().target.count==2 and S.profile().options.style==S.roles.now.key,tostring(S.profile().error))
local n,sure,turned,later=0,0,0,0
for id,one in pairs(told()) do for _,v in ipairs(one.rows) do
 local f=v.facts and v.facts.fights
 if f and v.tilt then
  n=n+1
  assert(f.side==nil and f.dps>0 and f.holds and f.holds.side=="hold",id)
  local face=S.verdict.answer(v)
  if face=="up" or face=="down" then
   sure=sure+1
   -- What it changes to how he holds never turns his damage round.
   if math.abs(f.delta)>f.margin and (face=="up")~=(f.delta>0) then turned=turned+1 end
  end
 end
end
-- The same piece again, or one that changes nothing of his damage, has no number to write.
if #one.rows==1 and one.rows[1].facts and one.rows[1].facts.fights and math.abs(one.rows[1].facts.fights.delta)>=.05 then
 assert(one.long:find("DPS",1,true) and one.long:find(T("tip.beta"),1,true) and not one.long:find("TPS",1,true),one.long)
 local h=one.rows[1].facts.fights.holds
 if math.abs(h.delta)>math.max(.05,h.margin,h.torn or 0) then later=later+(one.rows[1].cause=="level_item" and 1 or 0);assert(one.long:find(T("beside.hold",S.percent(string.format("%+."..S.digits(h.delta).."f",h.delta))),1,true),one.long) end
end end
assert(n>=20 and turned==0 and later>0,n.." "..turned.." "..later)
-- Back to holding: the same words as before. A choice of level 60 that these fights do not know holds.
S.roles.aim("hold");rest();for id,one in pairs(told()) do assert(one.short==before[id].short and one.long==before[id].long,before[id].long.."\n---\n"..one.long) end
S.state.aim="threat";S.roles.sync();assert(S.engine==nil and S.beta.answer()=="hold" and row().options[1].on)
S.roles.aim("damage");assert(S.beta.on())
S.beta.set(false);assert(row()==nil and S.engine==nil and not S.beta.on());S.beta.set(true)
-- Another role of his has nothing of it.
return n,sure
'''
def choice():
    sys.path.insert(0,'tools');import advice,beta
    if ONLY[0] not in advice.SETUP:raise AssertionError('tools/advice.py draws the outfits another way')
    if ONLY[1] not in advice.SETUP:advice.SETUP=advice.SETUP.replace(ONLY[0],ONLY[1]+ONLY[0])
    n=sure=0
    for name,level,lang in (('WARRIOR.tank',30,'fr'),('PALADIN.tank',50,'en'),('DRUID.bear',20,'fr')):
        vm=advice.session(name.split('.')[0],beta.ROLE[name],level,'Alliance','',2,lang,beta.LEARNED[name][level])
        a,b=vm.execute(CHOICE);n+=a;sure+=b
        assert not vm.eval('S.lastDrawError')
    print('To hold or his damage: %d exchanges told in DPS, %.0f %% for sure, none against its number; the words of who holds come back whole OK'%(n,100*sure/n))
# A tank holds a shield, and a bear what he finds (tests/low_tank.py).
ONLY='M.fits(i,slot) and not taken[id]','(S.class.key=="DRUID" or (slot~=17 or i.wt=="Shield") and (slot~=16 or i.hand~=4)) and '
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--zip');args.add_argument('--detail',nargs='?',const='yes');args.add_argument('--fights',type=int,default=1200);args.add_argument('--refs',default=REFS);a=args.parse_args()
    gaps(a.fights,a.detail,a.refs)
    if not a.detail:storm();choice();print('What a young tank deals OK')
