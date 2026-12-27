"""Talents that no guide publishes, against the numbers of WoWSims Forever that tests/odd_refs.json keeps: a build of the page, its raid and
its drinks, with the talents, the weapons and the beast of somebody else. tests/any_check.py --odd plays many more of them, with
WoWSims beside it; here are eight drawn for each class, and the ones that once were wrong (CASES).

    python tests/odd.py [HUNTER MAGE ...] [500] [--all]     the gaps of each class, the widest first
    python tests/odd.py --save [HUNTER ...]                 asks WoWSims again (tools/any_bench.go)"""
import json,statistics as st,subprocess,sys
from pathlib import Path
import any_check
from check import luck
REFS=Path('tests/odd_refs.json');DRAWN,TRIALS=8,4000
CLASSES=[t for t in any_check.CLASSES if t!='PRIEST']
# What was once far: the build of the page, its tier, what changes in its talents, seconds, targets, and why.
CASES={
 'HUNTER':[('Survie en mêlée','pre','efficiency=5',180,1,'Efficacité baisse aussi le coût des techniques de mêlée')],
 'MAGE':[('MAGE.frost','pre','frostbite=3 fingersOfFrost=0',45,4,'Morsure de givre sous Blizzard'),('MAGE.fire','pre','',45,3,'Choc de flammes'),
  ('MAGE.arcane','pre','arcaneBlast=0 arcaneWrath=0',180,1,'sans Déflagration des Arcanes'),('MAGE.frost','pre','wintersChill=0',180,1,'sans Froid hivernal'),
  ('MAGE.frost','pre','improvedFrostbolt=0',180,1,'sans Éclair de givre amélioré'),('MAGE.frostfire','pre','fingersOfFrost=0',180,1,'Brûlure sans Déflagration des Arcanes')],
 'WARLOCK':[('WARLOCK.wrack','pre','wrack=0',180,1,'sans Wrack'),('WARLOCK.destruction','pre','siphonLife=1',180,1,'Siphon de vie dans une liste qui ne le nomme pas'),
  ('WARLOCK.ruin','pre','',45,4,'Flammes infernales'),('WARLOCK.demoFire','pre','demonicBrand=0',180,1,'sans Demonic Brand : la liste de la page lance encore Douleur brûlante pour une marque qu’il n’a pas'),
  ('WARLOCK.demoShadow','pre','',45,4,'le Succube sacrifié pour Flammes infernales'),('WARLOCK.ruin','pre','',180,2,'Fléau de désastre sur le second ennemi')],
 'SHAMAN':[('SHAMAN.elemental','pre','lightningMastery=0',180,1,'Chaîne d’éclairs sans Maîtrise de la foudre')],
 'DRUID':[('DRUID.balance','pre','insectSwarm=0',180,4,'Ouragan sans Essaim d’insectes')],
}
LUA='''
local M,S,D=DeltaSimProfiles,DeltaSim,DeltaSimClasses.active.combat
local C=anyCases
local class=DeltaSimClasses.active
local function label(j) local x=(class.builds or DeltaSimPresets)[j];return x.name.."/"..(x.tier or "") end
local function named(word) for _,j in ipairs(C.builds) do if label(j)==word then return j end end error("no build "..word) end
-- What a character is made of, in few words: the build that he started from, his talents, his weapons and his beast.
function drawn(k)
 C.odd,C.only=true,{length=true}
 local b,d=C.draw(k)
 if not b then return end
 return label(C.builds[(k-1)%#C.builds+1]),DeltaSimCharacter.TalentString(b.talents),b.gear[16],b.gear[17],class.key=="HUNTER" and b.options.pet or nil,d.duration,d.target.count or 1
end
function changed(word,changes)
 local b=M.preset(named(word),true,C.races[1])
 for key,v in changes:gmatch("(%w+)=(%d+)") do b.talents[key]=tonumber(v)>0 and tonumber(v) or nil end
 return DeltaSimCharacter.TalentString(b.talents),b.gear[16],b.gear[17],class.key=="HUNTER" and b.options.pet or nil
end
function made(word,talents,right,left,pet,seconds,count)
 local b=M.preset(named(word),true,C.races[1])
 b.talents,b.loose=DeltaSimCharacter.ParseTalentString(talents),true
 for slot,id in pairs({[16]=right or false,[17]=left or false}) do if b.gear[slot]~=(id or nil) then b.gear[slot],b.ench[slot],b.suffix[slot]=id or nil,nil,nil end end
 if D then D.auto(b) else b.options={} end
 b.options.pet=pet
 local target={level=63,armor=3731,sunder=true,curseOfRecklessness=true,curseOfElements=true,giftOfArthas=true,count=count>1 and count or nil}
 local d={duration=seconds,durationVariation=0,rates={},target=target}
 local p=M.build(b,d);assert(not p.error,p.error)
 return p,C.style(b,p),S.exchange.fight(b,d)
end'''
def load(token):
    vm=any_check.load(token);vm.execute(LUA,name='tests/odd.py');return vm
def made(vm,x):return vm.globals().made(x['Build'],x['Talents'],*x['Wears'],x.get('Pet'),x['Seconds'],x['Targets'])
def save(token):
    vm=load(token);g=vm.globals();rows=[];k=0
    while len(rows)<DRAWN:
        k+=1;got=g.drawn(k)
        if isinstance(got,tuple):rows.append(dict(Token=token,Build=got[0],Talents=got[1],Wears=[got[2],got[3]],Pet=got[4],Seconds=got[5],Targets=got[6]))
    for name,tier,changes,seconds,count,why in CASES.get(token,()):
        talents,right,left,pet=g.changed(name+'/'+tier,changes)
        rows.append(dict(Token=token,Build=name+'/'+tier,Talents=talents,Wears=[right,left],Pet=pet,Seconds=seconds,Targets=count,Why=why))
    texts=[made(vm,x) for x in rows]
    revision=subprocess.run(['git','rev-parse','HEAD'],cwd='.ref/forever',capture_output=True,text=True,check=True).stdout.strip()
    for x,(_,style,text),y in zip(rows,texts,any_check.reference([dict(Token=token.split('.')[0],Style=t[1],Text=t[2],List='') for t in texts],TRIALS,'odd-'+token)):
        assert not y['Error'],(x,y['Error'])
        x.update(Style=style,DPS=round(y['DPS'],2),SD=round(y['SD'],2),N=TRIALS,Revision=revision)
        if not x['Pet']:del x['Pet']
    return rows
def compare(token,rows,n,all_):
    vm=load(token);run=vm.globals().DeltaSimEngine.Run;out=[]
    for j,x in enumerate(rows):
        p,style,_=made(vm,x)
        # Another list than the one that was played there: the row says nothing any more.
        assert style==x['Style'],(x['Build'],x['Talents'],style,x['Style'],'python tests/odd.py --save '+token)
        r=run(p,n,luck(token,j));noise=196*(r.stdev**2/n+x['SD']**2/x['N'])**.5/x['DPS']
        out.append((100*(r.dps/x['DPS']-1),noise,x))
    print('%-18s %2d builds, mean gap %.2f %%, noise %.2f %%'%(token,len(out),st.mean(abs(e) for e,*_ in out),st.mean(q for _,q,_ in out)))
    for e,q,x in sorted(out,key=lambda r:-abs(r[0])):
        if all_ or abs(e)>max(1,q):print('  %+5.2f %% ± %.2f  %s %s %s %d s x%d  %.0f  %s'%(e,q,x['Build'],x['Style'],x['Talents'],x['Seconds'],x['Targets'],x['DPS'],x.get('Why','')))
    return out
def main(words,options):
    stored=json.loads(REFS.read_text(encoding='utf-8')) if REFS.exists() else []
    tokens=[t for t in CLASSES if t in words] or CLASSES
    if '--save' in options:
        kept={t:[x for x in stored if x['Token']==t] for t in CLASSES}
        for t in tokens:kept[t]=save(t)
        rows=[x for t in CLASSES for x in kept[t]]
        REFS.write_text('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in rows)+'\n]\n',encoding='utf-8');return
    n=next((int(w) for w in words if w.isdigit()),500);bad=[]
    for t in tokens:
        rows=compare(t,[x for x in stored if x['Token']==t],n,'--all' in options)
        assert rows,t
        bad+=[(t,round(e,2),x['Build'],x['Talents']) for e,q,x in rows if abs(e)>1.5+q]
        if st.mean(abs(e) for e,*_ in rows)>.6+st.mean(q for _,q,_ in rows)/2:bad.append((t,'mean'))
    assert not bad,bad
    print('Talents that no guide publishes OK')
if __name__=='__main__':main([a for a in sys.argv[1:] if not a.startswith('-')],[a for a in sys.argv[1:] if a.startswith('-')])
