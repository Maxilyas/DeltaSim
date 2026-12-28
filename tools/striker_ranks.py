"""Every rank of the spells of the Shaman who strikes and of the techniques of the cat Druid, for the levels below 60:
DeltaSim/ShamanStrikeRanks.lua and DeltaSim/CatRanks.lua.

    python tools/striker_ranks.py            write them again from .ref/forever
    python tools/striker_ranks.py --check    say whether the files are those of that revision

Two files of the reference say everything: sim/<class>/spell_data_auto_gen.go names the ranks of each spell, and
sim/core/spelldata/spells_auto_gen.go their rows. A rank that a book of a raid teaches (book_ranks.go) is left out: nobody below
level 60 has it. What all the ranks of a spell share, its school, its price in energy, its cooldown, how long a totem stands, stays
where level 60 has it (ShamanStrikes.lua, D.spells; DruidCatCombat.lua): this tool stops if a rank says otherwise. The paw of a Druid
comes from its database, assets/database. DELTASIM_REFERENCE names another checkout.
Read by DeltaSim/ShamanStrikes.lua and DeltaSim/DruidCatCombat.lua (D.known). The spells of the same classes when they cast are in
tools/caster_ranks.py."""
import json,math,re,subprocess,sys
import eol
import paladin_ranks as rows
root,ref,data,place,number=rows.root,rows.ref,rows.data,rows.place,rows.number

def spell(i):
    """The row of a spell: what its first line says, then its effects in their order."""
    text=data[slice(*place[i])];head=text.split('\n',1)[0];power=re.search(r'Powers: \[\]Power\{\{(.*?)\}\}',text)
    effects=[dict(kind=re.search(r'Type: dbcenums\.(\w+)',e)[1],aura=(re.search(r'Aura: dbcenums\.(\w+)',e) or [0,''])[1],points=number('BasePoints',e),gain=round(number('PPL',e),4),width=round(number('Variance',e),7),
        share=round(number('SPCoef',e),4),power=round(number('APCoef',e),4),each=round(number('PointsPerResource',e),4),every=number('PeriodMs',e)/1000) for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',text) if 'Type: ' in e]
    refs=re.search(r'RefIDs: \[\]int32\{([\d, ]*)\}',head)
    return dict(id=i,level=int(number('SpellLevel',head)),first=int(number('BaseLevel',head)),last=int(number('MaxLevel',head)) or 99,mana=number('Cost',power[1]) if power else 0,percent=number('CostPct',power[1]) if power else 0,effects=effects,refs=[int(n) for n in refs[1].split(',')] if refs else [],
        charges=number('ProcCharges',head),pause=number('ICDMs',head)/1000,cast=number('CastTimeMs',head)/1000,lasts=number('DurationMs',head)/1000,wait=(number('CooldownMs',head) or number('CategoryCooldownMs',head))/1000,speed=number('Speed',head),rate=number('RPPM',head))
def only(q,kind,aura=''):
    found=[e for e in q['effects'] if e['kind']==kind and (not aura or e['aura']==aura)]
    assert len(found)==1,(q['id'],kind,aura,found);return found[0]
def hurts(q):return only(q,'E_SCHOOL_DAMAGE')
def steady(e):assert e['gain']==0,e;return e
# ---- the numbers of a rank, after its spell, its level, its mana and the last level that adds to it. A row that another spell carries,
# the blow of a totem or the strike that sits on a weapon, says from which level it grows: that of its rank.
def of(q,hit):
    assert hit['level']==hit['first']==q['level'],(q['id'],hit['id'],'grows from another level than the one that teaches it');return hit
def blow(q,_=None):
    e=hurts(of(q,q));return q['last'],e['points'],e['gain'],e['width'],e['share']
def copy(ids):
    """The copy of an overload: no table of the game names it (electric_spell.go)."""
    def read(q,j):
        hit=of(q,spell(ids[j]));e=hurts(hit);assert hit['last']==q['last'];return hit['last'],e['points'],e['gain'],e['width'],e['share']
    return read
def burn(q,_):
    e,tick=hurts(of(q,q)),steady(only(q,'E_APPLY_AURA','A_PERIODIC_DAMAGE'));assert (q['lasts'],tick['every'],e['width'])==(12,3,0),q['id']
    return q['last'],e['points'],e['gain'],e['share'],tick['points'],tick['share']
def nova(q,j):
    hit=of(q,spell(ladder('FireNovaTriggered')[j]));e=hurts(hit);return hit['last'],e['points'],e['gain'],e['width'],e['share'],hit['id']
def magma(q,_):
    # The totem's first word is its pulse, its second the aura that casts it every two seconds (fire_totems.go).
    hit=of(q,spell(q['refs'][0]));e=steady(hurts(hit));tick=only(spell(q['refs'][1]),'E_APPLY_AURA')
    assert (e['width'],tick['every'])==(0,2),q['id'];return 99,e['points'],e['share'],hit['id']
def searing(q,j):
    hit=of(q,spell(ladder('SearingTotemTriggered')[j]));e=steady(hurts(hit));assert hit['cast']==2.2;return 99,e['points'],e['width'],e['share'],q['lasts'],hit['id']
def wind(q,j):
    # The reference gives none to the first two ranks, as its first logs read (docs/evidence/EV-0002). Since the changes of 5 December 2026 they
    # add what their rows say: 100 and 176 measured on 747 strikes of Shamans who level, 95 and 179 here (docs/AVANT-60.md).
    return 99,spell(ladder('WindfuryTotemTriggered')[j])['effects'][1]['points']
def gives(name,kind,aura,times=1):
    def read(q,j):
        row=spell(ladder(name)[j]);assert row['level']==q['level'];return 99,steady(only(row,kind,aura))['points']*times
    return read
def sits(kind,aura=''):
    """What it puts on the weapon: the attack power, the fire in a hundred seconds of the weapon, the frost of a strike."""
    def read(q,_):
        hit=of(q,spell(q['refs'][0]));e=only(hit,kind,aura);return hit['last'],e['points'],e['gain']
    return read
def tide(q,_):
    e=steady(only(spell(q['refs'][0]),'E_APPLY_AREA_AURA_PARTY','A_PERIODIC_ENERGIZE'));assert (e['every'],q['lasts'])==(3,13),q['id'];return 99,e['points']
def orb(q,_):
    # Three charges, one for a blow that lands on him, at most one in three seconds and a half (shields.go).
    hit=of(q,spell(q['refs'][0]));e=steady(hurts(hit));assert (e['share'],e['width'],q['charges'],q['pause'])==(.267,0,3,3.5),q['id'];return 99,e['points'],hit['id']
def frost(q,_):
    # Nine strikes a minute: a count of the last rank (spells_auto_gen.go), and the game gives no rate to the others.
    hit=spell(q['refs'][0]);e=hurts(hit);assert (hit['level'],hit['first'],e['share'],e['width'])==(q['level'],q['level'],.1,0) and hit['rate'] in (0,9),q['id'];return hit['last'],e['points'],e['gain'],hit['id']
# ---- the techniques of the cat, all of them at one price. No level adds anything to them.
def swipe(percent,energy):
    """A blow of the paw: its points, before its percentage."""
    def read(q,_):
        assert only(q,'E_WEAPON_PERCENT_DAMAGE')['points']==percent and q['mana']==energy,q['id'];return 99,steady(only(q,'E_WEAPON_DAMAGE'))['points']
    return read
def rake(q,_):
    e,tick=steady(hurts(q)),steady(only(q,'E_APPLY_AURA','A_PERIODIC_DAMAGE'))
    assert (q['mana'],q['lasts'],tick['every'],e['power'],tick['power'])==(40,9,3,.065,.065),q['id'];return 99,e['points'],tick['points']
def rip(q,_):
    e=steady(only(q,'E_APPLY_AURA','A_PERIODIC_DAMAGE'));assert (q['mana'],q['lasts'],e['every'],e['power'])==(30,12,2,.0114),q['id'];return 99,e['points'],e['each']
def bite(q,_):
    e=steady(hurts(q));assert (q['mana'],e['power'])==(35,.037),q['id'];return 99,e['points'],e['width'],e['each'],only(q,'E_DUMMY')['points']/100
def faerie(q,_):
    assert q['lasts']==40,q['id'];return 99,-only(q,'E_APPLY_AURA','A_MOD_ARMOR_NO_MODS')['points'],q['mana']
def taught(q,_):return 99,
# ---- the techniques of a bear (DruidBear.lua), who pays them with rage.
def maul(rage,wait):
    def read(q,_):
        assert (q['mana'],q['wait'])==(10*rage,wait),q['id'];return 99,steady(only(q,'E_WEAPON_DAMAGE'))['points']
    return read
def wide(q,_):
    e=steady(hurts(q));assert (q['mana'],e['power'],e['width'])==(200,.03,0),q['id'];return 99,e['points']
def lacerate(q,_):
    # The blow is a fifth of the paw for each stack, whatever the rank (lacerate.go).
    e=steady(only(q,'E_APPLY_AURA','A_PERIODIC_DAMAGE'));assert (q['mana'],q['lasts'],e['every'],only(q,'E_DUMMY')['points'])==(150,15,3,20),q['id'];return 99,e['points']
def shared(percent):
    """What costs a share of the mana that his level gives."""
    def read(q,_):assert q['percent']==percent,q['id'];return 99,
    return read
BLOW='its points, what a level adds, how far it rolls, its share of the spell power'
POWER='its attack power, what a level adds'
SHAMAN=[('bolt','LightningBolt',lambda q,j:(*blow(q),q['cast']),BLOW+', then the seconds of its cast'),
 ('echo','LightningBolt',copy((408439,408440,408441,408442,408443,408472,408473,408474,408475,408477)),'the copy of its overload: '+BLOW),
 ('chain','ChainLightning',blow,BLOW),('fork','ChainLightning',copy((408479,408481,408482,408484)),'the copy of its overload: '+BLOW),
 ('earth','EarthShock',blow,BLOW),('frost','FrostShock',blow,BLOW),
 ('flame','FlameShock',burn,'its points, what a level adds, its share of the spell power, then a tick of its burn and the share of a tick'),
 ('nova','FireNova',nova,BLOW+', then the spell of its hits'),
 ('magma','MagmaTotem',magma,'a pulse, its share of the spell power, the spell of its pulses'),
 ('searing','SearingTotem',searing,'a hit, how far it rolls, its share of the spell power, how long it stands, the spell of its hits'),
 ('wind','WindfuryTotem',wind,'the attack power of its strike'),
 ('strength','StrengthOfEarthTotem',gives('StrengthOfEarthTotemTriggered','E_APPLY_AREA_AURA_RAID','A_MOD_STAT'),'its Strength'),
 ('grace','GraceOfAirTotem',gives('GraceOfAirTotemTriggered','E_APPLY_AREA_AURA_RAID','A_MOD_STAT'),'its Agility'),
 ('spring','ManaSpringTotem',gives('ManaSpringTotemTriggered','E_APPLY_AREA_AURA_PARTY','A_PERIODIC_ENERGIZE'),'its mana every two seconds'),
 ('tide','ManaTideTotem',tide,'its mana every three seconds'),('shield','LightningShield',orb,'one of its three orbs, the spell that it is'),
 ('windfury','WindfuryWeapon',sits('E_APPLY_AURA','A_MOD_ATTACK_POWER'),POWER),('rockbiter','RockbiterWeapon',sits('E_APPLY_AURA','A_MOD_ATTACK_POWER'),POWER),
 ('flametongue','FlametongueWeapon',sits('E_DUMMY'),'its fire in a hundred seconds of the weapon, what a level adds'),
 ('frostbrand','FrostbrandWeapon',frost,'its frost, what a level adds, the spell of its strikes')]
CAT=[('form','CatForm',shared(55),'his form'),('claw','Claw',swipe(140,45),'Claw: its points'),('shred','Shred',swipe(200,60),'Shred: its points'),('ravage','Ravage',swipe(435,60),'Ravage: its points'),
 ('rake','Rake',rake,'Rake: its points, those of a tick'),('rip','Rip',rip,'Rip: the points of a tick, what each combo point adds'),
 ('bite','FerociousBite',bite,'Ferocious Bite: its points, how far they roll, what each combo point adds, what each point of energy that is left adds'),
 ('faerie','FaerieFire',faerie,'Faerie Fire: the armor that it takes away, its mana out of his form'),('innervate','Innervate',shared(5),'Innervate'),
 ('bear','BearForm',shared(55),'the form of a bear'),('maul','Maul',maul(15,0),'Maul: its points'),('gore','PrimalBite',maul(20,6),'Primal Bite: its points'),
 ('swipe','Swipe',wide,'Swipe: its points'),('lacerate','Lacerate',lacerate,'Lacerate: a tick of one stack'),('omen','16864',taught,'Omen of Clarity'),('poised','1328829',taught,'Poised')]
# The class, the file, the folder of the reference, what the file says of itself, the spells.
FILES=[('SHAMAN','ShamanStrikeRanks.lua','sim/shaman','the spells of the Shaman who strikes, the first one first. A rank: its spell, the level that teaches it, its mana, the\n-- last level that adds to it, then its numbers.',SHAMAN),
 ('DRUID','CatRanks.lua','sim/druid','the techniques of the cat and of the bear, the first one first. A rank: its spell, the level that teaches it, then its numbers.',CAT)]
ladders={}
def ladder(name):
    if name.isdigit():return [int(name)]
    found=[i for i in map(int,ladders[name].split(',')) if i not in rows.books]
    # A row beside the ranks: what a totem of another kind, or of a raid, shares the name of.
    return [i for i in found if not name.endswith('Triggered') or spell(i)['effects'] and (spell(i)['level']==spell(i)['first'] or name=='WindfuryTotemTriggered')]
def show(v):return '%d'%v if v==int(v) else ('%.7f'%v).strip('0')
def paws():
    """The weapons whose tooltip does not tell the paw to the point (DruidCat.lua, D.sheet): lowest*1000+highest, from the damage a second that the
    tables of the game give them before any rounding (tools/cat_rows.py), then the few that a suffix for casters makes weaker. Those of
    level 60 are all in Druid.lua."""
    import cat_rows,gear
    seen,out,weaker={},{},{}
    for name in ('db','leftover_db'):
        for i in json.loads((ref/('assets/database/%s.json'%name)).read_text(encoding='utf8'))['items']:seen.setdefault(i['id'],i)
    held=set(map(int,re.findall(r'\[(\d+)\]=',re.search(r'^module\.paws=\{(.*?)\}',eol.read(root/'DeltaSim/Druid.lua'),re.M|re.S)[1])))
    for id,i in sorted(seen.items()):
        if id in held or i.get('type')!=13 or not gear.wears(i,'DRUID') or not i.get('weaponSpeed'):continue
        row=i['scalingOptions']['0']
        for to,one in ((out,row),(weaker,row.get('reducedCasterWeaponDamage') or {})):
            if not one.get('unroundedDps') or not one.get('weaponDamageMin'):continue
            mean=(one['weaponDamageMin']+one['weaponDamageMax'])/2/i['weaponSpeed']
            cat,bear=(cat_rows.paw(one['unroundedDps'],pace) for pace in (1,2.5))
            if any(p!=(max(1,math.floor(mean*pace*.8)),max(1,math.floor(mean*pace*1.2+.5))) for p,pace in ((cat,1),(bear,2.5))):to[id]=bear[0]*10**9+bear[1]*10**6+cat[0]*1000+cat[1]
    def rows_(t):return ','.join('[%d]=%d'%q for q in t.items())
    return '-- the paw of the weapons whose tooltip does not tell it to the point, then with a suffix for casters: its lowest blow times a\n-- thousand, and its highest; before them, times a million, the same for a bear, whose blow is that of two seconds and a half\npaws={'+rows_(out)+'},\nweaker={'+rows_(weaker)+'},'
def text(key,folder,about,spells):
    ladders.clear();ladders.update(re.findall(r'^\t(\w+):\s+spelldata\.Ranked\(([\d, ]+)\)',(ref/folder/'spell_data_auto_gen.go').read_text(encoding='utf8'),re.M))
    sha=subprocess.run(['git','rev-parse','HEAD'],cwd=ref,capture_output=True,text=True,check=True).stdout.strip()
    out=['-- Generated by tools/striker_ranks.py from WoWSims Forever %s (MIT)'%sha,
     '-- The ranks of '+about,
     'if not DeltaSimClasses.active or DeltaSimClasses.active.key~="%s" then return end'%key,'DeltaSimStrikeRanks={']
    for word,name,numbers,what in spells:
        ranks,before=[],None
        for j,i in enumerate(ladder(name)):
            q=spell(i)
            # A cooldown, the pace of a projectile: the same for every rank, or the row of level 60 would lie.
            assert before in (None,(q['speed'],q['wait'])),(name,i);before=(q['speed'],q['wait'])
            last,*more=numbers(q,j)
            if key=='SHAMAN':more=[q['mana'],last,*more]
            ranks.append((q['level'],'{'+','.join(map(show,(i,q['level'],*more)))+'}'))
        assert [l for l,_ in ranks]==sorted(l for l,_ in ranks),(name,'ranks out of order')
        out+=['-- '+what,word+'={'+','.join(r for _,r in ranks)+'},']
    if key=='DRUID':out.append(paws())
    return '\n'.join(out)+'\n}\n'
if __name__=='__main__':
    wrong=0
    for key,name,*how in FILES:
        out,new=root/'DeltaSim'/name,text(key,*how)
        if '--check' in sys.argv:
            same=out.exists() and eol.read(out)==new;wrong+=not same
            print(out.name,'is up to date' if same else 'is not the one of '+str(ref.name))
        else:eol.write(out,new,crlf=False);print(out.name,len(new),'characters')
    sys.exit(wrong)
