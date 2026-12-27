"""Every rank of the spells of a class that casts, for the levels below 60: DeltaSim/MageRanks.lua, WarlockRanks.lua, and the next ones.

    python tools/caster_ranks.py            write them again from .ref/forever
    python tools/caster_ranks.py --check    say whether the files are those of that revision

Two files of the reference say everything: sim/<class>/spell_data_auto_gen.go names the ranks of each spell, and
sim/core/spelldata/spells_auto_gen.go their rows. A rank that a book of a raid teaches (book_ranks.go) is left out: nobody below
level 60 has it. What all the ranks of a spell share, its school, its range, its cooldown and the talents that change it, stays in the
row of level 60 (Casters.lua): this tool stops if a rank says otherwise. DELTASIM_REFERENCE names another checkout.
The school of each wand comes from its database, assets/database: what a debuff adds to a school, it adds to these shots.
Read by DeltaSim/CasterProfiles.lua (D.known). To add a class: its line in CLASSES, its file in DeltaSim.toc."""
import json,re,subprocess,sys
import eol
import paladin_ranks as rows
root,ref,data,place,number=rows.root,rows.ref,rows.data,rows.place,rows.number

def spell(i):
    """The row of a spell: what its first line says, then its effects in their order."""
    text=data[slice(*place[i])];head=text.split('\n',1)[0];power=re.search(r'Powers:\s+\[\]Power\{\{(.*?)\}',text)
    effects=[dict(kind=re.search(r'Type: dbcenums\.(\w+)',e)[1],aura=(re.search(r'Aura: dbcenums\.(\w+)',e) or [0,''])[1],points=number('BasePoints',e),gain=round(number('PPL',e),4),width=number('Variance',e),share=number('SPCoef',e),
        every=number('PeriodMs',e),fires=int(number('TriggerID',e))) for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',text) if 'Type: ' in e]
    level,first=int(number('SpellLevel',head)),int(number('BaseLevel',head))
    assert level==first,(i,'grows from another level than the one that teaches it')
    return dict(id=i,level=level,last=int(number('MaxLevel',head)) or 99,mana=number('Cost',power[1]) if power else 0,percent=number('CostPct',power[1]) if power else 0,effects=effects,
        cast=number('CastTimeMs',head),lasts=number('DurationMs',head),speed=number('Speed',head),wait=number('CooldownMs',head) or number('CategoryCooldownMs',head))
def hurts(q,*aura):
    found=[e for e in q['effects'] if (e['aura'] in aura if aura else e['kind'] in('E_SCHOOL_DAMAGE','E_HEALTH_LEECH'))]
    assert len(found)==1,(q['id'],aura,found);return found[0]
# ---- the numbers of a rank, after its spell, its level, its mana and the last level that adds to it
def blow(q):
    """One hit: its cast in seconds, its points, what a level adds, how far it rolls, its share of the spell power."""
    e=hurts(q);return q['cast']/1000,e['points'],e['gain'],e['width'],e['share']
def burn(q):
    """The same, then what it leaves: the points of a tick, their share of the spell power, how many."""
    e=hurts(q,'A_PERIODIC_DAMAGE');assert e['gain']==0,q['id'];return *blow(q),e['points'],e['share'],q['lasts']/e['every']
def lasts(q):
    """A spell that only leaves something, or a channel that hurts each second by itself: its cast, nothing where a hit would be, then a tick, its
    share, how many, and what a level adds to it."""
    e=hurts(q,'A_PERIODIC_DAMAGE','A_PERIODIC_LEECH');more=(e['gain'],) if e['gain'] else ();return q['cast']/1000,0,0,0,0,e['points'],e['share'],q['lasts']/e['every'],*more
def channel(q,hit):
    """The seconds between two hits, their number, then the hit itself, another spell that the row names or that goes by its rank."""
    e=hurts(hit);every=next(e['every'] for e in q['effects'] if e['every'])
    assert e['width']==0 and (hit['level'],hit['last'])==(q['level'],q['last']),q['id'];return every/1000,q['lasts']/every,e['points'],e['gain'],e['share']
def bolts(q):
    """The same, after a first one that leaves as the channel starts. The spell names its bolt and its channel (sim/priest/penance.go), and only the bolt
    says the last level that adds to it."""
    bolt,_,beat=map(int,re.search(r'RefIDs: \[\]int32\{([\d, ]+)\}',data[slice(*place[q['id']])])[1].split(','));bolt,beat=spell(bolt),spell(beat)
    q['last']=bolt['last'];return channel(dict(beat,level=q['level'],last=q['last']),bolt)
def missiles(q,_):return channel(q,spell(hurts(q,'A_PERIODIC_TRIGGER_SPELL')['fires']))
def area(name):return lambda q,j:channel(q,spell(ladder(name)[j]))
def none(q):return ()
def stands(q):return q['lasts']/1000,
def blesses(q):return next((e['points'] for e in q['effects'] if e['aura']=='A_MOD_STAT'),0),
def gives(q):
    e=q['effects'][0];return (e['points'],e['gain']) if e['gain'] else (e['points'],)
CLASSES={'MAGE':('Mage','sim/mage',[
 ('frostbolt','Frostbolt',blow),('fireball','Fireball',burn),('fireBlast','FireBlast',blow),('scorch','Scorch',blow),('pyroblast','Pyroblast',burn),('frostfireBolt','FrostfireBolt',burn),
 ('arcaneBlast','ArcaneBlast',blow),('arcaneWrath','ArcaneWrath',blow),('arcaneMissiles','ArcaneMissiles',missiles),('iceLance','IceLance',blow),('coneOfCold','ConeOfCold',blow),('blizzard','Blizzard',area('BlizzardTriggered')),
 ('iceBarrier','IceBarrier',none),('blink','Blink',none),('mageArmor','MageArmor',none),('arcaneIntellect','ArcaneIntellect',gives)]),
 'WARLOCK':('Warlock','sim/warlock',[
 ('shadowBolt','ShadowBolt',blow),('searingPain','SearingPain',blow),('incinerate','Incinerate',blow),('conflagrate','Conflagrate',blow),('shadowburn','Shadowburn',blow),
 ('firebolt','Firebolt',blow),('lashOfPain','LashOfPain',blow),('immolate','Immolate',burn),('corruption','Corruption',lasts),('baneOfAgony','BaneOfAgony',lasts),('siphonLife','SiphonLife',lasts),('wrack','Wrack',lasts),
 ('lifeTap','LifeTap',gives),('bloodPact','BloodPact',gives)]),
 'PRIEST':('Priest','sim/priest',[
 ('mindBlast','MindBlast',blow),('shadowWordDeath','ShadowWordDeath',blow),('smite','Smite',blow),('holyFire','HolyFire',burn),('shadowWordPain','ShadowWordPain',lasts),('devouringPlague','DevouringPlague',lasts),('mindFlay','MindFlay',lasts),
 ('starshards','Starshards',lasts),('penance','Penance',bolts),
 ('vampiricEmbrace','VampiricEmbrace',none),('powerWordFortitude','PowerWordFortitude',gives),('divineSpirit','DivineSpirit',gives)]),
 'SHAMAN':('Shaman','sim/shaman',[
 ('lightningBolt','LightningBolt',blow),('chainLightning','ChainLightning',blow),('overload','lightningBoltOverloadRanks',blow),('chainOverload','chainLightningOverloadRanks',blow),('earthShock','EarthShock',blow),('searingAttack','SearingTotemTriggered',blow),
 ('flameShock','FlameShock',burn),('searingTotem','SearingTotem',stands)]),
 'DRUID':('Druid','sim/druid',[
 ('wrath','Wrath',blow),('starfire','Starfire',blow),('moonfire','Moonfire',burn),('insectSwarm','InsectSwarm',lasts),('markOfTheWild','MarkOfTheWild',blesses)])}
SAYS={stands:'how many seconds it stands',blesses:'what it adds to each statistic',lasts:'what only leaves something: the same, nothing for the hit, and what a level adds to a tick when it adds any',blow:'the seconds of its cast, its points, what a level adds, how far it rolls, its share of the spell power',burn:'the same, then a tick of what it leaves: its points, its share, how many',
 missiles:'a channel: the seconds between two hits, how many, then the points of one, what a level adds, its share',
 bolts:'a channel: the seconds between two bolts, how many after the one that leaves as it starts, then the points of one, what a level adds, its share',none:'nothing more',gives:'what it gives, and what a level adds to that when it adds any'}
SCHOOLS=dict(enumerate(('arcane','fire','frost','holy','nature','shadow'),1)) # proto/common.proto, SpellSchool; none is a blow
def wands():
    by={}
    for name in ('db','leftover_db'):
        for i in json.loads((ref/('assets/database/%s.json'%name)).read_text(encoding='utf8'))['items']:
            if i.get('rangedWeaponType')==5:by.setdefault(SCHOOLS.get(i.get('spellSchool'),'physical'),set()).add(i['id'])
    return 'wands={'+',\n'.join('%s={%s}'%(school,','.join(map(str,sorted(ids)))) for school,ids in sorted(by.items()))+'},'
ladders={}
def ladder(name):return [i for i in map(int,ladders[name].split(',')) if i not in rows.books]
def show(v):return '%d'%v if v==int(v) else ('%.7f'%v).strip('0')
def text(key):
    name,folder,spells=CLASSES[key]
    sha=subprocess.run(['git','rev-parse','HEAD'],cwd=ref,capture_output=True,text=True,check=True).stdout.strip()
    ladders.clear();ladders.update(re.findall(r'^\t(\w+):\s+spelldata\.(?:Ranked|Talent)\(([\d, ]+)\)',(ref/folder/'spell_data_auto_gen.go').read_text(encoding='utf8'),re.M))
    # What only the code of the class names: the overload of each bolt.
    for file in sorted((ref/folder).glob('*.go')):ladders.update(re.findall(r'^var (\w+) = spelldata\.Ranked\(([\d, ]+)\)',file.read_text(encoding='utf8'),re.M))
    out=['-- Generated by tools/caster_ranks.py from WoWSims Forever %s (MIT)'%sha,
     '-- The ranks of the spells of his fights below level 60, the first one first. A rank: its spell, the level that teaches it, its mana, the',
     '-- last level that adds to it, then its numbers. Below zero, the mana is so many per cent of what the level gives.',
     'if not DeltaSimClasses.active or DeltaSimClasses.active.key~="%s" then return end'%key,'DeltaSimCasterRanks={']
    said=None
    for word,name,numbers in spells:
        ranks,before=[],None
        for j,i in enumerate(ladder(name)):
            q=spell(i)
            # A cooldown, the pace of a projectile: the same for every rank, or the row of level 60 would lie.
            assert before in (None,(q['speed'],q['wait'])),(name,i);before=(q['speed'],q['wait'])
            more=numbers(q,j) if numbers.__code__.co_argcount==2 else numbers(q)
            ranks.append((q['level'],'{'+','.join(map(show,(i,q['level'],-q['percent'] if q['percent'] else q['mana'],q['last'],*more)))+'}'))
        assert [l for l,_ in ranks]==sorted(l for l,_ in ranks),(name,'ranks out of order')
        what=SAYS.get(numbers) or SAYS[missiles]
        if what!=said:out.append('-- '+what);said=what
        out.append(word+'={'+','.join(r for _,r in ranks)+'},')
    if key not in('SHAMAN','DRUID'):out+=['-- the school of each wand',wands()] # these two shoot none
    return '\n'.join(out)+'\n}\n'
if __name__=='__main__':
    wrong=0
    for key,(name,_,_) in CLASSES.items():
        out,new=root/('DeltaSim/%sRanks.lua'%name),text(key)
        if '--check' in sys.argv:
            same=out.exists() and eol.read(out)==new;wrong+=not same
            print(out.name,'is up to date' if same else 'is not the one of '+str(ref.name))
        else:eol.write(out,new,crlf=False);print(out.name,len(new),'characters')
    sys.exit(wrong)
