"""Names in the language of the game: asked once for what is drawn, drawn again once. Add --zip <archive>."""
import display,goals

def french():
    vm=goals.rogue()
    vm.execute('''
known,titles,asked,loads={},{},{},{}
C_Item={GetItemNameByID=function(id) return known[id] end,RequestLoadItemDataByID=function(id) asked[id]=(asked[id] or 0)+1 end}
local before=C_QuestLog or {}
C_QuestLog=setmetatable({GetTitleForQuestID=function(id) return titles[id] end,RequestLoadQuestByID=function(id) loads[id]=(loads[id] or 0)+1 end},{__index=before})
login();DeltaSimDB.goalsAuto=true;open()
E.navigate(2);S.Draw()
local n=0;for id,times in pairs(asked) do n=n+1;assert(times==1,id) end
assert(n>=17 and n<200,n)
local quest
for _,p in ipairs(G.places) do for _,q in ipairs(p.pieces) do for _,src in pairs(q.where) do if src[1]==5 and src[5] and not quest then quest={src=src,place=p.key,row=q} end end end end
assert(quest)
E.pickPlace(quest.place);E.all=true;S.Draw()
local id=type(quest.src[5])=="table" and quest.src[5][1] or quest.src[5]
assert(loads[id]==1 and seen("Quête « "..quest.src[3].." »"),id)
-- The client answers: one drawing, in French.
known[quest.row.item.id]="Brassards de la dernière heure";titles[id]="La dernière heure"
search();for i=1,5 do advance() end
local draws,draw=0,S.Draw;function S.Draw() draws=draws+1;return draw() end
mockEvent("ITEM_DATA_LOAD_RESULT",quest.row.item.id,true);mockEvent("QUEST_DATA_LOAD_RESULT",id,true);mockEvent("ITEM_DATA_LOAD_RESULT",999999,true)
assert(draws==0);for i=1,30 do advance() end
assert(draws==1,draws)
S.Draw=draw;assert(seen("Brassards de la dernière heure") and seen("Quête « La dernière heure »"))
assert(loads[id]==1)
-- A refusal or a secret value changes nothing.
mockEvent("ITEM_DATA_LOAD_RESULT",17068,false);issecretvalue=function(v) return v=="x" end
assert(S.names.of(17068)=="Deathbringer")
''')
    print("Names: asked once, one drawing for all the answers, quests too, English until then OK")

if __name__=="__main__":french()
