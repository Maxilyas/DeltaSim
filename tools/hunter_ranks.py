"""Every rank of what a Hunter and his pet fight with, for the levels below 60: DeltaSim/HunterRanks.lua.

    python tools/hunter_ranks.py            write it again from .ref/forever
    python tools/hunter_ranks.py --check    say whether the file is the one of that revision

The reference says everything: sim/hunter/spell_data_auto_gen.go names the ranks, sim/core/spelldata/spells_auto_gen.go holds their rows,
sim/core/base_stats_auto_gen.go what a creature strikes for at each level, sim/hunter/ammo_auto_gen.go the haste of the quivers. A rank
that a book of a raid teaches (book_ranks.go) is left out: nobody below level 60 has it. DELTASIM_REFERENCE names another checkout.
Read by DeltaSim/HunterCombat.lua (D.known) and Beta.lua."""
import json,re,subprocess,sys
import eol,paladin_ranks as store
from paladin_ranks import number,root,ref
out=root/'DeltaSim/HunterRanks.lua'
def row(spell):
    """The level that teaches it, the one that its numbers grow from, the last one that adds to them, its costs, times and effects."""
    text=store.data[slice(*store.place[spell])];head=text.split('\n',1)[0];power=re.search(r'Powers: \[\]Power\{\{(.*?)\}\}',text)
    effects=[dict(index=int(number('Index',e)),kind=re.search(r'Type: dbcenums\.(\w+)',e)[1],aura=(re.search(r'Aura: dbcenums\.(\w+)',e) or ('',''))[1],points=number('BasePoints',e),
        gain=round(number('PPL',e),4),spread=number('Variance',e),period=number('PeriodMs',e)/1000) for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',text) if 'Type: ' in e]
    return dict(level=int(number('SpellLevel',head)),base=int(number('BaseLevel',head)),last=int(number('MaxLevel',head)) or 99,mana=int(number('Cost',power[1])) if power else 0,
        percent=number('CostPct',power[1]) if power else 0,wait=max(number('CooldownMs',head),number('CategoryCooldownMs',head))/1000,lasts=number('DurationMs',head)/1000,effects=effects,refs=[int(i) for i in re.findall(r'\d+',(re.search(r'RefIDs: \[\]int32\{([\d, ]*)\}',head) or ('',''))[1])])
ladders=dict(re.findall(r'^\t(\w+):\s+spelldata\.Ranked\(([\d, ]+)\)',(ref/'sim/hunter/spell_data_auto_gen.go').read_text(encoding='utf8'),re.M))
def ladder(name):return [i for i in map(int,ladders[name].split(',')) if i not in store.books]
def one(spell,kind,aura=None):
    found=[e for e in row(spell)['effects'] if e['kind']==kind and (aura is None or e['aura']==aura)]
    assert len(found)==1,(spell,kind,aura,found);return found[0]
def flat(kind,aura=None):
    """A number that never grows and never rolls."""
    def read(spell):
        e=one(spell,kind,aura);assert not e['gain'] and not e['spread'],(spell,e);return e['points'],
    return read
SCHOOL,WEAPON,NORMAL,AURA='E_SCHOOL_DAMAGE','E_WEAPON_DAMAGE','E_NORMALIZED_WEAPON_DMG','E_APPLY_AURA'
def volley(i):
    # Each wave is a spell of its own, the one that the text of the first names (volley.go).
    [wave]=row(i)['refs'];return flat(SCHOOL)(wave)
def immolation(i):
    burn=row(i)['refs'][0];e=one(burn,AURA,'A_PERIODIC_DAMAGE');assert not e['gain'] and row(burn)['lasts']==15;return e['points'],
grounds={row(i)['level']:i for i in ladder('ExplosiveTrapTriggered') if row(i)['lasts']}
def explosive(i):
    # The first hit, half its spread, what a level adds until the last one, then a tick of the ground (traps.go).
    blast=row(i)['refs'][0];e=one(blast,SCHOOL);tick=row(grounds[row(i)['level']])['effects'][0]
    assert tick['aura']=='A_PERIODIC_DAMAGE' and row(blast)['base']==row(i)['level'];return e['points'],round(e['points']*e['spread']/2,4),e['gain'],row(blast)['last'],tick['points']
KNOWN=[('sting','SerpentSting',flat(AURA,'A_PERIODIC_DAMAGE'),'Serpent Sting: a tick'),('arcane','ArcaneShot',flat(SCHOOL),'Arcane Shot'),('aimed','AimedShot',flat(NORMAL),'Aimed Shot, above the weapon'),
 ('multi','MultiShot',flat(NORMAL),'Multi-Shot: the weapon alone'),('sniper','SniperShot',flat(NORMAL),'Sniper Shot'),('volley','Volley',volley,'Volley: a wave'),
 ('mark','HuntersMark',flat(AURA,'A_RANGED_ATTACK_POWER_ATTACKER_BONUS'),"Hunter's Mark: ranged attack power"),('aspect','AspectOfTheHawk',flat(AURA,'A_MOD_RANGED_ATTACK_POWER'),'Aspect of the Hawk: ranged attack power'),
 ('beast','AspectOfTheBeast',flat(AURA,'A_MOD_ATTACK_POWER'),'Aspect of the Beast: attack power'),('trueshot','TrueshotAura',flat('E_APPLY_AREA_AURA_RAID'),'Trueshot Aura: ranged attack power'),
 ('rapid','RapidFire',flat(AURA,'A_MOD_RANGED_HASTE'),'Rapid Fire: haste, in per cent'),('raptor','RaptorStrike',flat(WEAPON),'Raptor Strike'),('mongoose','MongooseBite',flat(NORMAL),'Mongoose Bite'),
 ('clip','WingClip',flat(SCHOOL),'Wing Clip'),('kick','StriderKick',flat(NORMAL),'Strider Kick: the weapon alone'),
 ('immolation','ImmolationTrap',immolation,'Immolation Trap: a tick'),('explosive','ExplosiveTrap',explosive,'Explosive Trap: its hit, half its spread, what a level adds, the last level that does, then a tick'),
 ('hawk','SummonHawk',flat(SCHOOL),'Summon Hawk: the dive')]
SHARES=[('arcane','ArcaneShot'),('multi','MultiShot'),('hawk','SummonHawk'),('kick','StriderKick'),('wrath','BestialWrath'),('intimidation','Intimidation')]
PET='Bite Claw Swipe Mine DemoralizingScreech LavaBreath Pinch Dismember TrickstersDance Thunderstomp TendonRip SavageRend ScorpidPoison Web DustCloud LightningBreath FuriousHowl'.split()
STATES={'TrickstersDance':(AURA,'A_MOD_MELEE_HASTE_3'),'TendonRip':(AURA,'A_PERIODIC_DAMAGE'),'SavageRend':(AURA,'A_PERIODIC_DAMAGE'),'ScorpidPoison':(AURA,'A_PERIODIC_DAMAGE'),'Web':(AURA,'A_PERIODIC_DAMAGE'),
 'DustCloud':(AURA,'A_MOD_ARMOR_NO_MODS'),'FuriousHowl':(AURA,'A_MOD_ATTACK_POWER')}
def lua(v):return '%d'%v if v==int(v) else ('%.4f'%v).rstrip('0').replace('0.','.',1) if 0<abs(v)<1 else ('%.4f'%v).rstrip('0')
def braces(v):return '{'+','.join(map(lua,v))+'}'
def quivers():
    """The haste of each quiver and each pouch, by the spell that it carries: what ammo_auto_gen.go states for one quiver of each haste
    holds for all those with its spell, and for the pouches of the same item level (assets/database/tooltips_extra.json)."""
    said={int(i):float(h) for i,h in re.findall(r'ItemID: (\d+), Haste: ([\d.]+)',(ref/'sim/hunter/ammo_auto_gen.go').read_text(encoding='utf8'))}
    items={int(i):x for i,x in json.loads((ref/'assets/database/tooltips_extra.json').read_text(encoding='utf8'))['items'].items() if x.get('t') in ('Quiver','Ammo Pouch') and x.get('e') and 'Deprecated' not in x['n']}
    spell=lambda x:x['e'][0][1]
    haste={spell(items[i]):h for i,h in said.items()};tier={}
    for x in items.values():
        if x['t']=='Quiver':tier.setdefault((x['l'],x.get('r',0)),haste[spell(x)])
    for x in items.values():
        if x['t']=='Ammo Pouch':
            h=tier[x['l'],x.get('r',0)];assert haste.setdefault(spell(x),h)==h,x
    return {i:haste[spell(x)] for i,x in sorted(items.items())}
def text():
    sha=subprocess.run(['git','rev-parse','HEAD'],cwd=ref,capture_output=True,text=True,check=True).stdout.strip()
    lines=['-- Generated by tools/hunter_ranks.py from WoWSims Forever %s (MIT)'%sha,
     '-- The ranks of a Hunter\'s techniques, then those of his pet, the first one first. A rank: its spell, the level that teaches it, its mana,',
     '-- then its numbers. What costs a share of the mana that his level gives has no mana here: percent.',
     'if not DeltaSimClasses.active or DeltaSimClasses.active.key~="HUNTER" then return end','DeltaSimHunterRanks={']
    shares=[]
    for word,name in SHARES:
        [share]={row(i)['percent'] for i in ladder(name)};assert not any(row(i)['mana'] for i in ladder(name));shares.append(word+'='+lua(share))
    lines.append('percent={%s},'%','.join(shares))
    for word,name,numbers,what in KNOWN:
        rows=[(i,row(i)['level'],row(i)['mana'],*numbers(i)) for i in ladder(name)];assert [r[1] for r in rows]==sorted(r[1] for r in rows),(name,'ranks out of order')
        lines+=['-- '+what,word+'={'+','.join(map(braces,rows))+'},']
    lines+=['-- What the pet does (Hunter.lua says what each one costs and how long it waits). A rank: its spell, its level, its points, half their spread, and',
     '-- for those that grow what a level adds, the level that this counts from and the last one that adds.','pet={']
    for name in PET:
        kind,aura=STATES.get(name,(SCHOOL,None));rows=[]
        for i in ladder(name+'Triggered'):
            r=row(i);e=one(i,kind,aura);rows.append((i,r['level'],e['points'],round(abs(e['points'])*e['spread']/2,4),*((e['gain'],r['base'],r['last']) if e['gain'] else ())))
        same=[(row(i)['wait'],row(i)['lasts'],[e['period'] for e in row(i)['effects'] if e['period']],row(i)['mana']) for i in ladder(name+'Triggered')]
        assert all(s==same[0] for s in same),(name,'not the same times and costs at every rank',same)
        lines.append(name+'={'+','.join(map(braces,rows))+'},')
    # Its way to the enemy: the speed that Dash or Dive adds, in per cent; the attack power of the first blow after a Charge.
    for name in ('Dash','Dive'):lines.append(name+'={'+','.join(braces((i,row(i)['level'],one(i,AURA)['points'])) for i in ladder(name+'Triggered'))+'},')
    lines.append('Charge={'+','.join(braces((i,row(i)['level'],(e:=one(i,AURA,'A_MOD_ATTACK_POWER'))['points'],0,e['gain'],row(i)['base'],row(i)['last'])) for i in ladder('ChargeTriggered'))+'},')
    lines.append('},')
    dps={int(l):float(v) for l,v in re.findall(r'^\t(\d+):\s+\{Health: [\d.]+, Armor: [\d.]+, AutoAttackDps: ([\d.]+)',(ref/'sim/core/base_stats_auto_gen.go').read_text(encoding='utf8'),re.M)}
    lines+=['-- What a creature strikes for each second, level by level (CreatureStatsByLevel): the pet and the hawks are made of it.','creature={'+','.join(lua(round(dps[l],4)) for l in range(1,61))+'},',
     '-- The haste of each quiver and of each pouch, in per cent.','quiver={'+','.join('[%d]=%s'%(i,lua(h)) for i,h in quivers().items())+'},']
    return '\n'.join(lines)+'\n}\n'
if __name__=='__main__':
    new=text()
    if '--check' in sys.argv:
        same=out.exists() and eol.read(out)==new
        print('HunterRanks.lua','is up to date' if same else 'is not the one of '+str(ref.name));sys.exit(0 if same else 1)
    eol.write(out,new,crlf=False);print('HunterRanks.lua',len(new),'characters')
