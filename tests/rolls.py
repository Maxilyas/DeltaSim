"""Group loot window: more fights when sixty cannot tell which slot is better. Add --zip <archive>."""
import sys
import display,quests,ui

SETUP='''
login=function(auto)
 local p=DeltaSimPresets[9]
 worn,enchant={},{}
 for k,v in pairs(p.gear) do worn[k]=v end
 for k,v in pairs(p.ench) do enchant[k]=v end
 worn[13],worn[14]=10455,11815
 enchant[16],enchant[17]=803,803
 mockBags[0]={}
 GetInventoryItemID=function(_,s) return worn[s] end
 GetInventoryItemLink=function(_,s) return worn[s] and mockItem(worn[s],enchant[s]) or nil end
 mockEvent("ADDON_LOADED","DeltaSim")
 -- In this length of fight, the two trinkets he wears are worth about the same: sixty fights cannot tell them apart.
 DeltaSimDB.talentString=p.code;DeltaSimDB.duration=115
 if auto==false then DeltaSimDB.lootAuto=false end
 mockEvent("PLAYER_ENTERING_WORLD");settle()
 S,L,A=DeltaSim,DeltaSim.loot,DeltaSim.auto
 S.seed=7919
end
-- Any of these would act for the player.
for _,name in ipairs({"RollOnLoot","ConfirmLootRoll","EquipItemByName"}) do _G[name]=function() error(name.." called by the addon") end end
function drawn()
 assert(S.rollFrame and S.rollFrame:IsShown() and not S.rollError,tostring(S.rollError))
 return read(S.rollLayout(L.active),S.rollSize[1],S.rollSize[2])
end
function has(text) return drawn():find("\\n"..text.."\\n",1,true)~=nil end
function fights(j) local r=L.rolls[j] and L.rolls[j].item and L.rolls[j].item.result;return r and r.best and not r.preview and r.n or 0 end
-- An open roll keeps its clock running: count frames instead of waiting for silence.
function frames(n) for i=1,n do advance() end end
-- Steps until the check is true. The roll clock only moves when a test moves it.
function until_(check,limit) for i=1,limit or 60000 do if check() then return i end;advance() end error("never happened",2) end
'''

def session():
    vm=quests.session(level=60)
    vm.execute(SETUP,name="roll setup")
    return vm

def picture(vm,name):
    if not ui.FONTS:return
    quests.bind(vm)
    ui.draw(None,name,strict=True,commands=list(ui.s.rollLayout(ui.s.loot.active).values()),dims=tuple(ui.s.rollSize.values()),scale=2)

def follows():
    """The answer comes under a mouse that rests on the piece: the client sends no OnEnter, and only the answer of the area changed."""
    import hover
    vm=session()
    vm.globals().mockWidth=ui.game_width
    vm.execute(hover.TIP.replace("function settle(","function page("))
    vm.execute('''
login()
mockStart(1,mockItem(13968),60)
until_(function() return L.active and not L.active.item.result.n end)
local area
for _,f in ipairs(mockFrames) do if f.kind=="Button" and f.shown and f.answer and f.answer.item and f.itemID==13968 then area=f end end
for _,k in ipairs({"GetLeft","GetRight","GetTop"}) do area[k]=function() return 100 end end
area.GetEffectiveScale=function() return 1 end
area.IsMouseOver=function() return true end
area.scripts.OnEnter(area)
local tip=DeltaSimPreviewTooltip
local function said() return table.concat(tip.lines,"\\n") end
assert(said():find("Calcul en cours",1,true),said())
until_(function() return fights(1)==60 end);frames(80)
assert(not said():find("Calcul en cours",1,true) and said():find("DPS",1,true),said())
-- The clock draws this window all the time: nothing is written again for it.
local written,add=0,tip.AddLine
tip.AddLine=function(...) written=written+1;return add(...) end
frames(200);assert(written==0,written)
''')
    print("Roll: the tooltip of the piece follows its answer under a mouse that rests, and is written once OK")

def extended():
    vm=session()
    vm.execute('''
login()
mockStart(1,mockItem(13968),60)
-- Before the first fights: no number, no gain and no loss, and what is worn is already named.
until_(function() return L.active and not L.active.item.result.n end)
assert(has("Calcul en cours") and has("La réponse arrive toute seule.") and has("Bijou 1, à la place de ton bijou") and has("Hand of Justice") and not drawn():find("DPS",1,true),drawn())
until_(function() return fights(1)==60 end)
local first=L.active.item.result
-- The first answer stays readable, nothing holds the foreground, and the button gives way.
until_(function() return A.improving(L.active.item.key) end,60)
assert(not S.busy and has("Calcul prolongé…") and not has("Affiner") and L.active.item.result==first)
''')
    picture(vm,"jet-prolonge")
    vm.execute('''
local steps={}
until_(function()
 local r=L.active.item.result
 assert(r and r.best and not r.preview and not S.busy,"the finished answer left the screen")
 steps[r.n]=true
 return not A.improving(L.active.item.key) and not A.further(r)
end)
assert(steps[60] and steps[200],serialize(steps))
local r=L.active.item.result
-- The better of the two slots, whose numbers are close.
local other=r.rows[r.best.slot==13 and 2 or 1]
assert(r.best.delta>=other.delta and r.n>=200 and has(r.n.." combats simulés") and drawn():find("\\nPerte probable, à ",1,true) and not has("Calcul prolongé…"),drawn())
-- The answer, its number, then one line for each slot: what is worn there and its own margin.
assert(has("Moins bien") and has(rounded(r.best.delta)) and has("Bijou "..(r.best.slot-12)..", à la place de ton bijou"),drawn())
for j,name in ipairs({"Chained Essence of Eranikus","Hand of Justice"}) do
 local row=r.rows[j]
 assert(drawn():find("\\nBijou "..j.."\\n"..name.."\\n"..rounded(row.delta).." ± "..rounded(row.margin):sub(2).." DPS\\n",1,true),drawn())
end
-- The same numbers as the engine for that many fights.
local _,profiles=L.plan(L.active.item)
for _,row in ipairs(r.rows) do assert(DeltaSimEngine.Run(profiles[row.index],r.n,S.seed).dps==row.dps) end
mockEnd(1);settle();assert(not S.rollFrame:IsShown() and not S.busy)
''')
    print("Roll: first answer kept, extended in the background, right slot, exact numbers OK")

def several():
    vm=session()
    vm.execute('''
login()
-- A boss drops three pieces. Each one gets a first answer, sixty fights or twenty-four clear ones, before any is extended.
mockStart(1,mockItem(13965),60);mockStart(2,mockItem(13968),60);mockStart(3,mockItem(13966),60)
local extended
local function answered(j) local v=L.rolls[j];local r=v and v.item and v.item.result;return r and r.best and not r.preview end
until_(function()
 local all=answered(1) and answered(2) and answered(3)
 for j=1,#L.rolls do if fights(j)>60 then extended=true;assert(all,"extended too early") end end
 return all and extended
end)
assert(fights(1)>60 and fights(2)<=60 and fights(3)<=60,"the roll on screen goes first")
-- The next one takes its place when the player looks at it.
local function press(tip)
 for _,c in ipairs(S.rollLayout(L.active)) do if c.k=="hit" and c.fn and c.tip==tip then c.fn();return end end
 error("no control "..tip)
end
assert(has("1 / 3"));press("Objet précédent");assert(has("3 / 3"));press("Objet suivant");assert(has("1 / 3"))
press("Objet suivant");assert(has("2 / 3"));local shown=L.active.item
until_(function() return A.improving(shown.key) or not A.further(shown.result) end,200)
until_(function() for j=1,3 do if A.further(L.rolls[j].item.result) then return false end end return true end)
-- The slot kept is the right one, or within 2 DPS of it: 1 500 other fights tell.
for j=1,3 do
 local item=L.rolls[j].item
 local plan,jobs=L.plan(item)
 local worth,worn={},DeltaSimEngine.Run(jobs[1],1500,99).dps
 for _,row in ipairs(plan.rows) do worth[row.slot]=DeltaSimEngine.Run(jobs[row.index],1500,99).dps-worn end
 assert(worth[item.result.best.slot]>math.max(worth[13],worth[14])-2,item.name)
end
mockEnd(1);mockEnd(2);mockEnd(3);settle()
''')
    print("Three rolls: first answers first, then the one on screen, then the others OK")

def together():
    vm=session()
    vm.execute('''
login();prices={}
local Q=DeltaSim.quests
offer={{id=13966},{id=13968}};QuestFrame:Show();mockEvent("QUEST_COMPLETE")
until_(function() return Q.state().status~="waiting" and Q.refining() and A.improving(Q.entries[2].item.key) or A.improving(Q.entries[1].item.key) end)
-- A roll arrives while the quest window is being extended: it has a time limit and goes first.
mockStart(1,mockItem(13965),60)
until_(function() return fights(1)>=60 end)
local before={Q.entries[1].item.result.n,Q.entries[2].item.result.n}
if A.further(L.active.item.result) then
 until_(function() return A.improving(L.active.item.key) end,60)
 until_(function() return not A.further(L.active.item.result) end)
 assert(Q.entries[1].item.result.n==before[1] and Q.entries[2].item.result.n==before[2],"the quest went on during the roll")
end
-- Then the quest finishes, with the roll still open.
until_(function() return not Q.refining() end)
assert(visibleQuest() and S.rollFrame:IsShown() and Q.entries[2].slot==Q.entries[2].item.result.best.slot)
-- Closing one does not stop the other.
S.newSeed()
until_(function() return fights(1)>=60 and Q.state().status~="waiting" end)
QuestFrame:Hide();mockEvent("QUEST_FINISHED")
until_(function() return not A.further(L.active.item.result) end)
mockEnd(1);settle()
''')
    print("Roll and quest open together: the roll first, both finish, closing one leaves the other OK")

def stopped():
    vm=session()
    vm.execute('''
login()
local function opened(id)
 mockStart(id,mockItem(13968),60)
 until_(function() return L.active and fights(1)==60 and A.improving(L.active.item.key) end)
 for i=1,20 do advance() end
end
local function quiet(what) local calls=engineCalls;frames(400);assert(engineCalls-calls<=1,what) end
opened(1);mockEnd(1);quiet("after the roll")
S.newSeed();frames(30);opened(2);L.dismiss();quiet("after the window was closed");mockEnd(2);frames(30)
S.newSeed();frames(30);opened(3);DeltaSimDB.lootPopup=true;L.togglePopup();quiet("after the popup was switched off");L.togglePopup();mockEnd(3);frames(30)
S.newSeed();frames(30);opened(4)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");local calls=engineCalls;for i=1,60 do advance() end
assert(engineCalls==calls and not S.rollFrame:IsShown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED")
until_(function() return L.active and fights(1)>60 end);mockEnd(4);settle()
-- New equipment voids the answer and starts from sixty fights again.
S.newSeed();frames(30);opened(5)
worn[14]=19120;mockEvent("PLAYER_EQUIPMENT_CHANGED",14)
until_(function() return L.active and not S.stale and L.active.item.result and L.active.item.result.rows[2].old==19120 and fights(1)>=60 end)
mockEnd(5);settle()
''')
    vm=session()
    vm.execute('''
login(false)
mockStart(1,mockItem(13968),60);until_(function() return L.active and fights(1)==60 end);frames(400)
-- Automatic comparisons are off: sixty fights, and the button asks for more.
assert(fights(1)==60 and has("Affiner") and not has("Calcul prolongé…"))
-- Cancelled, and nothing to resume it: the window does not claim that it still computes.
local done=L.active.item.result
L.active.item.result=nil;L.calculate(L.active.item,60);S.stop();S.paintRoll(L.active)
assert(L.active.item.result.interrupted and has("Calcul arrêté") and has("Comparaison interrompue.") and not has("Calcul en cours") and not has("Affiner"),drawn())
L.active.item.result=done
for _,c in ipairs(S.rollLayout(L.active)) do if c.k=="hit" and c.fn and c.tip and c.tip:find("Prolonge le calcul",1,true) then c.fn();break end end
until_(function() return fights(1)==200 end);frames(100);assert(fights(1)==200)
mockEnd(1);settle()
''')
    print("Roll ended, window closed, popup off, combat, new equipment, automatic comparisons off OK")

if __name__=="__main__":
    import parallel
    parallel.run("rolls",[(n,()) for n in ("extended","follows","several","together","stopped")])
    print("Group loot window OK")
