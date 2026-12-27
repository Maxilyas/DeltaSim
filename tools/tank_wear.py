"""What a change of gear brings to a tank in the reference, one change at a time: tests/<class>_tank_wear_refs.json.

    python tools/tank_wear.py WARRIOR            from the root, with the bench of tools/setup_reference.sh
    python tools/tank_wear.py PALADIN 0 60       the first sixty changes, then 60 120: the next ones are added to the file

One line a change, the first one without any, in the raid of the page for three minutes: what he deals, his threat and what he takes a second, his health. First
the pieces that answer a blow or that he presses to live (DeltaSim/FoePieces.lua), then his trinkets, weapons and shields with an effect,
then pieces that only have statistics, of every kind, and those of a set. tests/tank_check.py wear plays the same."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
FIGHTS=4000
# The build that wears them, by class.
BUILD=dict(WARRIOR='balanced',PALADIN='balanced')
# Statistics alone: armor, defense, dodge, block, Stamina, Strength, by slot of the reference. For a Paladin spell damage, Intellect, mana,
# and his relics too.
PLAIN=dict(WARRIOR=('3:12551','3:18413','3:13397','3:16342','3:18495','10:15855','10:12544','10:13373','10:22331','10:272409','10:18879','10:21601','10:23018','12:18406','12:19431','12:19406',
 '15:12602','15:18499','15:21269','14:19168','4:0','1:0','15:0','-4:0','-15:0','-14:0','12:10725','-6:2613,-3:2621','14:12592,15:0'),
 PALADIN=('3:12551','3:13397','3:18495','3:18510','10:12544','10:13373','10:22331','10:18879','10:21601','10:19403','10:19140','12:18406','12:12930','12:13968','12:18820',
 '15:12602','15:18499','15:21269','14:19168','14:18321','14:12798','4:0','1:0','15:0','-14:0','12:10725','-6:2613,-3:2621','14:12592,15:0',
 '16:0','16:272435','16:249442','16:272434','16:279248','16:279247','16:22401','6:16410','4:274651','0:22428','8:22427','2:22429'))
# The page of the Paladin gives him no profession: The Darksoul, for a blacksmith, is in the list of the Warrior alone.
# A few pieces of a set, up to a number that gives something: defense, armor, blocking, a technique, or what every Warrior reads.
SETS=dict(WARRIOR=('2:19695,4:19693,8:19694', '1:19577,4:19822', '6:273949,8:273948',
 '0:275006,4:275005', '0:275006,4:275005,6:287012', '7:14620,9:14621',
 '4:12422,7:12424', '0:21329,2:21330,4:21331,8:21332,9:21333', '4:22416,8:22417',
 '0:22418,2:22419,4:22416,6:22421,8:22417,9:22420', '2:273950,6:273949,8:273948,9:273951', '4:10328,7:10329,8:10330',
 '0:16731,2:16733,4:16730,8:16732,9:16734', '0:226860,2:226858,8:226859,9:226857', '2:273946,4:280902,6:273945,8:273944,9:273947'),
 PALADIN=('4:12422,7:12424','7:14620,9:14621','6:14622,7:14620,9:14621','4:14624,6:14622,7:14620,8:14623,9:14621',
 '8:273916,6:273917','2:273918,6:273917,8:273916,9:273919','2:273918,4:280941,6:273917,8:273916,9:273919',
 '6:273909,8:273908','2:273910,4:280928,6:273909,8:273908,9:273911','2:273914,4:280934,6:273913,8:273912,9:273915',
 '3:21397,10:21396,14:21395','0:21387,2:21391,4:21389,8:21390,9:21388','4:19825,7:19826','2:16729,4:16726,8:16728','2:16729,4:16726,6:16724,7:16723,8:16728',
 '2:226969,4:226973,6:226975,7:226971','0:22428,2:22429,4:22425,5:22424,6:22426,7:22431,8:22427,9:22430','0:274246,2:274247,4:274244,6:274256,8:274245,9:274258',
 '4:10328,7:10329,8:10330','4:14611,7:14614,8:14612','4:14611,6:14615,7:14614,8:14612,9:14616','0:11729,4:11726,6:11730,8:11728','2:15055,4:15053,8:15054','4:15056,8:15057','3:284100,10:284102,14:284101'))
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
def main(token,first=0,last=10**6):
    base=ROOT/'tests'/('%s_tank_wear_refs.json'%token.lower())
    with tempfile.TemporaryDirectory() as folder:
        lines,out=Path(folder)/'lines.txt',Path(folder)/'out.json'
        lines.write_text('\n'.join('%s %s'%(BUILD[token],x) for x in (['']+changes(token))[first:last])+'\n',encoding='utf-8')
        env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_WEAR=str(lines),RS_OUT=str(out))
        subprocess.run([os.environ.get('TANK_BENCH') or str(ROOT/'.ref/bin/tank_bench'),dict(DRUID='bear').get(token,token.lower())],cwd=ROOT/'.ref/forever',env=env,check=True,stdout=subprocess.DEVNULL)
        rows=[dict(Name=s['Name'],Change=s['GearName'],DPS=round(s['DPS'],2),TPS=round(s['TPS'],2),Taken=round(s['DTPS']-s['Own'],2),Life=s['Life'],N=s['N'],Revision=s['Revision']) for s in json.loads(out.read_text(encoding='utf-8'))]
    old=json.loads(base.read_text(encoding='utf-8')) if first else []
    rows=old+[r for r in rows if not any((r['Name'],r['Change'])==(q['Name'],q['Change']) for q in old)]
    base.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'changes')
if __name__=='__main__':main(sys.argv[1],*map(int,sys.argv[2:4]))
