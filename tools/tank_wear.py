"""What a change of gear brings to a tank in the reference, one change at a time: tests/<class>_tank_wear_refs.json.

    python tools/tank_wear.py WARRIOR            from the root, with the bench of tools/setup_reference.sh

One line a change, the first one without any, in the raid of the page for three minutes: what he deals, his threat and what he takes a second, his health. First
the pieces that answer a blow or that he presses to live (DeltaSim/FoePieces.lua), then his trinkets, weapons and shields with an effect,
then pieces that only have statistics, of every kind, and those of a set. tests/tank_check.py wear plays the same."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
FIGHTS=4000
# The build that wears them, by class.
BUILD=dict(WARRIOR='balanced')
# Statistics alone: armor, defense, dodge, block, Stamina, Strength, by slot of the reference.
PLAIN=dict(WARRIOR=('3:12551','3:18413','3:13397','3:16342','3:18495','10:15855','10:12544','10:13373','10:22331','10:272409','10:18879','10:21601','10:23018','12:18406','12:19431','12:19406',
 '15:12602','15:18499','15:21269','14:19168','4:0','1:0','15:0','-4:0','-15:0','-14:0','12:10725','-6:2613,-3:2621','14:12592,15:0'))
# A few pieces of a set, up to a number that gives something: defense, armor, blocking, a technique, or what every Warrior reads.
SETS=dict(WARRIOR=('2:19695,4:19693,8:19694', '1:19577,4:19822', '6:273949,8:273948',
 '0:275006,4:275005', '0:275006,4:275005,6:287012', '7:14620,9:14621',
 '4:12422,7:12424', '0:21329,2:21330,4:21331,8:21332,9:21333', '4:22416,8:22417',
 '0:22418,2:22419,4:22416,6:22421,8:22417,9:22420', '2:273950,6:273949,8:273948,9:273951', '4:10328,7:10329,8:10330',
 '0:16731,2:16733,4:16730,8:16732,9:16734', '0:226860,2:226858,8:226859,9:226857', '2:273946,4:280902,6:273945,8:273944,9:273947'))
# The places of the game, as the reference numbers them (ItemSlot).
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,13:12,16:14,17:15,18:16}
def changes(token):
    import modules
    rows=modules.load(token+'.tank').eval('''(function()
local I,db,M,F=DeltaSimItems,DeltaSimCatalog,DeltaSimProfiles,DeltaSimFoe;local t,seen={},{}
local function add(id)
 local i=db.items[id]
 if seen[id] or not i or i.suffix or M.partialItem(id) then return end
 seen[id]=true
 for _,s in ipairs({17,16,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then
  if s~=17 or i.wt=="Shield" then t[#t+1]=string.format('{"id":%d,"slot":%d,"two":%s}',id,s,tostring(i.hand==4));return end
 end end
end
for id in pairs(F.pieces) do add(id) end
for id,d in pairs(I.items) do local i=db.items[id]
 if i and ((d.procs and #d.procs>0) or d.onUse) and i.hand~=4 and (M.fits(i,13) or M.fits(i,16) or i.wt=="Shield") and (i.ilvl or 0)>=55 then add(id) end
end
for id in pairs(F.enchants) do t[#t+1]=string.format('{"enchant":%d,"slot":%d}',id,(id==1894 and 16) or (id==44 or id==63 or id==8220) and 5 or id==2613 and 10 or id==2621 and 15 or 17) end
return "["..table.concat(t,",").."]" end)()''')
    out=[]
    for x in sorted(json.loads(rows),key=lambda x:(x.get('id',0),x.get('enchant',0))):
        out.append('-%d:%d'%(PLACE[x['slot']],x['enchant']) if 'enchant' in x else '%d:%d'%(PLACE[x['slot']],x['id'])+(',15:0' if x['two'] else ''))
    return out+[x for x in PLAIN[token]+SETS[token] if x not in out]
def main(token):
    base=ROOT/'tests'/('%s_tank_wear_refs.json'%token.lower())
    with tempfile.TemporaryDirectory() as folder:
        lines,out=Path(folder)/'lines.txt',Path(folder)/'out.json'
        lines.write_text('\n'.join('%s %s'%(BUILD[token],x) for x in ['']+changes(token))+'\n',encoding='utf-8')
        env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_WEAR=str(lines),RS_OUT=str(out))
        subprocess.run([os.environ.get('TANK_BENCH') or str(ROOT/'.ref/bin/tank_bench'),dict(DRUID='bear').get(token,token.lower())],cwd=ROOT/'.ref/forever',env=env,check=True,stdout=subprocess.DEVNULL)
        rows=[dict(Name=s['Name'],Change=s['GearName'],DPS=round(s['DPS'],2),TPS=round(s['TPS'],2),Taken=round(s['DTPS']-s['Own'],2),Life=s['Life'],N=s['N'],Revision=s['Revision']) for s in json.loads(out.read_text(encoding='utf-8'))]
    base.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'changes')
if __name__=='__main__':main(sys.argv[1])
