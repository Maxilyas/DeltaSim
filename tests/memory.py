"""What DeltaSim keeps in memory, and what each common gesture leaves behind it: point at a piece, open the window, change page, change a
piece, a complete DPS. The sum of the two is what the client shows between two passes of its collector. The fights are counted
apart: these limits are those of the rest. The clock of the client is counted too, so that a slow machine gives the same numbers.
Add --zip <archive>, --table to print without judging, or the characters to play: ROGUE, PALADIN42."""
import sys
from lupa.lua51 import LuaRuntime
import modules,ui

# Megabytes: a tenth above what was measured for what is kept, a fifth for what each gesture leaves.
LIMITS={
 'ROGUE':{'kept at the login':13.2,'twenty pieces under the mouse':.4,'a minute on one piece':1.5,'open the window':.43,'the five pages':1.45,'change a piece':25.4,'a complete DPS':25.6,'kept at the end':17.6},
 'PALADIN42':{'kept at the login':15.5,'twenty pieces under the mouse':.4,'a minute on one piece':1.4,'open the window':.4,'the five pages':.85,'change a piece':44,'a complete DPS':44,'kept at the end':25.3},
}
CLIENT=r'''
S,M,E=DeltaSim,DeltaSimProfiles,DeltaSim.essential
local count=collectgarbage
-- A tenth of a millisecond at each look at the clock.
do local t=0;os.clock=function() t=t+.0001;return t end;debugprofilestop=function() t=t+.0001;return t*1000 end end
function print() end
-- What the engines leave, without what the screen does while they rest.
local engines=0
do
 local Engine=DeltaSimEngine
 local run=Engine.Run
 function Engine.Run(p,n,seed,step,chunk,acc)
  local at
  local function out(f) return f and function(...) engines=engines+count("count")-at;local a=f(...);at=count("count");return a end end
  local yield=p.yieldFrame
  p.yieldFrame,step=out(yield),out(step)
  at=count("count")
  local r=run(p,n,seed,step,chunk,acc)
  engines=engines+count("count")-at
  p.yieldFrame=yield
  return r
 end
end
-- The client writes a tooltip in the same lines each time.
do
 local pool={}
 for i=1,120 do local z={};function z:GetText() return self.text end;function z:SetText(x) self.text=x end;pool[i]=z end
 function GameTooltip:AddLine(text) self.n=self.n+1;pool[self.n].text=text end
 function GameTooltip:NumLines() return self.n end
 GameTooltip.lines=pool;GameTooltip.data={};GameTooltip.info={getterName="GetBagItem",getterArgs={0,1}}
 function GameTooltip:hover(link)
  self.shown,self.n,self.link=true,0,link;self:AddLine("Native item");self:AddLine("Other addon")
  self.data.id,self.data.hyperlink=DeltaSimCharacter.LinkParts(link),link
  mockItemTooltip(self,self.data)
 end
end
-- The character: a build of the addon at level 60, a few pieces from quests below.
local low=UnitLevel("player")<60
local worn=low and {gear={[16]=13042,[1]=3836,[3]=4835,[5]=2870,[7]=4831,[8]=8160,[11]=2933},ench={},code="--05233011201301351"} or M.copy(DeltaSimPresets[3])
local links={}
function GetInventoryItemID(_,slot) return worn.gear[slot] end
function GetInventoryItemLink(_,slot) local id=worn.gear[slot];if id then links[id]=links[id] or mockItem(id,worn.ench[slot]);return links[id] end end
GetTalentInfo,C_Traits,C_SpecializationInfo=nil,nil,nil
C_SkillInfo={GetSkillLineInfoByID=function(id) local n=5*UnitLevel("player");return {name="line "..id,rank=n,maxRank=n,modifier=0} end}
do
 local C=DeltaSimCharacter
 local read=C.Read
 function C.Talents() return C.ParseTalentString(worn.code) end
 function C.Read(settings) local p=read(settings);p.talents,p.sources.talents=C.Talents(),"code";return p end
end
-- Sixteen pieces in the bags, taken at even steps in the catalogue.
local ids={}
for id,i in pairs(DeltaSimCatalog.items) do
 local need=DeltaSimLevels[id] or 60
 if i.phase==1 and not i.suffix and i.kind<=14 and (low and need<=UnitLevel("player") and need>=UnitLevel("player")-15 or not low and need>=50) then ids[#ids+1]=id end
end
table.sort(ids)
local bag={}
for i=1,16 do bag[i]=mockItem(ids[math.floor((i-1)*#ids/16)+1]) end
mockBags={[0]=bag}
local function drain() for i=1,400000 do if not advance() then return end;mockTime=mockTime+.017 end error("never idle") end
local function kept() count();count();return (count("count")-base)/1024 end
results={}
local function measure(name,fn)
 count();count();count("stop")
 local at,played=count("count"),engines
 fn()
 results[#results+1]={name,(count("count")-at-(engines-played))/1024,(engines-played)/1024}
 count("restart")
 assert(not S.lastDrawError and not S.auto.lastError,S.lastDrawError or S.auto.lastError)
end
local function command() SlashCmdList.DELTASIM("");drain() end
local function change(j)
 for i=j,#bag do
  local v=S.loot.parse(bag[i])
  if #v.slots==1 and v.slots[1]<16 and v.id~=worn.gear[v.slots[1]] then
   worn.gear[v.slots[1]],worn.ench[v.slots[1]]=v.id,nil
   mockEvent("PLAYER_EQUIPMENT_CHANGED",v.slots[1]);drain()
   return
  end
 end
end
mockEvent("ADDON_LOADED","DeltaSim")
-- Short fights: what surrounds them is the same.
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
mockEvent("PLAYER_ENTERING_WORLD");drain()
assert(#S.loot.bags==16)
results[1]={"kept at the login",kept(),0}
local function point() for i=1,20 do GameTooltip:hover(bag[i%16+1]);for j=1,12 do advance();mockTime=mockTime+.017 end;GameTooltip:Hide() end;drain() end
-- The client fills a tooltip again five times a second under a mouse that rests.
local function linger() for i=1,300 do GameTooltip:hover(bag[2]);for j=1,4 do advance();mockTime=mockTime+.05 end end;GameTooltip:Hide();drain() end
local function tour() for page=5,1,-1 do E.navigate(page);S.Draw();drain() end end
-- Everything is drawn before it counts: a window is built once, a piece under the mouse and the last page ask for fights of their own the
-- first time.
command();tour();tour();command();point()
measure("twenty pieces under the mouse",point)
measure("a minute on one piece",linger)
measure("open the window",command)
measure("the five pages",tour)
measure("change a piece",function() change(4) end)
if S.engine then measure("a complete DPS",function() S.newSeed();S.simulate(false,true);drain() end) end
results[#results+1]={"kept at the end",kept(),0}
'''
def play(who):
    token=who.rstrip('0123456789');level=int(who[len(token):] or 60)
    vm=modules.load(token)
    vm.globals().UnitLevel=vm.eval('function() return %d end'%level)
    vm.globals().mockSavedAsIs=vm.globals().mockSimple=vm.globals().mockGoals=True
    # What the mock client takes by itself.
    bare=LuaRuntime();bare.execute(ui.read('tests/mock.lua'))
    vm.globals().base=bare.eval('collectgarbage() and collectgarbage("count")')
    vm.execute(CLIENT,name='memory')
    return [(r[1],r[2],r[3]) for r in vm.globals().results.values()]
if __name__=='__main__':
    judged='--table' not in sys.argv
    for who in [a for a in sys.argv[1:] if a in LIMITS] or LIMITS:
        over=[]
        for name,mine,fights in play(who):
            limit=LIMITS[who].get(name)
            print('%-10s %-32s %7.2f MB%s%s'%(who,name,mine,', at most %g'%limit if limit else '',', and %.1f for the fights'%fights if fights>=.05 else ''),flush=True)
            if judged and (not limit or mine>limit):over.append(name)
        assert not over,'%s: more memory than before for: %s'%(who,', '.join(over))
    print('Memory kept and left by the common gestures OK')
