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
 r"enchantement|sauvegarde|voleur|chasseur|inconnue?|aucune?|deux|trois|plusieurs|autres?|encore|ici|retour|avant|jamais|toujours|poids|score de|PA|PV|pa|po|pc|soit|fiche)\b",re.I)
def french(text):
    """What is French in a text, if anything."""
    plain=re.sub(r"\|c[0-9a-fA-F]{8}|\|r|\|T.*?\|t|\|H.*?\|h|\|h","",text)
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
def walk(token,level,mode="DPS",parts="tips,gear,goals,fight,settings,workshop,bank,level,quests,rolls,answers,content,chat",draw=()):
    """No French and nothing out of its box, on every screen of one character."""
    level=int(level)
    vm=client(token,level=level)
    ui.bind(vm)
    steps,found,wide=0,{},{}
    walker=vm.globals().walk(token,level,mode,vm.table_from(parts.split(",")))
    while True:
        step=walker()
        if step is None:break
        name,kind,data=step[:3];steps+=1
        for text in texts(step):
            word=french(text)
            if word:found.setdefault(text,(name,word))
        if kind=="window" and ui.FONTS:
            commands,dims=list(data.values()),(step[3],step[4])
            try:ui.draw(None,name,strict=True,commands=commands,dims=dims,scale=2,dry=True)
            except AssertionError as e:wide.setdefault(str(e.args[0][1:] if e.args else e),name)
            if any(name.startswith(d) for d in draw):
                try:ui.draw(None,"en-%s-%d-%s"%(token.lower(),level,re.sub(r"\W+","-",name)),commands=commands,dims=dims,scale=2)
                except AssertionError:pass
    assert not found,"French left:\n"+"\n".join("%s: %r in %r"%(where,word,text[:200]) for text,(where,word) in list(found.items())[:60])+"\n%d texts"%len(found)
    assert not wide,"Out of its box:\n"+"\n".join("%s: %s"%(where,why[:260]) for why,where in list(wide.items())[:60])+"\n%d texts"%len(wide)
    print("%s, level %d, %s: %d screens in English, every text in its box OK"%(token,level,mode,steps))

if __name__=="__main__":
    args=[a for a in sys.argv[1:] if not a.startswith("--")]
    pictures=next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--draw=")),())
    if args and args[0]=="walk":walk(*args[1:],draw=pictures)
