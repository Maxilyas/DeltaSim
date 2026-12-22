"""What other addons can ask: finished answers only, never a fight, never an error. Add --zip <archive>."""
import display

def answers():
    vm=display.session(first=True)
    vm.execute('''
Baganator={API={plugins={},refreshes=0}}
function Baganator.API.RegisterUpgradePlugin(label,id,fn) assert(label=="DeltaSim" and id=="deltasim");Baganator.API.plugins[id]=fn end
function Baganator.API.RequestItemButtonsRefresh() Baganator.API.refreshes=Baganator.API.refreshes+1 end
'''+display.ROGUE_LOGIN+'''
local S,A,V=DeltaSim,DeltaSimAPI,DeltaSim.verdict
local moved=0
A.OnChanged(function() moved=moved+1 end);A.OnChanged(function() error("another addon") end);A.OnChanged("no")
for i=1,20 do advance() end
local up
for _,item in ipairs(S.loot.bags) do
 local v=V.current(item)
 local face,gap,margin,unit,slot=A.GetAnswer(item.link)
 assert(face==V.answer(v) and gap==v.delta and margin==v.margin and unit=="DPS" and slot==v.slot,item.name)
 assert(A.IsUpgrade(item.link)==(face=="up") and Baganator.API.plugins.deltasim(item.link)==(face=="up"))
 up=up or face=="up"
end
assert(up)
-- An unknown piece, a wrong value or a secret one: no answer, and no fight for it.
local calls=engineCalls
for _,link in ipairs({"item:19019","","hello",12,{},function() end}) do assert(A.GetAnswer(link)==nil and A.IsUpgrade(link)==nil) end
assert(A.GetAnswer()==nil and engineCalls==calls)
local real=issecretvalue
function issecretvalue() return true end
assert(A.GetAnswer(S.loot.bags[1].link)==nil);issecretvalue=real
-- New bags: the listeners hear about it once the answers are there.
local before,refreshes=moved,Baganator.API.refreshes
mockBags[0][#mockBags[0]+1]=mockItem(13965);mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000);for i=1,5 do advance() end
assert(moved>before and Baganator.API.refreshes>refreshes and A.GetAnswer(mockItem(13965)))
-- Switched off, nothing is known.
S.auto.set(false);assert(A.GetAnswer(S.loot.bags[1].link)==nil)
''')
    low=display.session(first=True,level=27)
    low.execute(display.ROGUE_LOGIN+'''
local face,gap=DeltaSimAPI.GetAnswer(DeltaSim.loot.bags[1].link)
assert((face==nil or face=="up" or face=="same" or face=="down") and gap==nil,tostring(gap))
''')
    print("API: the answers of the tooltip, silence for the rest, listeners, Baganator OK")

if __name__=="__main__":answers()
