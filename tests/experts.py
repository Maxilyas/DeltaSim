"""The advice below level 60 that is expected for each class. Claude wrote these cases from the data of the game and of the
reference, and no player has confirmed them: the word of one who plays the class is worth more. Each file of tests/experts
holds the cases of one class: a character, a place, the pieces that must be among the first ones offered, those that must
be announced for a level to come, those that must never be offered, and why.

    python tests/experts.py            every class
    python tests/experts.py WARRIOR    one of them"""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import advice
FILES=root/'tests/experts'
def name(vm,id):return vm.eval('(db.items[%d] or {name="?"}).name'%id)
def judge(token,first,step):
    """The cases first, first+step… of a class. One session for each character, whatever the number of its places."""
    cases=json.loads((FILES/(token+'.json')).read_text(encoding='utf8'))
    groups={}
    for c in cases:
        assert set(c)<={'role','level','faction','worn','talents','slot','must','later','never','top','why'} and c.get('why') and (c.get('must') or c.get('later') or c.get('never')),c
        groups.setdefault((c.get('role'),c['level'],c.get('faction','Alliance'),c.get('worn',''),c.get('talents','')),[]).append(c)
    done=0
    for (role,level,faction,worn,talents),list_ in list(groups.items())[first::step]:
        vm=advice.session(token,role,level,faction,worn,talents=talents)
        for c in list_:
            def listed(test):return [int(i) for i in vm.eval('(function() local t={};for _,one in ipairs(offered(%d)) do if %s then t[#t+1]=tostring(one.row.item.id) end end;return table.concat(t," ") end)()'%(c['slot'],test)).split()]
            now,every=listed('not one.value.later'),listed('true')
            where='%s %s %d, slot %d, worn "%s": '%(token,role or '-',level,c['slot'],worn)
            for id in c.get('must',[]):assert id in now[:c.get('top',3)],where+'%s is not among %s. %s'%(name(vm,id),[name(vm,i) for i in now[:6]],c['why'])
            for id in c.get('later',[]):assert id in every and id not in now,where+'%s is not announced for later. %s'%(name(vm,id),c['why'])
            for id in c.get('never',[]):assert id not in every,where+'%s is offered. %s'%(name(vm,id),c['why'])
            done+=1
    print('%s: %d places of %d characters as expected OK'%(token,done,len(list(groups.items())[first::step])))
if __name__=='__main__':
    import parallel
    known=sorted(p.stem for p in FILES.glob('*.json'))
    names=[a.upper() for a in sys.argv[1:] if a.upper() in known] or known
    parallel.run('experts',[('judge',(n,k,2)) for n in names for k in (0,1)])
    print('Advice below level 60: %d classes OK'%len(names))
