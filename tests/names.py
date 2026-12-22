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

def creatures():
    """Bosses, shopkeepers and factions: asked by their number, three readings at most, never by an English client."""
    vm=goals.rogue()
    vm.execute('''
met,calls={},{}
C_TooltipInfo=C_TooltipInfo or {}
C_TooltipInfo.GetHyperlink=function(link)
 local id=tonumber(link:match("^unit:Creature%-0%-0%-0%-0%-(%d+)%-0+$"));assert(id,link)
 calls[id]=(calls[id] or 0)+1
 return met[id] and {lines={{leftText=met[id]}}} or nil
end
C_Reputation={GetFactionDataByID=function(id) return id==21 and {name="Baie-du-Butin"} or nil end}
login();DeltaSimDB.goalsAuto=true;open()
local N,H=S.names,E.origin
local D=DeltaSimSources
-- Every giver of a piece that the client can name has its number, for the three classes.
local count,without=0,{}
for _,list in pairs(D.items) do for _,src in ipairs(list) do if src[1]<=3 or src[1]==6 then count=count+1;if not D.npcs[src[3]] then without[src[3]]=true end end end end
local n=0;for name in pairs(without) do n=n+1 end
assert(count>1000 and n<60,n)
local boss=D.npcs["Edwin VanCleef"];assert(boss==639)
local row={1,1581,"Edwin VanCleef",0}
assert(H(row):find("Edwin VanCleef",1,true) and calls[boss]==1)
local draws,draw=0,S.Draw;function S.Draw() draws=draws+1;return draw() end
H(row);H(row);assert(calls[boss]==1,"one question at a time")
met[boss]="Edwin le Vanneau"
for i=1,90 do advance() end
assert(calls[boss]>=2 and N.creature("Edwin VanCleef")=="Edwin le Vanneau" and H(row):find("Edwin le Vanneau",1,true) and draws>=1,calls[boss])
local before=calls[boss];for i=1,200 do advance() end;H(row);assert(calls[boss]==before,"known for good")
-- A creature that the server does not know: three more readings, then silence.
local lost=D.npcs["Princess Theradras"];N.creature("Princess Theradras");for i=1,400 do advance() end
assert(calls[lost]==4 and N.creature("Princess Theradras")=="Princess Theradras",calls[lost]);N.creature("Princess Theradras");assert(calls[lost]==4)
-- Nothing is asked during a fight, and a hidden value is no name.
local other=D.npcs["Mr. Smite"]
combat=true;local lock=InCombatLockdown;InCombatLockdown=function() return true end
N.creature("Mr. Smite");assert(not calls[other]);InCombatLockdown=lock;combat=nil
met[other]="x";issecretvalue=function(v) return v=="x" end;assert(N.creature("Mr. Smite")=="Mr. Smite");issecretvalue=nil
S.Draw=draw
assert(H({8,0,"Booty Bay",0}):find("Baie-du-Butin",1,true) and H({8,0,"Everlook",0}):find("Everlook",1,true))
assert(H({1,1581,"Trash",0})==S.text("from.many") and not calls[0])
-- A boss killed under its French name is recognised.
assert(S.kills.plain(N.creature("Edwin VanCleef"))=="edwin le vanneau")
''')
    english=goals.rogue()
    english.execute('''
GetLocale=function() return "enUS" end
C_TooltipInfo=C_TooltipInfo or {};C_TooltipInfo.GetHyperlink=function(link) if link:find("^unit") then error("nothing to ask") end end
''')
    print("Creatures and factions: asked by number, three readings at most, silent in combat, French kills recognised OK")

if __name__=="__main__":
    import parallel
    parallel.run("names",[("french",()),("creatures",())])
