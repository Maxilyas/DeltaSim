"""The leveling companion: the card of a level, the entrance of a dungeon, weapon skills, the way to a
build, the reading at level 60 and the two sides of a trade-off. Add --zip <archive> to test a release,
--draw to write the pictures in apercus/.

The mock client answers with the signatures of the interface source of Forever 1.60.1: SpellBook,
ClassTalents, SkillInfo and Spell documentation files."""
import sys
import display,progression,quests,reminders,ui

CLIENT=progression.SETUP+'''
C_PlayerInfo={CanUseItem=function(id) if cannot[id] then return false end;return DeltaSimLevels[id]==nil or DeltaSimLevels[id]<=mockLevel end}
cannot={}
for _,name in ipairs({"EquipItemByName","UseContainerItem","PickupContainerItem","LearnTalents"}) do _G[name]=function() error(name.." called by the addon") end end
-- Talents: the client counts the points that are free.
free=0
C_ClassTalents={HasUnspentTalentPoints=function() return free>0,free,0 end}
-- Techniques of each level. known holds what the character already learned.
taught,known={},{}
spells={}
C_SpellBook={GetCurrentLevelSpells=function(level) return taught[level] end,IsSpellKnown=function(id) return known[id] or false end}
C_Spell={GetSpellName=function(id) return spells[id] and spells[id][1] or nil end,GetSpellSubtext=function(id) return spells[id] and spells[id][2] or "" end}
local french={[14144]="Attaques impitoyables",[13741]="Éviscération améliorée"}
-- Weapon skills, by skill line.
skills={}
C_SkillInfo={GetSkillLineInfoByID=function(id) local s=skills[id];return s and {skillID=id,name=s[1],rank=s[2],maxRank=s[3] or mockLevel*5,modifier=s[4] or 0} or nil end}
function shown() return DeltaSim.reminderFrame and DeltaSim.reminderFrame:IsShown() or false end
function texts()
 local S=DeltaSim
 assert(shown() and not S.reminderError,tostring(S.reminderError))
 local t,hits={},{}
 local width,height=S.reminders.size(#S.reminders.rows)
 for _,c in ipairs(S.reminderLayout(S.reminders.rows)) do
  assert(c.x>=0 and c.y>=0 and c.x+c.w<=width+.01 and c.y+c.h<=height+.01,c.k)
  if c.k=="label" then t[#t+1]=(c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
  if c.k=="hit" then
   for _,o in ipairs(hits) do assert(c.x>=o.x+o.w or o.x>=c.x+c.w or c.y>=o.y+o.h or o.y>=c.y+c.h,"overlapping clicks") end
   hits[#hits+1]=c
  end
 end
 return "\\n"..table.concat(t,"\\n").."\\n"
end
function has(text) return texts():find("\\n"..text.."\\n",1,true)~=nil end
function tip(text) for _,c in ipairs(DeltaSim.reminderLayout(DeltaSim.reminders.rows)) do if c.k=="hit" and (c.tip or ""):find(text,1,true) then return c end end end
function levelUp(level,late)
 if not late then mockLevel=level end
 mockEvent("PLAYER_LEVEL_UP",level)
end
function settle(n) for i=1,n or 200 do advance() end;mockDrain(200000) end
function said(text) local n=0 for _,l in ipairs(printed) do if l:find(text,1,true) then n=n+1 end end return n end
'''
def session(level,gear="{}",bags="{}",token="ROGUE",saved=None):
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    vm.execute(CLIENT,name="leveling client")
    vm.execute("worn=%s;mockBags[0]=%s"%(gear,bags))
    return vm
def picture(vm,name):
    """The card, with every text inside its box."""
    if not ui.FONTS:return
    quests.bind(vm)
    r=ui.s.reminders
    ui.draw(None,"niveau-"+name,strict=True,commands=list(ui.s.reminderLayout(r.rows).values()),dims=r.size(len(r.rows)),scale=2,dry='--draw' not in sys.argv)
GEAR="{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768,[11]=1156}"

def card():
    vm=session(22,GEAR,"{mockItem(720),mockItem(776),mockItem(1978)}")
    vm.execute('''
login()
local S=DeltaSim
local R,H=S.reminders,S.companion
taught[23]={1766,1856,8647}
spells={[1766]={"Coup de pied","Rang 2"},[1856]={"Disparition","Rang 1"},[8647]={"Exposer l’armure","Rang 1"}}
free=1
levelUp(23);settle()
assert(shown(),"no card");echo(texts())
''')
    picture(vm,"23")

WINDOW='''
SlashCmdList.DELTASIM("");mockDrain(60000)
S=DeltaSim;H=S.companion;E=S.essential;M=DeltaSimProfiles;R=S.reminders;V=S.verdict;G=S.goals;L=S.loot
function room() E.lab("talents");S.Draw();assert(not S.lastDrawError,tostring(S.lastDrawError)) end
function label(text) for _,c in ipairs(S.layout()) do if c.k=="label" and c.text:find(text,1,true) then return c end end end
'''
def window(vm,name):
    """The main window, every text inside its box."""
    if not ui.FONTS:return
    quests.bind(vm)
    ui.draw(None,"niveau-"+name,strict=True,commands=display.checked_layout(vm,name),dims=tuple(ui.s.extent()),scale=2,dry='--draw' not in sys.argv)

def road():
    vm=session(27,GEAR,"{mockItem(720)}")
    vm.execute('''
DeltaSimDB={talentString="0053-32"}
free=3
login()
'''+WINDOW+'''
room()
''')
    window(vm,"destinations")
    vm.execute('''H.choose(H.builds()[2]);room()''')
    window(vm,"voie")
    vm.execute('''H.choose(H.builds()[6]);room();echo(serialize(H.steps(H.target().talents,H.learned())~=nil))''')
    window(vm,"voie-ailleurs")

def weapons():
    vm=session(27,"{[16]=1935,[5]=2041,[10]=4768}","{mockItem(3935),mockItem(776),mockItem(1455)}")
    vm.execute('''
skills={[173]={"Dagues",135},[43]={"Épées",1},[162]={"Mains nues",40}}
login()
'''+WINDOW+'''
for id,i in pairs(DeltaSimCatalog.items) do if i.wt=="Mace" and i.hand==1 and i.ilvl==30 then mace=id end end
for _,id in ipairs({3935,776,mace}) do echo(tooltip(mockItem(id)));echo("--") end
E.navigate(1);S.Draw()
''')
    window(vm,"arme")

SIXTY='''
-- The pre-raid equipment of a known build, with one piece replaced by a weaker one.
local p=DeltaSimPresets[3]
gearT,enchT=DeltaSimProfiles.copy(p.gear),DeltaSimProfiles.copy(p.ench)
worn,enchant=gearT,enchT
'''
def sixty():
    vm=session(55,"{}","{}")
    vm.execute(SIXTY+'''
DeltaSimDB={talentString="0053-32",duration=30,durationVariation=0}
mockBags[0]={mockItem(17068),mockItem(18821),mockItem(8250),mockItem(9492),mockItem(720)}
login()
'''+WINDOW+'''
assert(H.now,"no reading at 60");echo(H.now.name,engineCalls)
for _,item in ipairs(L.bags) do local v=V.current(item);echo(item.name,v.direction,v.open,v.cause,v.ahead and serialize({V.ahead(v.ahead)}),v.ahead and v.ahead.keep);echo(tooltip(item.link)) end
E.navigate(1);S.Draw()
''')
    window(vm,"soixante")

if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith('-') and a in globals()] or ["card"]
    if len(names)==1:globals()[names[0]]()
    else:parallel.run("leveling",[(n,()) for n in names])
    print("Leveling OK")
