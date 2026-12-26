"""A player who clicks anywhere, in a game that forgets, answers late or not at all: every class, while leveling and at level
60. No page is lost and nothing red is written, whatever happens and in whatever order. The draws are fixed; how much each
frame calculates follows the machine, so two runs are not the same to the last click.

    python tests/clicks.py                       every class, a few hundred steps each
    python tests/clicks.py ROGUE 60 12 3000 outfit   one character: level, draw, steps, what it wears
    python tests/clicks.py DRUID 60 12 3000 outfit cat   the same in one role of its class"""
import random,sys
import display,ui

EVENTS=('dress();mockEvent("PLAYER_EQUIPMENT_CHANGED")','fill();mockEvent("BAG_UPDATE_DELAYED")','fight()','reward()','mockEvent("QUEST_FINISHED")','roll()','roll(true)',
    'mockEvent("PLAYER_TARGET_CHANGED")','hover()','mockEvent("ZONE_CHANGED_NEW_AREA")','mockEvent("LOOT_OPENED")','moment=moment+1','warm=chance(.3)','mockEvent("SKILL_LINES_CHANGED")',
    'mockEvent("LEARNED_SPELL_IN_SKILL_LINE")','mockEvent(chance(.5) and "BANKFRAME_OPENED" or "BANKFRAME_CLOSED")','mockEvent("PLAYER_TALENT_UPDATE")','late()',
    'mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE")','mockEvent("QUEST_TURNED_IN",77,1,1)','mockEvent("ENCOUNTER_END",1,"General Drakkisath",1,5,1)','mockEvent("PLAYER_LOGOUT")','grow()')
WORDS=("","up","combat","reglages","atelier","modeles","preparation","boss","tenues","tenue","enchants","favoris","progression","bilan","sacs","butin","banque","verdict","oublis","quete","perf",
    "contexte solo","contexte raid","run","fresh","debug","reset","read","role","stats","points","ep","dps","favori 17068","poison mh ip6","auto")
def play(token,level,seed,steps,wear,role=None,beta=False,fresh=None):
    vm=display.session(token,first=True,level=level);g=vm.globals()
    # What a new player has: the short tooltip, the DPS of his level, nothing that opens by itself. One in two.
    fresh=seed%2==0 if fresh is None else fresh
    g.mockSimple=fresh or None
    draw=random.Random(seed)
    g.chance,g.pick=lambda p:draw.random()<p,lambda n:draw.randint(1,n)
    g.token,g.wear,g.mockRole=token,wear,role
    g.mockGoals,g.mockTour=True,draw.random()<.3 or None
    vm.execute(ui.read('tests/clicks.lua'),name='tests/clicks.lua')
    # Half of them keep their fights from the start; the others only when a click finds the switch.
    if draw.random()<.5:vm.execute('DeltaSim.logbook.set(true)')
    # The DPS below level 60, from the start (Beta.lua). A click can find its switch too.
    if beta:vm.execute('DeltaSim.beta.set(true);assert(DeltaSim.beta.on())')
    done=[]
    for n in range(steps):
        r=draw.random()
        code='return click()' if r<.56 else draw.choice(EVENTS) if r<.74 else 'SlashCmdList.DELTASIM("%s")'%draw.choice(WORDS) if r<.80 else 'scroll()' if r<.84 else 'wait()'
        done.append(code)
        try:
            said=vm.execute(code)
            if said:done[-1]='click on '+said[:50]
            wrong=vm.eval('wrong()')
        except Exception as e:wrong=str(e)
        assert not wrong,'%s %d, draw %d, step %d: %s\n   before: %s'%(token,level,seed,n,wrong,' | '.join(done[-8:]))
    kept=vm.eval('DeltaSim.logbook.count()')
    print('%s level %d%s, %s: %d steps%s, no page lost, no error OK'%(token+(' '+role if role else ''),level,' with the beta' if beta else ' as installed' if fresh else '',wear,steps,', %d fights kept'%kept if kept else ''))

CLASSES=("ROGUE","HUNTER","PALADIN","WARRIOR","MAGE","WARLOCK","PRIEST","SHAMAN","DRUID")
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1] in CLASSES:
        token,level,seed,steps,wear=sys.argv[1:6];play(token,int(level),int(seed),int(steps),wear,*sys.argv[6:7])
    else:
        import parallel
        parallel.run("clicks",[("play",(token,60,j,300,("outfit","anything")[j%2])) for j,token in enumerate(CLASSES)]+
            [("play",(token,9+6*j,100+j,300,("anything","little","unknown","nothing")[j%4])) for j,token in enumerate(CLASSES)]+
            # As installed, while leveling: the DPS of the level is there from the start.
            [("play",(token,12+5*j,300+j,300,"anything",None,False,True)) for j,token in enumerate(CLASSES)]+
            # A role that has an engine of its own.
            [("play",("DRUID",60,208,300,"outfit","cat"))])
    print("Clicks anywhere OK")
