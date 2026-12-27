"""The list that DeltaSim chooses by itself, against every list of the class: how much damage it leaves to the best of them.
On ordinary trees, the ones that a rule written for the published builds forgets: each build of the page without one of its talents, then
trees of 31 points and 20, 30 and 21, 33 and 18, 35 and 16, 26 and 25, in every pair of trees. Everything is played by DeltaSim against
one enemy, in the outfit of the closest build: 180 s, then the 45 s of a dungeon, where a list that saves its mana has nothing to save; then
each build of the page against two to five enemies. No number of WoWSims is asked for.

    python tests/lists.py [MAGE WARLOCK ...] [12] [--all]     what each class leaves, the worst trees first"""
import random,statistics as st,sys
import any_check
# What was measured with twelve fights each in 180 s, rounded up: the average, then the worst tree, in percent. The rules that were wrong left 1.6 and
# 42 % to a Mage, 0.8 and 18 % to a Warlock, 2.8 and 31 % to a Hunter.
LEFT={'MAGE':(.5,15),'WARLOCK':(.5,8),'HUNTER':(1.1,16),'WARRIOR':(.4,5)}
# In 45 s. A rule that forgets how long the fight lasts leaves 1.4 % to a Mage and 0.9 % to a Warlock. The Hunter keeps his distance: a list that
# goes in to strike would do better for many, and where he stands is the player's to say (docs/VOLEUR-CHASSEUR-PALADIN.md).
SHORT={'MAGE':(.6,10),'WARLOCK':(.8,10),'HUNTER':(2.3,12),'WARRIOR':(.7,9)}
# Against several enemies, the worst of the builds of the page.
CROWD={'MAGE':4,'WARLOCK':5}
TREES=72
LUA='''
local M,D,E,C=DeltaSimProfiles,DeltaSimClasses.active.combat,DeltaSimEngine,anyCases
-- One character, with the list of his talents when `style` says nothing: the name of the list and its DPS.
function play(j,talents,style,n,seed,seconds,count)
 local b=M.preset(j,true,C.races[1])
 local pet=b.options.pet
 b.talents,b.loose=M.copy(talents),true
 D.auto(b);b.options.pet=pet
 if style then b.options.style=style end
 local target={level=63,armor=3731,sunder=true,curseOfRecklessness=true,curseOfElements=true,giftOfArthas=true,count=count}
 local p=M.build(b,{duration=seconds,durationVariation=0,rates={},target=target});assert(not p.error,p.error)
 return p.options.style,E.Run(p,n,seed).dps
end'''
def pages(vm):return [j for j in vm.globals().anyCases.builds.values() if vm.globals().DeltaSimClasses.active.builds[j].tier!='bis']
def characters(vm):
    """Each one: the build whose outfit he wears, his talents, and a few words."""
    g=vm.globals();data=g.DeltaSimData.talentTrees;builds=g.DeltaSimClasses.active.builds
    known=pages(vm)
    row={t.key:(i,t.row,t.max) for i,tree in data.items() for t in tree.talents.values()};order=list(row)
    asks=dict(g.DeltaSimPrereqs.items())
    of={j:{k:v for k,v in g.DeltaSimProfiles.preset(j,True,g.anyCases.races[1]).talents.items() if v} for j in known}
    for j in known:
        for gone in order:
            # A talent that asks for this one leaves with it.
            if gone in of[j]:
                left={k:v for k,v in of[j].items() if k!=gone}
                while any(asks.get(k) and asks[k] not in left for k in left):left={k:v for k,v in left.items() if not asks.get(k) or asks[k] in left}
                yield j,left,builds[j].name+' without '+gone
    # The talents that a page takes come first, and the deep ones: a player follows them too.
    liked={k for j in known for k in of[j]}
    for n in range(TREES):
        rnd=random.Random(n);main,other=((1,2),(1,3),(2,1),(2,3),(3,1),(3,2))[n%6];most=(31,31,30,33,35,26)[n//6%6];talents={}
        for tree,points in ((main,most),(other,51-most)):
            spent=0
            while spent<points:
                free=[k for k in order if row[k][0]==tree and talents.get(k,0)<row[k][2] and spent>=5*row[k][1] and (k not in asks or talents.get(asks[k])==row[asks[k]][2])]
                k=rnd.choices(free,[(6 if x in liked else 1)*(1+row[x][1]) for x in free])[0]
                more=min(points-spent,row[k][2]-talents.get(k,0));talents[k]=talents.get(k,0)+more;spent+=more
        yield max(known,key=lambda j:sum(min(v,talents.get(k,0)) for k,v in of[j].items())),talents,'%d points in %s, %d in %s'%(most,data[main].name,51-most,data[other].name)
def compare(token,n):
    vm=any_check.load(token);vm.execute(LUA,name='tests/lists.py');g=vm.globals();rows=[]
    styles=sorted({b.style or b.name.split('.')[1] for b in g.DeltaSimClasses.active.builds.values()}-{'tank','frostMana'})
    # Shooting is the same for the three builds of the Hunter who shoots.
    if token=='HUNTER':styles=[s for s in styles if s not in ('bm','sv')]
    def loss(j,talents,words,seed,seconds=180,count=None):
        own,dps=g.play(j,talents,None,n,seed,seconds,count);all_={own:dps}
        for style in styles:
            # Four fights are enough for a list that is a tenth behind.
            if style!=own and g.play(j,talents,style,4,seed,seconds,count)[1]>.9*dps:all_[style]=g.play(j,talents,style,n,seed,seconds,count)[1]
        best=max(all_,key=all_.get);return 100*(1-dps/all_[best]),own,best,words,g.DeltaSimCharacter.TalentString(talents)
    trees=[(j,vm.table_from(talents),words,seed) for seed,(j,talents,words) in enumerate(characters(vm),1)]
    rows,short=[loss(*tree) for tree in trees],[loss(*tree,45) for tree in trees]
    builds=g.DeltaSimClasses.active.builds
    crowd=[loss(j,g.DeltaSimProfiles.preset(j,True,g.anyCases.races[1]).talents,'%s against %d enemies'%(builds[j].name,count),j*10+count,180,count) for j in pages(vm) for count in range(2,6)] if token in CROWD else []
    return rows,short,crowd
def main(words,show):
    n=next((int(w) for w in words if w.isdigit()),12);bad=[]
    for token in [t for t in LEFT if t in words] or LEFT:
        rows,short,crowd=compare(token,n)
        for name,seconds,played,most in (('%-8s'%token,180,rows,LEFT[token]),(' '*8,45,short,SHORT[token])):
            mean,worst=st.mean(r[0] for r in played),max(r[0] for r in played)
            print('%s %3d trees, %3d s: the list that is chosen leaves %.2f %% to the best one, %.1f %% at worst'%(name,len(played),seconds,mean,worst))
            if mean>most[0] or worst>most[1]:bad.append((token,seconds,round(mean,2),round(worst,1),most))
        if crowd:print('         against several enemies, a build of the page leaves %.1f %% at worst'%max(r[0] for r in crowd))
        for r in sorted(rows+short+crowd,key=lambda r:-r[0])[:None if show else 3]:print('  %5.1f %%  %s, %s would do better: %s, %s'%r)
        if crowd and max(r[0] for r in crowd)>CROWD[token]:bad.append((token,'several enemies',max(crowd)))
    assert not bad,bad
    print('The list that the talents choose OK')
if __name__=='__main__':main([a for a in sys.argv[1:] if not a.startswith('-')],'--all' in sys.argv)
