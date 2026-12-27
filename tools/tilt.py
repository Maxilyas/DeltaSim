"""Is the answer that DeltaSim gives without a fight on the right side? A character of level 59 in a plausible outfit, with the
talents of a known build, looks at pieces drawn by lot. For each of them: what the statistics say (S.path.tilt, DeltaSim/Path.lua),
then what the fights of level 60 say of the same exchange, alone against one enemy.

    python tools/tilt.py                              every way to fight, one outfit each
    python tools/tilt.py PALADIN retribution 1 2 3    these outfits of one of them
    options: --length 20 (seconds, 40 otherwise), --fights N, --pieces N (for each place), --list (the answers that the fights deny)

A denied answer moves the DPS by more than 0.3 %, the other way, beyond its margin. Pieces whose effect is not simulated are left
out, and wands: no caster shoots at level 60. Holy Shock is a build of level 60 that lives of its mana: it is left out too."""
import argparse,os,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'tests')]
WAYS=[('ROGUE',None),('HUNTER',None),('HUNTER','sv_melee'),('HUNTER','sv_weave'),('PALADIN','retribution'),('WARRIOR','arms'),('WARRIOR','fury'),
 ('MAGE','frost'),('MAGE','fire'),('MAGE','arcane'),('WARLOCK','affliction'),('WARLOCK','demonology'),('WARLOCK','destruction'),('PRIEST','shadow'),('PRIEST','smite'),
 ('SHAMAN','elemental'),('SHAMAN','enhancement'),('DRUID','balance'),('DRUID','cat')]
# The build of the fights: one that this outfit can hold, whose talents are learned already.
PICK=r'''
local list={}
for _,b in ipairs(S.companion.builds(true)) do
 local style=b.options and b.options.style
 if style~="holy_shock" and (not wantRole or b.role==wantRole or not b.role and style==wantRole) then list[#list+1]=b end
end
for k=0,#list-1 do BUILD=list[1+(luck-1+k)%#list];S.companion.choose(BUILD);mockDrain(60000);S.companion.sync();if S.companion.now then break end end
'''
PLAY=r'''
S.context.apply("solo")
local d=DeltaSimDB
d.target.level,d.target.armor=60,3000;d.duration,d.durationVariation=seconds,seconds/5
S.read(true);S.companion.sync()
local now,E,out=S.companion.now,DeltaSimEngine,{}
local drawn=luck*7919+13
local function lot() drawn=(drawn*48271)%2147483647;return drawn/2147483647 end
if now then
 local base=S.loot.baseline()
 local before,ref=F.total(base),E.Run(now.ref,fights,4242)
 for _,slot in ipairs(M.slots) do
  local list={}
  for id,i in pairs(db.items) do
   local reach=W.reach(id)
   if D.items[id] and i.ilvl and not i.suffix and not i.leveling and reach and reach<=level and reach>=level-14 and M.fits(i,slot) and (not i.faction or i.faction==side) and M.canEquip(base.gear,slot,id)
     and id~=base.gear[slot] and id~=base.gear[slot==16 and 17 or slot==17 and 16 or 0] and i.ranged~=5 then
    local v=W.measure(id,nil,slot)
    if v>0 then list[#list+1]={id=id,v=v} end
   end
  end
  table.sort(list,function(x,y) if x.v~=y.v then return x.v>y.v end return x.id<y.id end)
  -- Mostly good ones, as a player looks at them.
  local seen,kept={},0
  for _=1,pieces*3 do
   local one=kept<pieces and list[math.min(#list,1+math.floor(#list*lot()^1.6))]
   if one and not seen[one.id] then
    seen[one.id]=true;kept=kept+1
    local item=S.loot.parse("item:"..one.id)
    local row=item and F.row(base,before,item,slot)
    local trial=row and row.list and not row.untrained and now.base.gear[slot]==base.gear[slot] and S.loot.trial(now.base,item,slot)
    local p=trial and M.build(trial,d)
    if p and not p.error and #p.warnings==#now.ref.warnings then
     local gap,margin=S.pairedDiff(ref.samples,E.Run(p,fights,4242).samples,fights,1)
     out[#out+1]={(db.items[base.gear[slot]] or {name="-"}).name,item.info.name,row.direction or row.open or "?",100*gap/ref.dps,100*margin/ref.dps,row.tilt.gap,row.tilt.low,row.tilt.high}
    end
   end
  end
 end
end
return out
'''
def outfit(token,role,luck,seconds,fights,pieces):
    """[(old, new, answer, gap of the DPS in percent, its margin, balance, low, high)] for one character."""
    os.chdir(root)
    import advice
    usual='((n*7+5+(luck-1)*3)%10)/10' # ten turns for a faction: here each number draws its own outfit
    advice.SETUP=advice.SETUP.replace(usual,'((math.sin(n*12.9898+luck*78.233)*43758.5453)%1)')
    def session(talents=''):
        vm=advice.session(token,role,59,'Horde' if luck%2 else 'Alliance','',luck,'en',talents=talents)
        vm.globals().luck=luck;vm.execute(PICK);return vm
    vm=session(session().eval('BUILD and BUILD.code or ""'))
    g=vm.globals();g.seconds,g.fights,g.pieces=seconds,fights,pieces
    return [tuple(x[k] for k in range(1,9)) for x in vm.execute(PLAY).values()]
def denied(row):return row[2] in ('gain','loss') and abs(row[3])>max(.3,row[4]) and (row[2]=='gain')!=(row[3]>0)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('token',nargs='?');ap.add_argument('role',nargs='?',default='-');ap.add_argument('luck',nargs='*',type=int)
    ap.add_argument('--length',type=int,default=40);ap.add_argument('--fights',type=int,default=300);ap.add_argument('--pieces',type=int,default=5);ap.add_argument('--list',action='store_true')
    a=ap.parse_args()
    ways=[w for w in WAYS if not a.token or w[0]==a.token.upper() and (a.role=='-' or w[1]==a.role)]
    jobs=[(w,n) for w in ways for n in a.luck or [1]]
    total=[0,0,0]
    with ProcessPoolExecutor(max(1,(os.cpu_count() or 2)-1)) as pool:
        found=list(pool.map(outfit,*zip(*[(*w,n,a.length,a.fights,a.pieces) for w,n in jobs])))
    for w in ways:
        rows=[r for (x,_),rows in zip(jobs,found) if x==w for r in rows]
        clear=sum(r[2] in ('gain','loss') for r in rows);wrong=[r for r in rows if denied(r)]
        total=[total[0]+len(rows),total[1]+clear,total[2]+len(wrong)]
        print('%-22s %4d exchanges, %4d clear answers, %d denied by the fights'%(' '.join(x or '' for x in w),len(rows),clear,len(wrong)))
        for r in wrong if a.list else []:print('    %s -> %s: %s, the fights say %+.1f %% ± %.1f'%r[:5])
    print('%d exchanges, %d clear answers (%.0f %%), %d denied (%.1f %%)'%(total[0],total[1],100*total[1]/max(1,total[0]),total[2],100*total[2]/max(1,total[1])))
if __name__=='__main__':main()
