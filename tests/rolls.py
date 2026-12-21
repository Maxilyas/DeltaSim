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
 DeltaSimDB.talentString=p.code;DeltaSimDB.duration=90
 if auto==false then DeltaSimDB.lootAuto=false end
 mockEvent("PLAYER_ENTERING_WORLD");settle()
 S,L,A=DeltaSim,DeltaSim.loot,DeltaSim.auto
 S.seed=7919
end
-- Any of these would act for the player.
for _,name in ipairs({"RollOnLoot","ConfirmLootRoll","EquipItemByName"}) do _G[name]=function() error(name.." called by the addon") end end
function drawn()
 assert(S.rollFrame and S.rollFrame:IsShown() and not S.rollError,tostring(S.rollError))
 local t,hits={},{}
 for _,c in ipairs(S.rollLayout(L.active)) do
  assert(c.x>=0 and c.y>=0 and c.x+c.w<=S.rollSize[1]+.01 and c.y+c.h<=S.rollSize[2]+.01,c.k)
  if c.k=="label" then t[#t+1]=c.text end
 end
 return "\\n"..table.concat(t,"\\n").."\\n"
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

def extended():
    vm=session()
    vm.execute('''
login()
mockStart(1,mockItem(13968),60);until_(function() return L.active and fights(1)==60 end)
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
assert(r.best.slot==13 and r.n>=200 and has("Perte probable   ·   "..r.n.." combats") and not has("Calcul prolongé…"),drawn())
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
-- A boss drops three pieces. Each one gets a first answer before any is extended.
mockStart(1,mockItem(13968),60);mockStart(2,mockItem(13965),60);mockStart(3,mockItem(13966),60)
local extended
until_(function()
 local all=#L.rolls==3 and fights(1)>=60 and fights(2)>=60 and fights(3)>=60
 for j=1,#L.rolls do if fights(j)>60 then extended=true;assert(all,"extended too early") end end
 return all and extended
end)
assert(fights(1)>60 and fights(2)==60 and fights(3)==60,"the roll on screen goes first")
-- The next one takes its place when the player looks at it.
L.nextRoll(1);local shown=L.active.item
until_(function() return A.improving(shown.key) or not A.further(shown.result) end,200)
until_(function() for j=1,3 do if A.further(L.rolls[j].item.result) then return false end end return true end)
for j=1,3 do assert(L.rolls[j].item.result.best.slot==13,j) end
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
assert(visibleQuest() and S.rollFrame:IsShown() and Q.entries[2].slot==13)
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
for _,c in ipairs(S.rollLayout(L.active)) do if c.k=="hit" and c.fn and c.tip and c.tip:find("Prolonge le calcul",1,true) then c.fn();break end end
until_(function() return fights(1)==200 end);frames(100);assert(fights(1)==200)
mockEnd(1);settle()
''')
    print("Roll ended, window closed, popup off, combat, new equipment, automatic comparisons off OK")

if __name__=="__main__":
    import parallel
    parallel.run("rolls",[(n,()) for n in ("extended","several","together","stopped")])
    print("Group loot window OK")
