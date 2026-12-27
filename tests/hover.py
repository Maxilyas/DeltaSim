"""The tooltips, as they are drawn: DeltaSim/Hover.lua. Every line in its width, numbers one under the other, nothing said twice, and
the same block under a piece of the bags and in every window. --draw writes the pictures in apercus/."""
import re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/"tools"))
import advice,ingame,parallel,ui

# The tooltip of the client, with a width that follows its lines, and the areas of the windows.
TIP=r"""
mockBrief=true
local create=CreateFrame
local function tip()
 local t={lines={}}
 function t:ClearLines() self.lines,self.id,self.spell={} end
 function t:SetOwner(b) self.owner=b end
 function t:IsOwned(b) return self.owner==b end
 function t:GetOwner() return self.owner end
 function t:Show() self.shown=true end
 function t:Hide() self.shown=false end
 function t:IsShown() return self.shown end
 function t:SetScale() end
 function t:ClearAllPoints() end
 function t:SetPoint() end
 function t:SetScript() end
 function t:GetHeight() return 200 end
 function t:GetWidth() local w=0;for _,l in ipairs(self.lines) do w=math.max(w,mockWidth(l)) end;return w+20 end
 local function item(self,id) local i=DeltaSimCatalog.items[id];self.id=id;self.lines={i and i.name or "Item","Soulbound","Durability 50 / 50"} end
 function t:SetItemByID(id) item(self,id) end
 function t:SetHyperlink(link) item(self,tonumber(link:match("item:(%d+)"))) end
 function t:SetInventoryItem(_,slot) if DeltaSim.live.gear[slot] then item(self,DeltaSim.live.gear[slot]) end end
 function t:SetSpellByID(id) self.spell=id;self.lines={"Spell "..id,"Rank 1"} end
 function t:SetText(s) self.lines={s} end
 function t:NumLines() return #self.lines end
 function t:AddLine(s,_,_,_,wrap) self.lines[#self.lines+1]=s end
 return t
end
GameTooltip=tip()
function UIParent:GetEffectiveScale() return 1 end
function CreateFrame(kind,name,...) if kind~="GameTooltip" then return create(kind,name,...) end local t=tip();if name then _G[name]=t end;return t end
function areas()
 local out={}
 for _,f in ipairs(mockFrames) do if f.shown and f.kind=="Button" and f.tip and f.w and f.home==DeltaSim.frame then out[#out+1]=f end end
 return out
end
-- What appears when the mouse is over an area: up to three tooltips.
function over(f)
 for _,k in ipairs({"GetLeft","GetRight","GetTop","GetEffectiveScale"}) do f[k]=function() return k=="GetEffectiveScale" and 1 or 100 end end
 local all={GameTooltip,DeltaSimPreviewTooltip or false,DeltaSimWornTooltip or false}
 for _,t in ipairs(all) do if t then t.shown=false end end
 f.scripts.OnEnter(f)
 local out={}
 for _,t in ipairs({GameTooltip,DeltaSimPreviewTooltip or false,DeltaSimWornTooltip or false}) do if t and t.shown and #t.lines>0 then out[#out+1]=t end end
 f.scripts.OnLeave(f)
 return out
end
function settle(code) loadstring("S,E,W=DeltaSim,DeltaSim.essential,DeltaSim.workshop;"..code)();DeltaSim.Draw();mockDrain(400000);DeltaSim.Draw();assert(not DeltaSim.lastDrawError,DeltaSim.lastDrawError) end
function words(l) return (l:gsub("|T.-|t"," "):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\194\160"," "):gsub("%s+"," "):gsub("^ ",""):gsub(" $","")) end
function bagged(item,shift,room) local v=DeltaSim.verdict.current(item);local a,_,w=DeltaSim.verdict.lines(item,v,shift,nil,room);return a,w end
"""
def rogue(lang):
    vm=ingame.session();g=vm.globals();g.mockWidth=ui.game_width
    vm.execute('function GetLocale() return "%s" end;'%lang+TIP+ingame.LOGIN+"""
local read,link=GetInventoryItemID,GetInventoryItemLink
GetInventoryItemID=function(u,k) if k==3 then return 8250 end;return read(u,k) end
GetInventoryItemLink=function(u,k) if k==3 then return mockItem(8250) end;return link(u,k) end
mockBags[0]={mockItem(279474),mockItem(10455),mockItem(DeltaSimPresets[3].gear[3]),mockItem(18821),mockItem(12590)}
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000);SlashCmdList.DELTASIM("contexte raid");mockDrain(200000)
if not DeltaSim.frame or not DeltaSim.frame:IsShown() then SlashCmdList.DELTASIM("") end;mockDrain(60000)""")
    return vm
GEAR="1=279887,2=5002,3=9890,5=279881,6=13117,7=9896,8=12982,9=9886,10=9888,11=1156,12=12044,13=2820,15=9872,16=12992"
def paladin(lang):
    advice.SETUP=TIP+advice.SETUP
    vm=advice.session('PALADIN','retribution',42,'Alliance',GEAR,lang='fr' if lang=='frFR' else 'en')
    vm.globals().mockWidth=ui.game_width
    vm.execute("""DeltaSimDB.lootAuto=true;mockBags[0]={mockItem(8348),mockItem(870),mockItem(7721)}
mockEvent('PLAYER_REGEN_ENABLED');mockEvent('BAG_UPDATE_DELAYED');mockDrain(60000);DeltaSim.beta.set(true);mockDrain(90000)""")
    return vm
WHO={"rogue":rogue,"paladin":paladin}
PAGES={"rogue":(("equipment","E.navigate(1)"),("slot","E.pickSlot(16)"),("fight","E.navigate(3)"),("goals","E.navigate(2)"),("pieces","E.navigate(5);E.lab('pieces',3)"),
  ("prep","E.lab('prep')"),("sets","W.rooms.sets.view='best';S.planner.run();mockDrain(400000);E.lab('sets')"),("target","E.lab('target')"),("place","W.rooms.target.where=true"),("builds","W.enter('talents');W.rooms.talents.show('models')")),
 "paladin":(("equipment","E.navigate(1)"),("slot","E.pickSlot(16)"),("goals","E.navigate(2)"),("pieces","E.navigate(5);E.lab('pieces',16)"),("talents","E.lab('talents')"))}

def block(lines,width,what):
    """The rules that make a tooltip easy to read, on the lines of DeltaSim alone."""
    said=set();answers=0;amount=None
    table=any(w in l for l in lines for w in ("To kill","Pour tuer"))
    for line in lines:
        parts=list(ui.spans(line,"#FFFFFF"));wide=ui.game_width(line)
        text="".join(q for q,_ in parts if not isinstance(q,ui.Inline)).replace("\xa0"," ")
        assert wide<=width+1.5,(what,"wider than its tooltip",wide,width,text)
        assert "→" not in text and "\u2026\u2026" not in text and "  ·  " not in text,(what,text)
        rule=[q for q,_ in parts if isinstance(q,ui.Inline) and q.h==1 and "native" in q.path]
        gauge=[q for q,_ in parts if isinstance(q,ui.Inline) and q.h in (10,16) and "native" in q.path]
        if rule:assert not text.strip() and abs(wide-width)<=1.5,(what,"a rule goes from side to side",wide,width);said=set();answers+=1;amount=None;continue
        if gauge:assert not text.strip() and abs(wide-width)<=2,(what,"a gauge goes from side to side",wide,width);amount=last;continue
        assert text.strip(),(what,"an empty line")
        # The number of the answer is not written again under it, unless a table weighs what pulls each way.
        assert table or not amount or not text.startswith(amount),(what,"the answer again",text)
        last=next((q.replace("\xa0"," ") for q,_ in reversed(parts) if not isinstance(q,ui.Inline) and q[:1] in "+-" and q.strip()),None)
        # A sentence comes once in its part. The numbers of two slots can be the same.
        assert text not in said,(what,"said twice",text);said.add(text)
    return answers
def walk(who,lang="enUS",draw=()):
    vm=WHO[who](lang);seen=drawn=0;rows=[]
    # Under a piece of the bags, alone and with Shift, then with the longer lines of the game above.
    for item in vm.eval("DeltaSim.loot.bags").values():
        for shift in (False,True):
            for room in (None,260,380):
                lines,width=vm.eval("bagged")(item,shift,room);lines=list(lines.values())
                assert room is None or width>=room,(item.name,width,room)
                block(lines,width,(who,item.name,shift,room));seen+=1
                if shift:continue
                assert len(lines)<=9,(item.name,lines)
        # The windows say the same words, in the same colours.
        whole=list(vm.eval("bagged")(item,True,None)[0].values())
        same=list(vm.eval("function(i) return DeltaSim.verdict.block({item=i,verdict=DeltaSim.verdict.current(i)},nil,nil) end")(item).values())
        assert whole==same,(item.name,whole,same)
        assert len(whole)<=24,(item.name,len(whole))
    for name,code in PAGES[who]:
        vm.execute("settle(%r)"%code);kinds=set();told=0
        for area in vm.eval("areas()").values():
            tips=list(vm.eval("over")(area).values())
            for t in tips:
                if area.answer is None and not t.id and not t.spell:continue
                lines=[l for l in t.lines.values()]
                at=next((i for i,l in enumerate(lines) if ":1:" in l and "native.tga" in l and l.startswith("|T")),None)
                if at is None:continue
                block(lines[at:],t.GetWidth(t)-20,(who,name,area.tip.split("\n")[0]));told+=1
                # Once the item of the game is shown, the text of DeltaSim starts with its mark, or is what a click does.
                first=re.sub(r"\|T[^|]*spacer[^|]*\|t$","",lines[at+1]);assert "mark.tga" in first or first.rstrip("|r")[-1:] in ".…" or len(lines[at+1:])>1,(who,name,first)
            kind=(area.answer is not None,area.itemID is not None,area.spellID is not None,area.inventory is not None)
            if name in draw and tips and kind not in kinds and area.answer is not None:
                kinds.add(kind);rows.append([picture(vm,t) for t in tips])
        assert told or name in ("place","fight","goals"),(who,name,"no tooltip")
        seen+=told
    if rows:
        lines=[[]]
        for r in rows:
            if sum(t.width for t in lines[-1]+r)>2300:lines.append([])
            lines[-1]+=r
        ingame.sheet("infobulles-%s-%s"%(who,lang[:2]),lines)
    print("%s, %s: %d tooltips, each line in its width, rules and gauges from side to side, nothing twice, the same block in the bags and in the windows OK"%(who,lang,seen))
def picture(vm,t):
    lines=list(t.lines.values());q=vm.eval("function(id) local i=id and DeltaSimCatalog.items[id];return i and i.q end")(t.id)
    head,*rest=[x for l in lines for x in l.split("\n")]
    return ui.tooltip(head,ingame.QUALITY[q] if q is not None else "#FFD21A" if t.spell else "#FFFFFF",[],rest)

def widens():
    """The game writes longer lines than ours: once on the screen, the rule and the gauge take the whole width, once, and Shift keeps it."""
    vm=ingame.session();g=vm.globals();g.mockWidth=ui.game_width
    vm.execute(ingame.LOGIN+"""
DeltaSimDB.duration=15;later={};C_Timer={After=function(delay,fn) later[#later+1]=fn end}
function frame() local now=later;later={};for _,fn in ipairs(now) do fn() end end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local tip,asked=GameTooltip,0
local long=string.rep("Chance quand vous touchez ",3)
function tip:GetWidth() asked=asked+1;local w=mockWidth(long);for i=3,#self.lines do w=math.max(w,mockWidth(self.lines[i].text)) end;return w+20 end
frame()
tip:hover(mockItem(17068));local before=mockWidth(tip.lines[3].text);frame()
local wide=mockWidth(tip.lines[3].text)
assert(before<wide and math.abs(wide-(mockWidth(long)-1))<=1.5 and math.abs(mockWidth(tip.lines[5].text)-wide)<=2,before.." "..wide)
for i=1,5 do DeltaSim.auto.refresh();frame() end;assert(mockWidth(tip.lines[3].text)==wide and tip:GetWidth()==mockWidth(long)+20,"it grows")
-- The client empties its tooltip five times a second and fills it again: the same width at once, and the same lines.
local whole=tip:body()
for i=1,5 do tip:hover(mockItem(17068));assert(mockWidth(tip.lines[3].text)==wide,"it shrinks before the next image");frame();assert(mockWidth(tip.lines[3].text)==wide) end
assert(tip:body()==whole)
-- Shift, then the hand that leaves it, between two of them.
function IsShiftKeyDown() return true end;tip:hover(mockItem(17068));assert(#tip.lines>8)
function IsShiftKeyDown() return false end;tip:hover(mockItem(17068));assert(tip:body()==whole)
function IsShiftKeyDown() return true end;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1);assert(mockWidth(tip.lines[3].text)>=wide)
function IsShiftKeyDown() return false end;mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0);assert(mockWidth(tip.lines[3].text)==wide)
-- A link of the chat keeps sixteen units for its cross.
function tip:GetPadding() return 16,0 end;tip:hover(mockItem(8250));frame();assert(mockWidth(tip.lines[3].text)<=mockWidth(long)-16)
tip.GetPadding=nil;tip:hover(mockItem(17068))
-- Another piece before the image is drawn, a tooltip that closes, a width that the client keeps to itself: nothing is written.
tip:hover(mockItem(8250));tip:hover(mockItem(18821));frame();assert(not DeltaSim.auto.lastTipError)
tip:hover(mockItem(8250));tip:Hide();frame()
local secret={};function issecretvalue(v) return v==secret end;function tip:GetWidth() return secret end
tip:hover(mockItem(17068));before=mockWidth(tip.lines[3].text);frame();assert(mockWidth(tip.lines[3].text)==before and not DeltaSim.auto.lastTipError)
""")
    vm.execute(r"""
-- What a piece changes is known before its fights: the same columns, and no color inside another one, which the client reads wrong.
local early=DeltaSim.verdict.block({row={status="pending",warnings={},reasons={},label="Calcul en cours"},
 why=function() return {"|cffff6666-16 dégâts des sorts|r   |cff00ff00+21 dégâts d’Ombre|r","Une phrase."} end},"x")
local both
for _,line in ipairs(early) do mockWritten(line);both=both or line:find("-16",1,true) and line:find("+21",1,true) end
assert(both and early[#early]:find("Une phrase.",1,true) and not early[#early]:find("+21",1,true),table.concat(early,"\n"))
""")
    print("A tooltip wider than ours: the rule and the gauge follow it once, and it never grows OK")

if __name__=="__main__":
    draw=next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--draw=")),["equipment","slot","goals","pieces","prep","sets","target","talents","builds"] if "--draw" in sys.argv else ())
    parallel.run("hover",[("walk",(who,lang,draw)) for who in WHO for lang in ("enUS","frFR")]+[("widens",())])
