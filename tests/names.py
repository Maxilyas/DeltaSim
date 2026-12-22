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
-- Enchants, sets and random suffixes too: the work of an enchanter is a spell of the client, a kit is an item.
local D,db,cross,kit,sid,cloak=S.describe,DeltaSimCatalog
for _,e in ipairs(db.enchants) do if e.name=="Enchant Weapon - Crusader" then cross=e elseif e.product and e.name=="Light Armor Kit" then kit=e end end
assert(D.enchant(cross)=="Crusader" and D.enchant(kit)=="Light Armor Kit" and D.enchant(nil)=="Aucun")
C_Spell={GetSpellName=function(id) return id==cross.apply and "Ench. d’arme (Croisé)" or nil end}
known[kit.product]="Renfort d’armure léger"
assert(D.enchant(cross)=="Croisé" and D.enchant(kit)=="Renfort d’armure léger",D.enchant(cross))
C_Spell.GetSpellName=function() return "Enchant Weapon - Crusader" end;assert(D.enchant(cross)=="Crusader")
for id,i in pairs(db.items) do if i.suffix and (not cloak or id<cloak) then cloak,sid=id,i.suffix[1] end end
local english=S.names.of(cloak).." "..db.suffixes[sid].name
assert(S.names.suffixed(cloak,sid)==english and S.names.suffix(cloak,sid)==db.suffixes[sid].name)
known[cloak]="Cape de magistrat"
C_Item.GetItemInfo=function(link) assert(link:find("^item:"..cloak..":") and link:find(":1:"..sid.."$"),link);return "Cape de magistrat de l’aigle" end
assert(S.names.suffixed(cloak,sid)=="Cape de magistrat de l’aigle" and S.names.suffix(cloak,sid)=="de l’aigle")
C_Item.GetItemInfo=function() return "autre chose" end;assert(S.names.suffixed(cloak,sid)=="Cape de magistrat "..db.suffixes[sid].name)
assert(S.names.set(184)==db.setNames[184]);C_Item.GetItemSetInfo=function(id) return "Armure sombreforme" end;assert(S.names.set(184)=="Armure sombreforme")
-- A refusal or a secret value changes nothing.
mockEvent("ITEM_DATA_LOAD_RESULT",17068,false);issecretvalue=function(v) return v=="x" end
assert(S.names.of(17068)=="Deathbringer")
''')
    print("Names: asked once, one drawing for all the answers, quests, enchants, sets and suffixes too, English until then OK")

if __name__=="__main__":french()
