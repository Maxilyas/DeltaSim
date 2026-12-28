"""The English version: the same keys, no French left on any screen, every text inside its box, and how the language
is chosen. Add --zip <archive>, the names of functions to run, or

    python tests/english.py walk ROGUE 27 DPS gear,goals      one walk of tests/walk.lua
    python tests/english.py walk HUNTER 60 DPS workshop --draw=talents,trade     with these pictures in apercus/"""
import re,sys
import display,modules,ui
from lupa.lua51 import LuaRuntime

# What the client itself answers: weapon skills, techniques, ranks.
WORDS={'enUS':'{kick="Kick",vanish="Vanish",expose="Expose Armor",rank="Rank 2",skills={[173]="Daggers",[43]="Swords",[44]="Axes",[54]="Maces",[160]="Two-Handed Maces",[45]="Bows",[46]="Guns",[136]="Staves",[55]="Two-Handed Swords"}}',
 'frFR':'{kick="Coup de pied",vanish="Disparition",expose="Exposer l’armure",rank="Rang 2",skills={[173]="Dagues",[43]="Épées",[44]="Haches",[54]="Masses",[160]="Masses à deux mains",[45]="Arcs",[46]="Armes à feu",[136]="Bâtons",[55]="Épées à deux mains"}}'}
def client(token="ROGUE",locale="enUS",level=60,saved=None):
    """A client in one language, before the login."""
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read("tests/mock.lua"),name="mock")
    g=vm.globals()
    g.token,g.mockLocale,g.mockLevel,g.mockSavedAsIs,g.mockGoals=token,locale,level,True,True
    vm.execute('function UnitClass()return "Localized",token end function UnitLevel()return mockLevel end function UnitGUID()return "Mock-1" end')
    if locale is None:vm.execute("GetLocale=nil")
    for f in ui.read("DeltaSim/DeltaSim.toc").splitlines():
        if f.endswith(".lua"):vm.execute(ui.read("DeltaSim/"+f),name=f)
    for f in ("tests/loot_mock.lua","tests/auto_mock.lua","tests/display.lua"):vm.execute(ui.read(f),name=f)
    if saved:g.DeltaSimDB=vm.execute("return "+saved)
    vm.execute("mockWords="+WORDS.get(locale,WORDS["enUS"]))
    vm.execute(ui.read("tests/walk.lua"),name="walk")
    return vm

# Letters and words that no English sentence of the addon holds, nor any name of its catalogue.
LETTERS=re.compile("[éèêëàâäçùûüôöîïœæÉÈÊÀÂÇÙÛÔÎŒ«»]")
FRENCH=re.compile(r"\b(les?|une|des|du|est|sont|es|ton|ta|tes|mon|mes|pour|avec|sans|sur|dans|chez|vers|par|niveau|cette|ces|ne|pas|rien|mieux|moins|tu|et|ou|au|aux|qui|que|elle|il|je|nous|vous|sac|sacs|banque|butin|objet|objets|emplacement|"
 r"arme|armes|armure|anneau|bijou|gauche|droite|cible|cibles|combats|calcul|carte|clique|clic|contexte|tenue|tenues|talents? de|joueur|marge|gain net|perte|toucher|critique|vitesse|jeu|lieu|donjon|donjons|artisan|marchand|mode|sorts?|coups?|"
 r"enchantement|sauvegarde|voleur|chasseur|inconnue?|aucune?|deux|trois|plusieurs|autres?|encore|ici|retour|avant|jamais|toujours|poids|score de|PA|PV|pa|po|pc(?!\.)|soit|fiche)\b",re.I)
def french(text):
    """What is French in a text, if anything."""
    plain=re.sub(r"\|c[0-9a-fA-F]{8}|\|r|\|T.*?\|t|\|H.*?\|h|\|h","",text)
    # A name cut by the width of its box, and a dish.
    plain=re.sub(r"\S*…|Flank au Poivre|Bijou's|Artisan's|Je'neu|du'Paige","",plain)
    if plain.strip() in ("Français",):return None
    m=LETTERS.search(plain) or next((w for w in FRENCH.finditer(plain) if w[0] not in ENGLISH),None)
    return m and m[0]
# The same letters mean something in English.
ENGLISH={"PA","mode","Mode","par","Par","sort","Sort","critique","coup","Coup"}

def texts(step):
    """Everything a step shows: labels, tooltips, chat lines."""
    name,kind,data=step[:3]
    if kind!="window":return [v for v in data.values()] if kind=="text" else []
    out=[]
    for c in data.values():
        for key in ("text","tip","nativeTip"):
            v=c[key]
            if isinstance(v,str) and (key!="text" or c.k=="label"):out.append(v)
    return out
NAMED=re.compile(r"(?<![\w./])([a-z][A-Za-z]*)(?:\.[A-Za-z0-9_]+)+(?![\w/])")
def unnamed(text,families):
    """The name of a text instead of the text: "folk.DRUID.bear" once stood in a sentence, because nobody had written it."""
    return next((m[0] for m in NAMED.finditer(text) if m[1] in families),None)
def walk(token,level,mode="DPS",parts="tips,gear,goals,fight,settings,workshop,bank,level,quests,rolls,answers,content,chat",draw=(),locale="enUS",saved=None):
    """No French and nothing out of its box, on every screen of one character. In French, only the boxes. saved: what his settings were."""
    level=int(level)
    vm=client(token,level=level,locale=locale,saved=saved)
    ui.bind(vm)
    own=locale=="frFR"
    steps,found,wide,bare=0,{},{},{}
    families={k.split(".")[0] for k in vm.eval("DeltaSim.language.list.en") if "." in k}
    walker=vm.globals().walk(token,level,mode,vm.table_from(parts.split(",")))
    while True:
        step=walker()
        if step is None:break
        name,kind,data=step[:3];steps+=1
        for text in texts(step):
            word=not own and french(text)
            if word:found.setdefault(text,(name,word))
            key=unnamed(text,families)
            if key:bare.setdefault(key,name)
            if ui.lost(re.sub(r"\|c[0-9a-fA-F]{8}|\|r","",text)):wide.setdefault("cut: "+text,name)
        if kind=="window" and ui.FONTS:
            commands,dims=list(data.values()),(step[3],step[4])
            try:ui.draw(None,name,strict=True,commands=commands,dims=dims,scale=2,dry=True)
            except AssertionError as e:wide.setdefault(str(e.args[0][1:] if e.args else e),name)
            if any(name.startswith(d) for d in draw):
                try:ui.draw(None,"en-%s-%d-%s"%(token.lower(),level,re.sub(r"\W+","-",name)),commands=commands,dims=dims,scale=2)
                except AssertionError:pass
    assert not found,"French left:\n"+"\n".join("%s: %r in %r"%(where,word,text[:200]) for text,(where,word) in list(found.items())[:60])+"\n%d texts"%len(found)
    assert not bare,"Texts that nobody wrote:\n"+"\n".join("%s: %s"%(where,key) for key,where in bare.items())
    assert not wide,"Out of its box:\n"+"\n".join("%s: %s"%(where,why[:260]) for why,where in list(wide.items())[:60])+"\n%d texts"%len(wide)
    if saved:assert vm.eval("DeltaSim.beta.on() or DeltaSim.beta.answer()~=nil or DeltaSim.live.level==60"),"the beta went off on the way"
    print("%s, level %d, %s: %d screens in %s%s, every text in its box OK"%(token,level,mode,steps,"French" if own else "English"," with the beta" if saved else ""))

def keys():
    """The same keys with the same places for numbers and names, nothing French in the English table, every note of the
    data files translated for the classes that have an engine."""
    vm=client()
    lists={k:dict(vm.eval("DeltaSim.language.list."+k)) for k in ("fr","en")}
    fr,en=lists["fr"],lists["en"]
    assert set(fr)==set(en),set(fr)^set(en)
    for name in ("Texts","TextsEN"):
        written=re.findall(r'\["([^"]+)"\]=',ui.read("DeltaSim/%s.lua"%name))
        assert len(written)==len(set(written)),(name,"written twice",[k for k in set(written) if written.count(k)>1])
    def places(text):return [x for x in re.findall(r"%[-+0-9.]*[a-zA-Z%]",text) if x!="%%"]
    # A statistic follows its number: "% hit" is no place. The date is written by the clock of the client.
    label=re.compile(r"(short|enchant|fact|cell)\.|sets\.date$")
    for k in fr:
        # English may leave out the last ones, never move them.
        assert label.match(k) or places(en[k])==places(fr[k])[:len(places(en[k]))] and len(places(fr[k]))-len(places(en[k]))<2,(k,fr[k],en[k])
        assert fr[k].count("\n")==en[k].count("\n"),k
        assert not french(en[k]),(k,en[k])
        assert not re.search(r" [:;?!»]|\d %(?!s)|%% %",en[k]) and not re.search(r"\d,\d(?!\d\d)",en[k]),("French typography",k,en[k])
    same=[k for k in fr if fr[k]==en[k] and re.search("[A-Za-zÀ-ÿ]{4}",re.sub("%.","",fr[k]))]
    notes=set()
    for token in ("ROGUE","HUNTER","PALADIN","WARRIOR"):
        vm=client(token)
        for text,said in vm.execute("""
local out={}
for _,steps in pairs(DeltaSim.class.setMissing or {}) do for _,text in pairs(steps) do out[text]=DeltaSim.note(text) end end
-- What gives mana back is told in the language of the window, from its numbers (ManaProfiles.lua).
local spoken=DeltaSim.class.combat and DeltaSim.class.combat.springs or {}
for _,kind in ipairs({"tips","missing","enchTips"}) do for id,text in pairs(DeltaSimEffectInfo[kind]) do out[text]=kind=="tips" and spoken[id] and "" or DeltaSim.note(text) end end
return out""").items():
            if said=="":assert not french(text),text;continue
            # The file of a class writes some of them with the texts of the language, by their key.
            if text in en.values():continue
            assert text!=said and not french(said),(text,said);notes.add(text)
    print("%d texts with the same places in both languages, %d written the same, %d notes of the data translated OK"%(len(fr),len(same),len(notes)))

def choice():
    """The client decides, then the saved choice, at the login. A saved file goes from one language to the other."""
    login='mockEvent("ADDON_LOADED","DeltaSim")'
    for locale,saved,want in (("frFR",None,"fr"),("enUS",None,"en"),("enGB",None,"en"),("deDE",None,"en"),(None,None,"en"),
            ("enUS",'{language="fr"}',"fr"),("frFR",'{language="en"}',"en"),("frFR",'{language="xx"}',"fr"),("frFR",'{language=true}',"fr")):
        vm=client(locale=locale,saved=saved)
        # While the files load, the saved choice cannot be known.
        assert vm.eval("DeltaSim.language.key")==("fr" if locale=="frFR" else "en"),(locale,saved)
        vm.execute(login)
        slot,buff,biome,key=vm.eval("DeltaSimProfiles.slotNames[16],DeltaSim.describe.buffs[1][2],DeltaSim.biomes.list[1].name,BINDING_NAME_DELTASIM_TOGGLE")
        assert (slot,buff,biome,key)==(("Main droite","Marque du fauve","Forêt et prairie","Ouvrir ou fermer DeltaSim") if want=="fr" else ("Main Hand","Mark of the Wild","Forest and grassland","Open or close DeltaSim")),(locale,saved,slot)
    # The setting: said in the language that was chosen, applied at the next login, forgotten by "Automatic".
    vm=client()
    vm.execute(login+'''
DeltaSimDB.talentString=DeltaSimPresets[3].code;mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
S=DeltaSim;E=S.essential;SlashCmdList.DELTASIM("");mockDrain(60000);E.navigate(4);E.settings=3;S.Draw()
press("Français")
assert(DeltaSimDB.language=="fr" and S.language.key=="en" and seen("Tape /reload pour voir DeltaSim dans la langue choisie.") and seen("What do you want on screen?"))
press("Automatic");assert(DeltaSimDB.language==nil and not seen("Tape /reload"));press("Français")
assert(DeltaSimDB.spoken=="en")
''')
    saved=display.logout(vm)
    # Answers kept in words are made again, what the player typed stays, the rest is said in the new language.
    back=client(saved=saved)
    back.execute('''
local state=DeltaSimDB.characters["Mock-1"]
assert(state.lootMemo)
state.bankSeen={{link=mockItem(17068),origin="Bank 1   ·   slot 3"}}
state.reviews={{at=1,dps=300,total=9000,duration=30,label="Typed by hand",spells={},model=310,warn="x"},{at=1,dps=300,total=9000,duration=30,label="Onyxia",spells={}}}
state.goal={key="quests",name="Quests",lines={}};state.road={name="Death Mark",code=DeltaSimPresets[7].code}
state.saved={{name="My outfit",gear={},ench={},suffix={},talents={}}}
'''+login+'''
state=DeltaSimDB.characters["Mock-1"]
assert(DeltaSim.language.key=="fr" and DeltaSimDB.spoken==nil and not state.lootMemo and not state.bankSeen[1].origin)
assert(state.reviews[1].label=="Saisie manuelle" and not state.reviews[1].model and not state.reviews[1].warn and state.reviews[2].label=="Onyxia")
assert(state.goal.name=="Quêtes" and state.road.name=="Marque de mort" and state.saved[1].name=="My outfit")
''')
    # A French file that never changed keeps the shape it always had.
    vm=client(locale="frFR");vm.execute(login+';mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);assert(DeltaSimDB.spoken==nil and DeltaSimDB.language==nil)')
    print("Language: client, saved choice, setting, a saved file from one language to the other OK")

def commands():
    """The French words and the English ones lead to the same place, in both languages."""
    pairs=(("sacs","bags"),("banque","bank"),("butin","loot"),("objectifs","goals"),("combat","fight"),("bilan","review"),("progression","progress"),("atelier","workshop"),("enchants","enchant"),("favoris","favorites"),
        ("preparation","buffs"),("boss","target"),("tenue","outfit"),("tenues","outfits"),("reglages","settings"),("poids","weights"),("modeles","builds"),
        ("contexte donjon","context dungeon"),("contexte perso","context custom"),("oublis off","forgotten off"),("oublis tout","forgotten all"),("oublis on","forgotten on"),("quetes off","quests off"),("quetes on","quests on"),("favori 17068","favorite 17068"))
    where='''
function where(command)
 SlashCmdList.DELTASIM(command);mockDrain(60000)
 local S=DeltaSim;local E,W=S.essential,S.workshop
 return table.concat({E.page,tostring(E.real),tostring(E.settings),E.page==5 and W.room or "",W.rooms.pieces.aspect,W.rooms.pieces.filter,tostring(W.rooms.sets.view),tostring(W.rooms.talents.models),S.loot.source,
  S.context.current().key,tostring(DeltaSimDB.reminders),tostring(DeltaSimDB.questPopup),tostring(S.insights.has(17068)),#printed},"/")
end
mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.talentString=DeltaSimPresets[3].code;mockBags[0]={mockItem(17068)};DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.iterations=15,0,20
DeltaSim.bench.limit=0
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);S=DeltaSim;S.essential.navigate(1)'''
    for locale in ("frFR","enUS"):
        # Two players, one for each set of words: the same path gives the same states.
        both=[client(locale=locale) for _ in range(2)]
        for vm in both:vm.globals().mockGoals=False;vm.execute(where)
        for pair in pairs:
            a,b=[vm.globals().where(word) for vm,word in zip(both,pair)]
            assert a==b,(locale,pair,a,b)
        assert vm.eval("printed[#printed]")
    print("Commands: %d French words and their English ones OK"%len(pairs))

LOW="tips,gear,goals,fight,settings,workshop,bank,level,quests,rolls,answers,chat"
WALKS=[(t,l,"DPS",LOW) for t in ("ROGUE","HUNTER","PALADIN") for l in (1,12,27,45,57)]
WALKS+=[(t,60,"DPS",parts) for t in ("ROGUE","HUNTER","PALADIN","WARRIOR") for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat","content")]
WALKS+=[(t,60,"EP",parts) for t in ("HUNTER","PALADIN") for parts in (LOW,"content")]+[("ROGUE",27,"DPS","content")]
# The Paladin who heals, then the one who holds, in English, and the Warrior who holds in French: what a tank reads is a share, wider than
# a DPS. The Shaman who heals in both languages: his three roles fight.
WALKS+=[("PALADIN",60,"holy",LOW)]+[("PALADIN",60,"tank",parts) for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat")]
WALKS+=[("WARRIOR",60,"tank",parts,(),"frFR") for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat")]
WALKS+=[("SHAMAN",60,"restoration",parts) for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat")]+[("SHAMAN",60,"restoration",parts,(),"frFR") for parts in ("workshop","tips,gear,goals,fight,settings")]
# The Druid has two engines, one for the cat, his usual role, and the bear, one for Balance and for who heals.
WALKS+=[("DRUID",60,role,parts) for role in ("balance","cat","bear","restoration") for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat")]+[("DRUID",60,"restoration",parts,(),"frFR") for parts in ("workshop","tips,gear,goals,fight,settings")]
# The classes that have roles, each at the beginning of its road and at its end, two of them in between. The Warrior ends above.
PLAIN=("WARRIOR","MAGE","WARLOCK","PRIEST","SHAMAN","DRUID")
WALKS+=[(t,l,"DPS",LOW) for t in PLAIN for l in (12,60) if t!="WARRIOR" or l<60]+[("MAGE",27,"DPS",LOW),("DRUID",45,"DPS",LOW),("SHAMAN",1,"DPS",LOW)]+[(t,60,"DPS","content") for t in ("PRIEST","DRUID")]
# The same screens in French, whose words are longer: no text out of its box, no sentence without its end.
WALKS+=[(t,l,"DPS",LOW,(),"frFR") for t,l in (("PRIEST",25),("PALADIN",38),("DRUID",45))]
WALKS+=[("ROGUE",60,"DPS",parts,(),"frFR") for parts in ("workshop","tips,gear,goals,fight,settings","bank,quests,rolls,answers,chat")]
# And with the DPS of his level (Beta.lua): four classes that fight four ways, in both languages.
WALKS+=[(t,l,"DPS",LOW,(),locale,"{beta=true}") for t,l,locale in (("WARLOCK",45,"enUS"),("PRIEST",25,"frFR"),("DRUID",45,"enUS"),("PALADIN",38,"frFR"))]
# And the share of who heals there.
WALKS+=[(t,l,role,LOW,(),locale,"{beta=true}") for t,l,role,locale in (("PALADIN",42,"holy","frFR"),("SHAMAN",24,"restoration","enUS"))]
# The three tanks at their level: what two of them deal, how long the third one holds.
WALKS+=[(t,l,role,LOW,(),locale,"{beta=true}") for t,l,role,locale in (("WARRIOR",35,"tank","enUS"),("PALADIN",45,"tank","frFR"),("DRUID",25,"bear","enUS"))]

if __name__=="__main__":
    args=[a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".zip")]
    pictures=next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--draw=")),())
    if args and args[0]=="walk":walk(*args[1:],draw=pictures)
    elif args:
        for name in args:globals()[name]()
    else:
        import parallel
        parallel.run("english",[(n,()) for n in ("keys","choice","commands")]+[("walk",w) for w in WALKS])
        print("English version OK")
