-- What the client really answers to DeltaSim, in one text that a player can copy. No test of this project runs inside the game, and a page
-- that stays empty does not say why: this does (docs/DIAGNOSTIC.md).
-- Nobody is named in it. Of a text only the length is told, of a creature its number; neither the character, nor his realm, nor his group.
-- His last fights go with it, as the logbook writes them: one text to send, one gesture (K.letter).
-- Nothing is read before the player opens the page (Réglages, « Un souci ? ») or types /dsim diagnostic, but a few events that are counted.
local S=DeltaSim
local C,M=DeltaSimCharacter,DeltaSimProfiles
local K={}
S.checkup=K
K.PLACE="https://github.com/Maxilyas/DeltaSim/issues"
local min=math.min
local function hidden(v) return issecretvalue and issecretvalue(v) or false end
-- A value without what it says of somebody.
local function short(v)
 if hidden(v) then return "hidden" end
 local t=type(v)
 if t=="number" then return v%1==0 and ("%.0f"):format(v) or ("%.2f"):format(v) end
 if t=="boolean" then return v and "yes" or "no" end
 if t=="string" then return "text"..#v end
 if t=="table" then local n=0;for _ in pairs(v) do n=n+1 end;return "list"..n end
 return t
end
local function told(ok,...)
 if not ok then return "refused" end
 local out={}
 for i=1,min(5,select("#",...)) do out[i]=short((select(i,...))) end
 return #out>0 and table.concat(out,",") or "nothing"
end
-- What a function of the client answers now: "absent", "refused", or the shape of its values.
local function find(path)
 local f=_G
 for word in path:gmatch("[^%.]+") do f=type(f)=="table" and f[word] or nil end
 return f
end
local function ask(path,...)
 local f=find(path)
 return type(f)=="function" and told(pcall(f,...)) or "absent"
end
K.short,K.ask=short,ask

-- ---- what is heard: nobody has seen these events arrive yet. How many, and the shape of the first one.
local heard,shape,blocked={},{},{}
local ears=CreateFrame("Frame")
K.events={"PLAYER_SWING","DAMAGE_METER_RESET","ENCOUNTER_END","UNIT_PET","LEARNED_SPELL_IN_SKILL_LINE","QUEST_DETAIL","QUEST_COMPLETE","START_LOOT_ROLL","INSPECT_READY","ADDON_ACTION_BLOCKED","ADDON_ACTION_FORBIDDEN"}
for _,e in ipairs(K.events) do pcall(ears.RegisterEvent,ears,e) end
pcall(function() ears:RegisterUnitEvent("UNIT_SPELLCAST_SUCCEEDED","player","pet") end)
ears:SetScript("OnEvent",function(_,e,...)
 -- What the client refused to an addon, by the name of the function: only when it was this one.
 if e:find("^ADDON_ACTION") then
  local who,what=...
  if who=="DeltaSim" and type(what)=="string" then blocked[what]=(blocked[what] or 0)+1 end
  return
 end
 heard[e]=(heard[e] or 0)+1
 shape[e]=shape[e] or told(true,...)
end)

-- ---- the parts of the text
-- The words of an error can carry a value: neither the player, nor his realm, nor his guild, nor who is with him, nor a number of somebody.
local function nameless(text)
 for _,q in ipairs({{UnitName,"player"},{GetRealmName},{GetGuildInfo,"player"},{UnitName,"pet"},{UnitName,"target"},{UnitName,"party1"},{UnitName,"party2"},{UnitName,"party3"},{UnitName,"party4"}}) do
  local ok,v=pcall(q[1] or function() end,q[2])
  if ok and not hidden(v) and type(v)=="string" and #v>2 then text=text:gsub((v:gsub("%p","%%%0")),"*") end
 end
 return (text:gsub("%a+%-%d+%-%x[%x%-]*","*"))
end
local function errors()
 local out={}
 for _,part in ipairs({{"Widgets",S.lastDrawError},{"Auto",S.auto.lastError},{"Tooltip",S.auto.lastTipError},{"Guess",S.auto.lastGuessError},{"Bags",S.bags.lastError},{"Goals",S.goals.error},{"Bench",S.bench.error},{"Beta",S.beta.lastError},{"Worth",S.worth.lastError},
  {"Outfit",S.planner.lastError},{"Fight",S.fight.lastError},{"Logbook",S.logbook.lastError},{"Companion",S.companion.lastError},{"Reminders",S.reminders.error or S.reminderError},{"Tracker",S.tracker.lastError or S.trackerError},
  {"Dock",S.dockError},{"GearScore",S.gearscore.lastError},{"Inspect",S.inspect.lastError},{"History",S.history.lastError},{"Quests",S.questError},{"RollView",S.rollError},{"Signs",S.signs.lastError},{"Auction",S.auction.lastError},{"Wardrobe",S.wardrobe.lastError},{"Checkup",K.lastError}}) do
  if part[2] then out[#out+1]={part[1],tostring(part[2])} end
 end
 return out
end
K.errors=errors
-- The functions of the client that the addon asks, all of them (tests/client_api.py keeps this list whole).
K.names=[[C_AddOnProfiler.GetAddOnMetric C_AddOns.GetAddOnInfo C_AddOns.GetNumAddOns C_AddOns.IsAddOnLoaded C_AuctionHouse.HasFullBrowseResults
C_AuctionHouse.IsThrottledMessageSystemReady C_AuctionHouse.RequestMoreBrowseResults C_CVar.GetCVarBool C_ClassTalents.GetActiveConfigID
C_ClassTalents.HasUnspentTalentPoints C_Container.ContainerIDToInventoryID C_Container.GetContainerItemID C_Container.GetContainerItemInfo
C_Container.GetContainerItemLink C_Container.GetContainerNumSlots C_DamageMeter.GetAvailableCombatSessions C_DamageMeter.GetCombatSessionFromID
C_DamageMeter.GetCombatSessionSourceFromID C_DamageMeter.IsDamageMeterAvailable C_EquipmentSet.GetEquipmentSetIDs C_EquipmentSet.GetEquipmentSetInfo
C_EquipmentSet.GetIgnoredSlots C_EquipmentSet.GetItemIDs C_EquipmentSet.GetItemLocations C_EventUtils.IsEventValid C_Item.GetItemIconByID
C_Item.GetItemInfo C_Item.GetItemInfoInstant C_Item.GetItemLinkByGUID C_Item.GetItemNameByID C_Item.GetItemQualityColor C_Item.GetItemSetInfo
C_Item.GetItemUniquenessByID C_Item.IsItemDataCachedByID C_Item.RequestLoadItemDataByID C_Map.GetAreaInfo C_PaperDollInfo.GetTemporaryEnchantmentInfo
C_PetInfo.GetPetTrainingPoints C_PlayerInfo.CanUseItem C_QuestLog.GetQuestTagInfo C_QuestLog.GetTitleForQuestID C_QuestLog.IsOnQuest
C_QuestLog.RequestLoadQuestByID C_QuestLog.ShouldShowQuestRewards C_Reputation.GetFactionDataByID C_SkillInfo.GetSkillLineInfoByID
C_SpecializationInfo.GetActiveSpecGroup C_SpecializationInfo.GetCombatConfigIDForSpecGroup C_SpecializationInfo.GetTalentInfo C_Spell.GetSpellName
C_Spell.GetSpellSubtext C_Spell.GetSpellTexture C_SpellBook.GetCurrentLevelSpells C_SpellBook.IsSpellKnown C_Timer.After C_TooltipInfo.GetHyperlink
C_TooltipInfo.GetInventoryItem C_TradeSkillUI.GetRecipeSchematic C_Traits.GetConfigIDBySystemID C_Traits.GetConfigIDByTreeID C_Traits.GetConfigInfo
C_Traits.GetDefinitionInfo C_Traits.GetEntryInfo C_Traits.GetNodeInfo C_Traits.GetTreeNodes C_UnitAuras.GetAuraDataByIndex
C_UnitAuras.GetBuffDataByIndex C_UnitAuras.GetPlayerAuraBySpellID CanDualWield CanInspect CreateFrame GetAchievementInfo GetActiveLootRollIDs
GetAddOnMemoryUsage GetArmorPenetration GetAverageItemLevel GetBindingFromClick GetCategoryNumAchievements GetCombatRatingBonus GetCritChance
GetCritChanceFromStat GetCursorInfo GetCursorPosition GetExpertise GetHitModifier GetInventoryItemID GetInventoryItemLink GetLocale GetLootRollItemLink
GetLootRollTimeLeft GetLootSlotLink GetMeleeHaste GetMoney GetNumGroupMembers GetNumLootItems GetNumQuestChoices GetNumQuestRewards
GetOffhandHitModifier GetProfessionInfo GetProfessions GetQuestID GetQuestItemInfo GetQuestItemInfoLootType GetQuestItemLink GetQuestLogItemLink
GetRangedCritChance GetRangedHitModifier GetShapeshiftFormID GetSpellBonusDamage GetSpellBonusHealing GetSpellCritChance GetSpellHitModifier
GetSpellInfo GetStatistic GetStatisticsCategoryList GetSubZoneText GetTime GetUIPanel HandleModifiedItemClick InCombatLockdown InRepairMode IsInGroup
IsInInstance IsInRaid IsModifiedClick IsModifierKeyDown IsShiftKeyDown IsSpellKnown SetItemButtonCount UnitAffectingCombat UnitAttackPower
UnitAttackSpeed UnitCanAttack UnitCastingInfo UnitChannelInfo UnitClass UnitClassification UnitCreatureType UnitDamage UnitExists UnitFactionGroup
UnitGUID UnitIsDeadOrGhost UnitIsPlayer UnitLevel UnitName UnitPlayerControlled UnitPower UnitPowerMax UnitRace UnitRangedAttackPower UnitRangedDamage
UnitStat UnitTokenFromGUID]]
-- Other addons that draw on the same windows, or give prices.
local others={"Auctionator","Baganator","Bagnon","AdiBags","BetterBags","ArkInventory","ElvUI","Pawn","Zygor","RestedXP","Questie","Leatrix_Plus","DejaCharacterStats","Details","WeakAuras","OPie","ConsolePort"}
-- Each number: its name, how DeltaSim finds it in a profile, the function of the client and which value answers, or "sum" for a power that comes
-- in three parts, what he is, what helps him, what weakens him. Then what is a rounding between the two, false for a number that the client gives in two parts.
local faces={{"agi",function(p) return p.agility end,"UnitStat",2,1,"player",2},{"str",function(p) return p.strength end,"UnitStat",2,1,"player",1},
 {"int",function(p) return p.intellect end,"UnitStat",2,1,"player",4},{"spi",function(p) return p.spirit end,"UnitStat",2,1,"player",5},
 {"ap",function(p) return p.ap end,"UnitAttackPower","sum",2,"player"},{"rap",function(p) return S.class.key=="HUNTER" and p.rap or nil end,"UnitRangedAttackPower","sum",2,"player"},
 {"crit",function(p) return p.crit end,"GetCritChance",1,.3},{"spellcrit",function(p) return p.spellCrit end,"GetSpellCritChance",1,.3,6},
 {"sp",function(p) return p.sp and p.sp+(p.shadow or 0) end,"GetSpellBonusDamage",1,1,6},{"hit",function(p) return p.hit end,"GetHitModifier",1,false},
 {"mana",function(p) return p.mana end,"UnitPowerMax",1,15,"player",0},{"pace",function(p) return p.mh and p.mh.speed/(p.hasteMult or 1) end,"UnitAttackSpeed",1,.02,"player"}}
local function face(q)
 local f=find(q[3])
 if type(f)~="function" then return end
 local got,index={pcall(f,q[6],q[7])},q[4]
 local v=got[1] and got[index=="sum" and 2 or index+1]
 for j=3,index=="sum" and got[1] and 4 or 0 do if not hidden(v) and not hidden(got[j]) and type(v)=="number" and type(got[j])=="number" then v=v+got[j] end end
 return v,true
end
-- The character that DeltaSim builds from his level, his people and his pieces, beside the one of the client. Help on him explains a gap.
-- Before level 60 at the level that he has, whatever his role: who heals or holds has no fight there, and his sheet would be one of level 60.
local function sheet(out)
 local b=S.sheet and M.copy(S.sheet) or nil
 if b and S.live and (S.live.level or 60)<60 then b.at=S.live.level end
 local ok,p=pcall(M.build,b,DeltaSimDB)
 if not b or not ok or type(p)~="table" then return end
 for _,q in ipairs(faces) do
  local own,v,there=q[2](p),face(q)
  if own and there and q[1]~="pace" then out[#out+1]=q[1]..":"..short(own).."/"..short(v) end
 end
end
-- The numbers of the client as a fight begins (Review.lua), then how far they are from those of the same fight played again. What he gives himself,
-- a seal, a cry, a stance, stays a gap: the screen says nothing of it.
function K.gauge()
 local out={}
 for _,q in ipairs(faces) do
  local v=face(q)
  if not hidden(v) and type(v)=="number" then out[q[1]]=math.floor(v*100+.5)/100 end
 end
 return next(out) and out or nil
end
local function gap(r)
 if not r.gauge or not r.snapshot or not r.snapshot.sheet then return "" end
 local ok,p=pcall(M.build,r.snapshot.sheet,{duration=r.duration,target=r.snapshot.target,rates={}})
 if not ok or not p or p.error then return ", gap unknown" end
 local out={}
 for _,q in ipairs(faces) do
  local own,v=q[2](p),r.gauge[q[1]]
  if own and v and q[5] and math.abs(v-own)>=q[5] then out[#out+1]=q[1]..":"..(v>own and "+" or "")..(q[5]<1 and ("%.2f"):format(v-own) or ("%.0f"):format(v-own)) end
 end
 return ", gap "..(#out>0 and table.concat(out," ") or "none")
end
-- The heaviest armor of his class asks for a level, and so does each piece: one that he could wear today, nil before level 40.
local function plate()
 local kind=({WARRIOR=4,PALADIN=4,HUNTER=3,SHAMAN=3})[S.class.key or ""]
 local level,least=S.live and S.live.level or 60,nil
 if not kind or level<40 then return end
 for id,heavy in pairs(DeltaSimHeavyArmor) do if heavy==kind and (DeltaSimLevels[id] or 99)<=level and (not least or id<least) then least=id end end
 return least
end
K.weighing={}
-- The whole text, on one line: "name=value; name=value".
function K.text()
 local out={}
 local function add(name,value) if value~=nil and value~="" then out[#out+1]=name.."="..(tostring(value):gsub("[;\n\r]",",")) end end
 local live,state,class=S.live or {},S.state or {},S.class or {}
 local version,build,_,face=(GetBuildInfo or function() end)()
 add("addon",S.auto.build);add("client",tostring(version).."."..tostring(build).." ("..tostring(face)..")");add("language",GetLocale().."/"..S.language.key)
 add("class",(class.key or "?").." "..tostring(live.level).." "..tostring(live.race))
 add("role",(S.roles.now and S.roles.now.key or "-")..", engine "..(S.engine or "-")..", beta "..(S.beta.on() and "on" or S.beta.possible() and "off" or "none")..(S.ep and ", points" or ""))
 add("outfits",S.wardrobe.told())
 -- What was read of him.
 local gear,late={},0
 for _,slot in ipairs(M.slots) do if live.gear and live.gear[slot] then gear[#gear+1]=slot..":"..live.gear[slot] end end
 for _ in pairs(live.pendingLinks or {}) do late=late+1 end
 add("gear",table.concat(gear," ")..(late>0 and " waiting "..late or ""))
 add("talents",C.TalentString(live.talents or {}).." ("..M.points(live.talents or {})..(live.unreadable and ", unreadable" or live.fallback and ", supposed" or "")..(C.bought and C.bought~=M.points(live.talents or {}) and ", bought "..C.bought or "")..", free "..tostring(C.unspent())..")")
 add("skills",S.facts.skills())
 local known,all,missing,never=S.beta.ranks()
 add("ranks",known.."/"..all..(#missing>0 and " missing "..table.concat(missing," ",1,min(12,#missing)) or "")..(#never>0 and " never "..table.concat(never," ",1,min(12,#never)) or ""))
 if class.ammo then local mine=C.Shots();add("shots",short(mine.ammo)..","..short(mine.bag)..","..short(mine.quiver)) end
 if class.key=="HUNTER" or class.key=="WARLOCK" then
  add("pet",ask("UnitGUID","pet")..", family "..ask("UnitCreatureFamily","pet")..", speed "..ask("UnitAttackSpeed","pet")..", read "..tostring(S.mana and S.mana.beside and S.mana.beside() or "-"))
 end
 local seen=S.present.read()
 add("auras",seen and ("help "..seen.help..", drunk "..seen.drunk..(seen.hidden and ", some hidden" or "")..(#seen.spells>0 and ", spells "..table.concat(seen.spells," ",1,min(24,#seen.spells)) or "")) or "none read")
 add("oils",told(pcall(C.TemporaryEnchants)))
 local numbers={};sheet(numbers);add("sheet",table.concat(numbers," "))
 local heavy=plate()
 add("wear",ask("C_PlayerInfo.CanUseItem",live.gear and live.gear[16] or 2092)..(heavy and ", heaviest "..ask("C_PlayerInfo.CanUseItem",heavy) or ""))
 -- The meter, then what the last fight left.
 add("meter",ask("C_DamageMeter.IsDamageMeterAvailable")..(S.review.off() and " off" or "")..", sessions "..ask("C_DamageMeter.GetAvailableCombatSessions"))
 local last
 for _,r in ipairs(state.reviews or {}) do if r.source and not last then last=r end end
 add("fights",#(state.reviews or {})..", log "..(S.logbook.on() and "on" or "off").." "..S.logbook.count())
 if last then
  local spells,casts,blows=0,0,last.swings or {}
  for _ in pairs(last.spells or {}) do spells=spells+1 end
  for _,n in pairs(last.casts or {}) do casts=casts+n end
  add("last",("%.0f "..(last.heals and "hps" or "dps")..", %.0f s, %d sources, %d casts, blows %s/%s/%s%s%s"):format(last.dps or 0,last.duration or 0,spells,casts,short(blows[0]),short(blows[1]),short(blows[2]),(last.pet and ", pet" or "")..(last.busy and (", acting %.0f s"):format(last.busy)..(last.petBusy and (" and %.0f"):format(last.petBusy) or "") or "")..(last.carried and (", carried %d+%d+%s"):format(last.carried[1],last.carried[2],tostring(last.carried[3] or "?"))..(last.off and ", off "..(last.off[1] and table.concat(last.off,"/") or "nothing") or "") or last.snapshot and ", carried unknown" or ""),last.model and (", estimate %.0f"):format(last.model) or "")..(last.left and (", mana %.0f%%"):format(100*last.left) or "")..(last.over and (", over %.0f"):format(last.over) or "")..(last.healed and (", healed %s over %.0f"):format(last.healed[1] and ("%.0f"):format(last.healed[1]) or "none",last.healed[2] or 0) or "")..gap(last))
 end
 local events={}
 for e,n in pairs(heard) do events[#events+1]=e.." "..n.."("..shape[e]..")" end
 table.sort(events);add("heard",table.concat(events,", "))
 -- What this client does not have.
 local absent={}
 for name in K.names:gmatch("%S+") do if type(find(name))~="function" then absent[#absent+1]=name end end
 for _,e in ipairs(K.events) do if C_EventUtils and C_EventUtils.IsEventValid and not C_EventUtils.IsEventValid(e) then absent[#absent+1]=e end end
 add("absent",table.concat(absent," "))
 -- Numbers and time.
 local worth=S.worth()
 add("dps",worth and ("%.1f ± %.1f, %d fights"):format(worth.dps,worth.margin or 0,worth.n or 0))
 -- The client weighs every addon at once, a tenth of a second with many of them, on the account of the one that asks. The time it took is
 -- told beside the longest images, and this text asks for it once in ten minutes.
 if UpdateAddOnMemoryUsage and GetTime()>=(K.weighed or 0) then
  local start=debugprofilestop and debugprofilestop() or 0
  K.weighed=GetTime()+600;pcall(UpdateAddOnMemoryUsage)
  K.weighing[#K.weighing+1]=("%.0f"):format((debugprofilestop and debugprofilestop() or 0)-start)
 end
 local ok,memory=pcall(GetAddOnMemoryUsage or function() end,"DeltaSim")
 add("memory",ok and type(memory)=="number" and ("%.1f MB, weighed in %s ms"):format(memory/1024,table.concat(K.weighing,"+")) or nil)
 local metrics={}
 if C_AddOnProfiler and C_AddOnProfiler.GetAddOnMetric and Enum.AddOnProfilerMetric then
  for _,word in ipairs({"RecentAverageTime","SessionAverageTime","PeakTime","CountTimeOver10Ms","CountTimeOver50Ms","CountTimeOver100Ms"}) do
   local kind=Enum.AddOnProfilerMetric[word]
   if kind then metrics[#metrics+1]=word..":"..told(pcall(C_AddOnProfiler.GetAddOnMetric,"DeltaSim",kind)) end
  end
 end
 add("time",table.concat(metrics," "))
 add("work",S.auto.done.."/"..S.auto.total..", goals "..(S.goals.ready and "ready" or S.goals.awake and "searching" or "asleep"))
 -- The letters and the screen: whether the texts are measured with the font of the client.
 local wide,high=0,0
 if GetPhysicalScreenSize then wide,high=GetPhysicalScreenSize() end
 add("screen",short(wide).."x"..short(high)..", scale "..short(UIParent and UIParent.GetEffectiveScale and UIParent:GetEffectiveScale() or 0)..", window "..short(S.ownScale())..(S.dock and S.dock.active() and ", beside the character" or ""))
 add("font",tostring(STANDARD_TEXT_FONT):match("([^\\/]+)$")..", "..(S.native.measured() and "measured" or "guessed"))
 local near={}
 local loaded=C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
 for _,name in ipairs(others) do if loaded and select(2,pcall(loaded,name))==true then near[#near+1]=name end end
 add("beside",table.concat(near," "));add("bags",S.bags.told())
 -- What went wrong. A path says nothing of the player once the folder of the game is taken away.
 local names={};for what,n in pairs(blocked) do names[#names+1]=what.." "..n end
 table.sort(names);add("blocked",table.concat(names,", "))
 for _,one in ipairs(errors()) do add("error "..one[1],nameless((one[2]:gsub("[^%s\"']*AddOns[\\/]+DeltaSim[\\/]+",""))):sub(1,300)) end
 return "DeltaSim-diag-1; "..table.concat(out,"; ")
end

-- ---- the same in words: what the player can do something about
-- {key, good, ...}: good is true, false, or nil when nobody can tell yet. What follows fills the sentence.
function K.marks()
 local live=S.live or {}
 local list={}
 local function mark(key,good,...) list[#list+1]={text=S.text("check."..key..(good==nil and ".wait" or good and ".good" or ".bad"),...),good=good} end
 local n,late=0,0
 for _ in pairs(live.gear or {}) do n=n+1 end
 for _ in pairs(live.pendingLinks or {}) do late=late+1 end
 if late>0 then mark("gear",false,late) else mark("gear",true,n) end
 local points=M.points(live.talents or {})
 if (live.level or 0)>=10 then mark("talents",not live.unreadable and not live.fallback and (points>0 or live.bare==true),points) end
 local known,all=S.beta.ranks()
 mark("ranks",known>0,known,all)
 local meter=find("C_DamageMeter.IsDamageMeterAvailable")
 local ok,has=pcall(meter or function() end)
 if ok and not hidden(has) and has==true and S.review.off() then mark("meterOff",false,S.review.off()) else mark("meter",ok and not hidden(has) and has==true) end
 mark("blows",(heard.PLAYER_SWING or heard.UNIT_SPELLCAST_SUCCEEDED) and true or nil)
 local wrong=#errors()
 if wrong>0 then mark("errors",false,wrong) else mark("errors",true) end
 return list
end
-- What he copies: all of it, then his last fights as the logbook writes them. Each half reads alone, and stays when the other breaks.
function K.letter()
 local ok,fights=pcall(S.logbook.recent)
 if not ok then S.logbook.lastError,fights=fights,"" end
 local fine,text=pcall(K.text)
 K.lastError=not fine and text or nil
 if not fine then text="DeltaSim-diag-1; addon="..S.auto.build.."; error Checkup="..nameless(tostring(text)):gsub("[;\n\r]",","):sub(1,300) end
 return fights~="" and text.."; "..fights or text
end
local kept,renew
function K.draw(ui,x,y,w,h)
 local F,T=S.native,S.text
 F.text(ui,x,y,w,30,T("check.title"),F.gold,18)
 y=y+36
 local marks=K.marks()
 F.well(ui,x,y,w,14+#marks*24)
 for j,q in ipairs(marks) do
  local at=y+7+(j-1)*24
  F.text(ui,x+16,at,24,24,q.good and "+" or q.good==false and "!" or "?",q.good and "5FC46B" or q.good==false and "FF8A7A" or F.dim,15,"CENTER")
  F.text(ui,x+44,at,w-60,24,F.fit(q.text,13,w-64),q.good==false and F.ink or F.dim,13)
 end
 y=y+26+#marks*24
 -- A window that is drawn again and again does not ask the client again each time.
 if not kept or GetTime()>=renew then kept,renew=K.letter(),GetTime()+5 end
 F.text(ui,x,y,w,20,T("check.copy"),F.ink,14)
 F.input(ui,x,y+24,w-166,34,"exportCheckup",kept,function() end)
 F.button(ui,x+w-158,y+24,158,34,T("check.select"),function() S.select("exportCheckup") end,"red",nil,14)
 F.text(ui,x,y+72,w,20,T("check.paste"),F.ink,14)
 F.input(ui,x,y+96,w,32,"exportPlace",K.PLACE,function() end)
 F.text(ui,x,y+140,w,72,F.lay(T("check.private"),12,w-4,4),F.dim,12,nil,4)
end
