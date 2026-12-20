-- Client fixtures shared with the offline renderer.
local function item(id,ench,suffix)
 return "item:"..id..":"..(ench or 0)..":0:0:0:0:"..(suffix or 0)
end
mockItem=item
mockBags={[0]={item(17068),item(280212),item(278488,1508),item(19289),item(18821),item(12590,1900),item(278260),item(15603,0,-12718),item(12217),item(9999999)}}
mockRolls={}
mockTime=1000
function GetTime()return mockTime end
C_Container={
 GetContainerNumSlots=function(bag)return #(mockBags[bag] or {}) end,
 GetContainerItemLink=function(bag,slot)return mockBags[bag][slot] end
}
function GetLootRollItemLink(id)return mockRolls[id] and mockRolls[id].link end
function GetLootRollTimeLeft(id)
 local roll=mockRolls[id]
 if roll then return math.max(0,1000*(roll.ends-mockTime)) end
end
function mockStart(id,link,duration)
 mockRolls[id]={link=link,ends=mockTime+duration}
 mockEvent("START_LOOT_ROLL",id,duration*1000)
end
function mockEnd(id)
 mockRolls[id]=nil
 mockEvent("CANCEL_LOOT_ROLL",id)
end
function mockStep()
 for i=1,12 do advance() end
end
function mockFinish()
 local n=0
 while RogueSim.busy do n=n+1;assert(n<16000);advance() end
 assert(not RogueSim.rollError and not RogueSim.lastDrawError,RogueSim.rollError or RogueSim.lastDrawError)
end
