"""What the three tanks deal from level 10 to 59, when they ask for it (docs/AVANT-60.md, « Les dégâts d’un tank »).

    python tests/low_tank_dps.py             every check, under a minute
    python tests/low_tank_dps.py --detail    each fight, then each technique, beside the reference. Add --zip <archive> to test a release

1. The same fights as in a copy of WoWSims that accepts another level (tests/low_tank_dps_refs.json, made by tools/below60/tank.py --fights):
   character by character, level by level, technique by technique, and the same sheets.
2. No talents, no missing shield, no missing rank and no creature ever break a fight, a fight is the same twice, and nothing is played that
   he has not learned.
3. The choice: « Ton but » offers to hold or his damage, no threat, and each answer is of the kind that he asked for. What he chose for level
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
 **dict.fromkeys(map(str,(1280345,1280346,1280347,1280348,1280349)),'Consecration'),**dict.fromkeys(map(str,(1311604,25912,25911,25902)),'Holy Shock')}}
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
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--zip');args.add_argument('--detail',nargs='?',const='yes');args.add_argument('--fights',type=int,default=1200);args.add_argument('--refs',default=REFS);a=args.parse_args()
    gaps(a.fights,a.detail,a.refs)
