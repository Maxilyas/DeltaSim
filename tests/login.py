"""What a player finds again when he comes back: a client that gives his talents a moment late, a saved file cut short, and a
calculation that breaks in the background. Add --zip <archive>, or the names of functions to run."""
import sys
import display

FLAGS='mockSimple,mockGoals,mockTour,mockSavedAsIs=true,true,true,true;'
WORLD='''
for _,b in ipairs(DeltaSimPresets) do if b.gear and not preset and (not want or not b.role or b.role==want) then preset=b end end
preset=preset or DeltaSimPresets[1]
local worn,sealed=preset.gear,preset.ench or {}
function GetInventoryItemID(unit,slot) return worn[slot] end
function GetInventoryItemLink(unit,slot) if worn[slot] then return mockItem(worn[slot],sealed[slot]) end end
full=DeltaSimCharacter.ParseTalentString(preset.code);taken=full
local nodes,byNode={},{}
for j,t in ipairs(DeltaSimData.talentTrees) do for i,v in ipairs(t.talents) do nodes[#nodes+1]=j*100+i;byNode[j*100+i]=v end end
C_ClassTalents={GetActiveConfigID=function() return taken and 501 or nil end}
C_Traits={GetConfigInfo=function(id) return {treeIDs={900}} end,GetTreeNodes=function() return nodes end,
 GetNodeInfo=function(id,n) local r=taken and taken[byNode[n].key] or 0;return {activeRank=r,ranksPurchased=r,activeEntry={entryID=n}} end,
 GetEntryInfo=function(_,e) return {definitionID=byNode[e].def} end,GetDefinitionInfo=function() return {} end}
C_SpecializationInfo=nil;GetTalentInfo=nil
'''
def session(token,want=None,saved=None):
    vm=display.session(token,first=True,saved=saved,level=60)
    vm.globals().want=want;vm.execute(FLAGS);vm.execute(WORLD)
    return vm
START='mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");'
OPEN=START+'mockDrain(60000);SlashCmdList.DELTASIM("");mockDrain(60000);S,M=DeltaSim,DeltaSimProfiles;'
LEAVE='mockEvent("PLAYER_LOGOUT");return serialize(DeltaSimDB)'

def late(token,want):
    """The talents are not there yet when the character enters the world, or they read as empty: he stays who he was, with the piece that he tries."""
    vm=session(token,want)
    vm.execute(OPEN+'''assert(S.roles.now.key==want,S.roles.now.key)
for id,i in pairs(DeltaSimCatalog.items) do if i.kind==1 and i.ilvl>50 and id~=S.sheet.gear[1] and M.canEquip(S.sheet.gear,1,id) and (not tried or id<tried) then tried=id end end
assert(M.equip(S.sheet,1,tried));S.changed()''')
    saved,tried=vm.execute(LEAVE),vm.eval('tried')
    for what in ('nil','{}'):
        vm=session(token,want,saved);vm.globals().tried=tried
        vm.execute('taken='+what+';'+START+'''for i=1,40 do advance() end;S=DeltaSim
local function same(when) assert(S.roles.now.key==want and S.sheet.gear[1]==tried and DeltaSimCharacter.TalentString(S.sheet.talents)==DeltaSimCharacter.TalentString(full),when..": "..S.roles.now.key.." "..tostring(S.sheet.gear[1])) end
same("at the login");taken=full;mockEvent("TRAIT_CONFIG_LIST_UPDATED");for i=1,40 do advance() end;same("once they are there")
-- Other talents are still heard, from the first event.
taken={};for k,v in pairs(DeltaSimData.talentTrees[1].talents) do if v.row==0 then taken[v.key]=v.max end end
mockEvent("TRAIT_CONFIG_UPDATED",501);for i=1,40 do advance() end;assert(next(taken) and DeltaSimCharacter.TalentString(S.sheet.talents)==DeltaSimCharacter.TalentString(taken))''')
    print('%s %s: talents a moment late or empty at the login, the same role and the same piece on trial OK'%(token,want))

def damaged(*ways):
    """A saved file cut short or edited by hand: the window opens, every command answers, and what is whole is kept."""
    vm=session('ROGUE');vm.execute(OPEN+'local c=M.copy(S.sheet);c.name="Ma tenue";S.state.saved={c};S.insights.toggle(8250)')
    good=vm.execute(LEAVE)
    for dmg in ways:
        vm=session('ROGUE',None,good)
        wish=dmg.startswith('wishes')
        vm.execute('''local key=next(DeltaSimDB.characters);C=DeltaSimDB.characters[key];C.'''+dmg if not dmg.startswith('db.') else 'DeltaSimDB.'+dmg[3:])
        vm.execute(OPEN+'''assert(S.frame:IsShown() and S.live and S.sheet.gear[5]==preset.gear[5] and not S.lastDrawError and #S.checkup.errors()==0,S.lastDrawError)
for _,word in ipairs({"reset","auto","auto","perf","tenues","objectifs"}) do SlashCmdList.DELTASIM(word);mockDrain(60000) end
assert(S.results or not S.profile().error,S.profile().error);local e=S.checkup.errors()[1];assert(not e,e and e[1]..": "..tostring(e[2]));'''+('' if wish else 'assert(S.insights.has(8250));')+'''for _,b in ipairs(S.state.saved) do assert(b.gear and b.name) end''')
        if not dmg.startswith('saved'):vm.execute('assert(#S.state.saved==1 and S.state.saved[1].name=="Ma tenue")')
        if 'Vieille' in dmg:vm.execute('assert(#S.state.saved==1 and S.state.saved[1].name=="Vieille" and next(S.state.saved[1].ench)==nil and S.state.saved[1].talents==nil and S.state.saved[1].gear[5]==2041)')
        again=vm.execute(LEAVE);vm=session('ROGUE',None,again);vm.execute(OPEN+'assert(S.frame:IsShown() and #S.checkup.errors()==0)')
    print('A damaged file: '+', '.join(ways)+': the window opens, every command answers, the rest is kept OK')

def broken():
    """An error of the background work is told once, by its name, and stops; the next change starts it again."""
    vm=session('ROGUE');vm.execute(OPEN+'''
S.frame:Hide()
local build,calls=M.build,0
M.build=function() calls=calls+1;error("broken on purpose") end
S.version=(S.version or 0)+1;S.stale=true;pcall(S.worth.wake)
for i=1,400 do advance() end
assert(calls<=6,calls.." calls in 400 frames")
local named;for _,e in ipairs(S.checkup.errors()) do if e[1]=="Worth" and e[2]:find("broken on purpose") then named=true end end;assert(named,"the diagnostic names it")
M.build=build;S.changed();S.worth.wake();mockDrain(60000);assert(S.worth().dps>0)''')
    print('A background calculation that breaks: told once, stopped, then started again OK')

if __name__=='__main__':
    import parallel
    names=[a for a in sys.argv[1:] if a in ('late','damaged','broken')] or ['late','damaged','broken']
    WAYS=('sheet={}','sheet=3','sheet.gear=nil','sheet.stones=nil','sheet.talents=nil','sheet.poisons="x"','imported={}','imported.gear=nil','imported.talents=nil','saved={{},7,{gear={[5]=2041},name="Vieille"}}','saved="x"','talentString={}',
     'ideal=7','ideal={7,"y",{}}','goal={7}','kills={7,x="y",z={Boss="n",Autre=2}}','wishes=7','lootMemo=7','outfits=7','goals="x"','db.customContext={x=7}','db.rates=7','goal=7','kills="x"')
    parallel.run('login',[(n,args) for n in names for args in ([('DRUID','bear'),('PALADIN','holy'),('SHAMAN','elemental'),('WARRIOR','arms')] if n=='late' else [WAYS[i:i+3] for i in range(0,len(WAYS),3)] if n=='damaged' else [()])])
