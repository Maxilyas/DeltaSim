"""The material of the windows: atlas, nine-part cuts, answers, sizes. Add --zip <archive>."""
import sys
from io import BytesIO
from pathlib import Path
import display,modules,quests,rolls,ui

def atlas():
    from PIL import Image
    vm=modules.load("ROGUE")
    names=[n for n in ui.read("DeltaSim/DeltaSim.toc").splitlines() if n.endswith(".lua")]
    assert names.index("NativeAtlas.lua")<names.index("Native.lua")<names.index("Expedition.lua")<names.index("Layout.lua")<names.index("RollView.lua")
    assert names.index("QuestView.lua")<names.index("RollView.lua")
    for name in ("native","native_stone","native_relief","native_hero"):
        f="DeltaSim/Art/"+name+".tga"
        raw=ui.archive.read(f) if ui.archive else Path(f).read_bytes()
        # The client reads uncompressed 32-bit files whose sides are powers of two.
        assert raw[2]==2 and raw[16]==32,(name,raw[2],raw[16])
        for side in Image.open(BytesIO(raw)).size:assert side&(side-1)==0 and side<=1024,(name,side)
    pieces={k:list(v.values()) for k,v in vm.globals().DeltaSimNative.items()}
    for n,(l,r,t,b,w,h) in pieces.items():
        assert 0<=l<r<=1 and 0<=t<b<=1 and abs((r-l)*1024/2-w)<.01,n
    boxes=list(pieces.items())
    for i,(n,a) in enumerate(boxes):
        for m,b in boxes[i+1:]:assert a[1]<=b[0] or b[1]<=a[0] or a[3]<=b[2] or b[3]<=a[2],(n,m)
    vm.execute('''
local F,A=DeltaSim.native,DeltaSimNative
-- A cut in nine covers its rectangle exactly, whatever the size, and never overlaps.
for _,name in ipairs({"button_red","button_dark","well","well_hot","tab","bar"}) do
 for _,size in ipairs({{300,90},{41,33},{20,18},{500,300}}) do
  local area,out=0,{}
  local ui={add=function(k,x,y,w,h,t) out[#out+1]={x,y,w,h};area=area+w*h;assert(w>0 and h>0 and x>=-1e-6 and y>=-1e-6 and x+w<=size[1]+1e-6 and y+h<=size[2]+1e-6);return t end}
  F.nine(ui,"skin4",name,0,0,size[1],size[2],{13,13},1)
  assert(math.abs(area-size[1]*size[2])<1e-4 and #out<=9,name.." "..area)
 end
end
''')
    print(len(pieces),"pieces: files for the client, places in the atlas, nine-part cuts OK")

def answers():
    vm=modules.load("ROGUE")
    vm.execute('''
local V=DeltaSim.verdict
local function is(v,face,word) local a,b=V.answer(v);assert(a==face and b==word,tostring(a).." "..tostring(b)) end
is(nil,"none","Calcul en cours");is({status="pending"},"none","Calcul en cours")
is({status="gain",delta=9,direction="gain"},"up","C’est mieux")
is({status="loss",delta=-9,direction="loss"},"down","Moins bien")
-- Never more certain than the verdict: inside the margin, or with an effect left out.
is({status="uncertain",delta=9,margin=12,direction="uncertain"},"same","Trop proche")
is({status="gain",delta=9,margin=12,samples=60,unit="DPS",direction="gain"},"same","Trop proche");is({status="gain",delta=9,unit="DPS",direction="gain"},"none","Pas de réponse")
is({status="partial",partial=true,delta=90,margin=1,direction="gain"},"same","À vérifier")
is({status="equal",delta=0,direction="equal"},"same","Pareil")
is({status="unusable"},"none","Pas de réponse");is({status="missing"},"none","Pas de réponse")
is({facts={},direction="gain"},"up","C’est mieux");is({facts={},open="mixed"},"same","Compromis")
is({facts={},open="armor"},"same","À vérifier");is({facts={},direction="gain",cause="level_item"},"none","Plus tard")
-- The gauge always holds the result and its margin.
for _,v in ipairs({{base=1000,delta=3,margin=2},{base=1000,delta=-80,margin=30},{base=0,delta=0},{delta=4}}) do
 assert(V.span(v)>=math.abs(v.delta)+(v.margin or 0) and V.span(v)>0)
end
assert(V.span({base=1000,delta=3,margin=2})==50)
''')
    print("Answers: one stone and one word, never more certain than the verdict OK")

LONG='''
-- The longest names of the catalogue.
long={}
for id,i in pairs(DeltaSimCatalog.items) do if i.name and i.kind and i.kind<13 then long[#long+1]=id end end
table.sort(long,function(a,b) local x,y=#DeltaSimCatalog.items[a].name,#DeltaSimCatalog.items[b].name;if x~=y then return x>y end;return a<b end)
'''
def drawn(name,commands,dims,seen=True):
    """seen=False: only the texts, for a picture nobody will look at. Painting the stone takes most of the time."""
    if ui.FONTS:ui.draw(None,name,strict=True,commands=[c for c in commands.values() if seen or c.k=="label"],dims=dims,scale=2)

def choices(level):
    vm=quests.drakkisath() if level==60 else quests.session()
    vm.execute("login();prices={}"+LONG)
    quests.bind(vm)
    g=vm.globals();s=g.DeltaSim
    for n in range(1,9):
        # The longest names, while the first answers arrive and once they are there.
        vm.execute("leave();local list={};for j=1,%d do list[j]={id=long[j*3-2]} end;offer=list;QuestFrame:Show();mockEvent('QUEST_COMPLETE');for i=1,12 do advance() end"%n)
        size=s.quests.size(n)
        assert size[0]<=700 and size[1]<=690,(n,size)
        for done in (False,True):
            if done:vm.execute("settle()")
            vm.execute("texts()")
            drawn("forge-%d-%d"%(level,n),s.questLayout(s.quests.entries),size,seen=done)
    # Every state of the heading, with the notes that go with it.
    vm.execute('''
local Q=DeltaSim.quests
leave();turnIn({{id=long[1]},{id=long[2]},{id=long[3]}})
local state=Q.state
for _,status in ipairs({"best","only","lead","several","trade","flat","later","none","unread","waiting"}) do
 for _,sell in ipairs({false,1}) do
  Q.state=function() return {status=status,open=2,trades=2,count=3,pick=status~="none" and not sell and 2 or nil,sell=sell or nil} end
  Q.entries[1].price=1234567;Q.entries[2].required=47
  local n=0
  for _,c in ipairs(DeltaSim.questLayout(Q.entries)) do if c.k=="hit" then n=n+1 end end
  assert(n>=4)
  headings[#headings+1]=DeltaSim.questLayout(Q.entries)
 end
end
Q.state=state
'''.replace("local state=Q.state","local state=Q.state;headings={}"))
    for j in range(1,len(g.headings)+1):drawn("forge-titre",g.headings[j],s.quests.size(3),seen=j==len(g.headings))
    print("Level",level,": one to eight rewards with the longest names, every heading OK")

def loot():
    vm=rolls.session()
    vm.execute(LONG+"login(false)")
    quests.bind(vm)
    for k,item in enumerate(("long[1]","long[2]","17068","18821","13965","8250")):
        vm.execute("mockStart(%d,mockItem(%s),40);until_(function() return L.active end,200);drawn()"%(k+1,item))
        drawn("forge-jet-%d"%k,ui.s.rollLayout(ui.s.loot.active),tuple(ui.s.rollSize.values()),seen=False)
        vm.execute("until_(function() return not S.busy end)")
        vm.execute("frames(20);drawn()")
        if ui.FONTS:rolls.picture(vm,"forge-jet-%d"%k)
        vm.execute("mockEnd(%d);frames(20)"%(k+1))
    # What the engine leaves out, an answer it refuses, a gain of more than a thousand.
    vm.execute('''
mockStart(90,mockItem(17068),40);until_(function() return L.active and fights(1)==60 end)
local real=L.active.item.result
local function plan(delta,margin,note)
 local r={rows={},notes={},n=60,dps=1061.7,slotNotes=true}
 for j,row in ipairs(real.rows) do r.rows[j]={slot=row.slot,old=row.old,index=row.index,delta=j==1 and delta or -3.4,margin=margin,dps=1061.7+delta,note=note} end
 r.best=r.rows[1]
 return r
end
cases={{plan(1234.6,112.4),"C’est mieux","+1235"},{plan(5.2,.02),"C’est mieux","+5,2","Gain probable, à 0,1 DPS près"},{plan(-0.02,3),"Trop proche"},{plan(9.4,1,"Effet spécial non chiffré"),"À vérifier","+9,4"},{plan(12.3,14.2),"Trop proche","+12"},
 {{rows={},notes={},error="Statistiques seules",code="score"},"Pas de réponse","Statistiques seules. Effets spéciaux, bonus de set et plafonds exclus."}}
function case(k) L.active.item.result=cases[k][1];local all=drawn();for j=2,4 do assert(not cases[k][j] or has(cases[k][j]),all) end;assert(not all:find("\\n[-+]?0\\n"),all) end
''')
    for k in range(1,7):
        vm.execute("case(%d)"%k)
        if ui.FONTS:rolls.picture(vm,"forge-jet-cas-%d"%k)
    print("Loot window: while computing and after, one and two slots, longest names, partial, refused and very large answers OK")

def main_window(level,part):
    """Every page with the longest names of the catalogue, in lists long enough to scroll."""
    vm=display.session(first=True,level=level)
    if part=="path":vm.globals().mockGoals=True
    if part=="path" and level<60:
        import progression
        vm.execute(progression.SETUP+"worn=%s"%progression.GEAR["ROGUE",level][0])
    vm.execute(LONG+"""
mockBags[0]={}
local seen={}
for _,id in ipairs(long) do
 local i=DeltaSimCatalog.items[id]
 if #mockBags[0]<9 and (seen[i.kind] or 0)<2 then seen[i.kind]=(seen[i.kind] or 0)+1;table.insert(mockBags[0],mockItem(id)) end
end
mockEvent("ADDON_LOADED","DeltaSim");DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0
mockEvent("PLAYER_ENTERING_WORLD")
SlashCmdList.DELTASIM("");for i=1,8 do advance() end
E,G=DeltaSim.essential,DeltaSim.goals
""")
    g=vm.globals();s=g.DeltaSim
    painted=set()
    def picture(name):
        # One picture of each page to look at. The others only check that every text fits.
        display.checked_layout(vm,name)
        if ui.FONTS:ui.draw(None,name,strict=True,commands=list(s.layout().values()),dims=tuple(s.extent()),scale=2,dry=name in painted)
        painted.add(name)
    if part=="own":
        picture("fenetre-%d-calcul"%level)
        vm.execute("mockDrain(60000)")
        n=vm.eval("#DeltaSim.essentialModel().items")
        assert n>=7,n
        for i in range(1,n+1):
            vm.execute("DeltaSim.essentialModel().items[%d].open();for i=1,40 do advance() end;if DeltaSim.wheel then DeltaSim.wheel(%d) end"%(i,-1 if i%2 else 1))
            picture("fenetre-%d-liste"%level)
        for i in range(1,5):
            vm.execute("E.navigate(4);E.settings=%d"%i)
            picture("fenetre-%d-reglages-%d"%(level,i))
        print("Level",level,": every piece of a long list, four settings pages, longest names, scrolling OK")
        return
    # The search goes on behind the pages: its first frames, then whatever it knows after a while.
    vm.execute("for i=1,3000 do if not advance() then break end end;E.navigate(2);DeltaSim.Draw()")
    picture("fenetre-%d-recherche"%level)
    vm.execute("for i=1,%d do if not advance() then break end end"%(1500 if level==60 else 20000))
    assert vm.eval("#G.shown")>3
    # The longest names of the places and pieces this character can meet.
    vm.execute("""
for _,p in ipairs(G.places) do for _,row in ipairs(p.rows) do local i=DeltaSimCatalog.items[long[(row.item.id%40)+1]];row.item.name=i.name end end
""")
    for j in range(1,vm.eval("#G.shown")+1):
        vm.execute("E.place=G.shown[%d].key;E.all=nil"%j);picture("fenetre-%d-lieu"%level)
        vm.execute("E.all=true;E.first=%d"%(1+j%2*4));picture("fenetre-%d-pieces"%level)
    for slot in (1,8,11,13,16,17,18):
        vm.execute("E.enter(1);E.pickSlot(%d);for i=1,30 do advance() end"%slot)
        for k in range(1,min(3,vm.eval("#DeltaSim.essentialModel().chart.options"))+1):
            vm.execute("DeltaSim.essentialModel().chart.options[%d].open()"%k);picture("fenetre-%d-emplacement"%level)
    print("Level",level,": places, their pieces and seven slots with the longest names OK")

if __name__=="__main__":
    import parallel
    parallel.run("forge",[("atlas",()),("answers",()),("choices",(27,)),("choices",(60,)),("main_window",(27,"own")),("main_window",(27,"path")),("main_window",(60,"own")),("main_window",(60,"path")),("loot",())])
    print("Sanctuary windows OK")
