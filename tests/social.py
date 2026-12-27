"""Three things around the numbers: the outfit of another player, one sentence for the chat, the way of the character.
What the client refuses stays refused, nothing is sent, no name is kept without a click, no old number is trusted.
Add --zip <archive>, or the names of functions to run."""
import sys
import display,goals,progression,ui,workshop

# ---- the world around the player. Other units, what the client says of them and how it says no.
OTHER='''
units,requests,cleared,loads={},{},0,{}
hidden={} -- values that the client hides from addons
function issecretvalue(v) return v~=nil and hidden[v]==true or false end
local guid,name,class,level=UnitGUID,UnitName,UnitClass,UnitLevel
local function mine(u) return u==nil or u=="player" end
function UnitGUID(u) if mine(u) then return guid() end return units[u] and units[u].guid end
function UnitExists(u) return mine(u) or units[u]~=nil end
function UnitIsPlayer(u) return mine(u) or units[u]~=nil and not units[u].npc end
function UnitClass(u) if mine(u) then return class(u) end if units[u] then return units[u].class,units[u].token end end
function UnitName(u) if mine(u) then return name(u) end return units[u] and units[u].name end
function UnitLevel(u) if mine(u) then return level(u) end return units[u] and units[u].level or 0 end
function UnitCanAttack(a,u) return units[u] and units[u].enemy or false end
function UnitTokenFromGUID(id) for u,o in pairs(units) do if o.guid==id then return u end end end
function CanInspect(u) return units[u]~=nil and not units[u].far and not units[u].enemy and not units[u].refused end
function CheckInteractDistance(u,k) assert(k==1,"the distance of an inspection");return units[u]~=nil and not units[u].far end
function ClearInspectPlayer() cleared=cleared+1 end
function NotifyInspect(u) assert(not mockCombat,"asked in combat");requests[#requests+1]=u end
local id,link=GetInventoryItemID,GetInventoryItemLink
function GetInventoryItemID(u,s) if mine(u) then return id(u,s) end return units[u] and units[u].gear[s] end
function GetInventoryItemLink(u,s)
 if mine(u) then return link(u,s) end
 local o=units[u]
 if o and o.gear[s] and not (o.late and o.late[s]) then return mockItem(o.gear[s],o.ench[s],o.suffix[s]) end
end
C_Item=C_Item or {}
C_Item.RequestLoadItemDataByID=function(id) loads[#loads+1]=id end
local people=1
function someone(o)
 people=people+1
 o.guid,o.level,o.class,o.token=o.guid or "Player-1-000"..people,o.level or 60,o.class or DeltaSim.text("class."..DeltaSim.class.key),o.token or DeltaSim.class.key
 o.gear,o.ench,o.suffix=o.gear or {},o.ench or {},o.suffix or {}
 return o
end
function target(o) units.target=o;mockEvent("PLAYER_TARGET_CHANGED") end
function frames(n) for i=1,n do advance() end end
-- The strip under the list: what it says, and whether its button is there.
function strip(text,button)
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 local words,found={},false
 for _,c in ipairs(S.layout()) do if c.k=="label" then words[#words+1]=c.text;if c.text=="Lire sa tenue" or c.text=="Relire" then found=true end end end
 local all=table.concat(words,"\\n")
 assert(all:find(text,1,true),text.." is not in\\n"..all)
 assert(found==(button or false),text..(found and ": a button too many" or ": no button"))
end
function room() SlashCmdList.DELTASIM("");mockDrain(60000);W,B,P=S.workshop,S.bench,S.planner;Z=W.rooms.sets;K=S.inspect;H=S.share;E.lab("sets");S.Draw();settle() end
function read(o) target(o);press(S.texts["other.read"]);mockEvent("INSPECT_READY",o.guid);frames(3);settle();S.Draw() end
'''
KAELIS='''
local gear,ench=M.copy(gearT),{[16]=1900}
gear[16],gear[3],gear[13],gear[5],gear[15],gear[8]=17068,15058,11815,15056,272414,226831
kaelis=someone({name="Kaelis",gear=gear,ench=ench})
'''
def session(length=15,saved=None):
    vm=workshop.rogue(length,saved)
    vm.execute(OTHER+"login()"+KAELIS,name="others")
    return vm

# ---- the outfit of another player
def same_class():
    """A click, one question to the client, one outfit in the list, and the numbers of the engine."""
    vm=session()
    vm.execute('''
room()
local real=serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})
strip("Cible un joueur de ta classe, à côté de toi")
target(kaelis);strip("Kaelis, Voleur de niveau 60",true);strip("Vois ce que sa tenue donnerait sur toi.",true)
assert(#requests==0,"a target alone asks nothing")
press("Lire sa tenue");assert(#requests==1 and requests[1]=="target");strip("Lecture de sa tenue")
-- The answer for somebody else, for a tooltip addon for instance, is not ours.
frames(20);mockEvent("INSPECT_READY","Player-1-9999");frames(20);assert(#K.seen==0 and K.wait)
mockEvent("INSPECT_READY",kaelis.guid);frames(3);settle();S.Draw()
assert(#K.seen==1 and not K.wait and cleared==1 and #requests==1 and not K.lastError,K.lastError)
strip("Sa tenue est dans la liste.",true)
local row=Z.picked
assert(row.name=="La tenue de Kaelis" and row.seen==K.seen[1] and row.outfit.ench[16]==1900 and not row.outfit.talents and not row.talents)
assert(seen("La tenue de Kaelis") and seen("tes talents"))
-- What the engine says of these fights: my talents, my race, my preparation, his pieces.
local function mine(b,o) b.gear,b.ench,b.suffix=M.copy(o.gear),M.copy(o.ench),M.copy(o.suffix);return M.build(b,DeltaSimDB) end
local X=DeltaSimEngine
local function check(v,z)
 local one,two=X.Run(M.build(W.real(),DeltaSimDB),v.n,S.seed),X.Run(z,v.n,S.seed)
 local delta,margin=S.pairedDiff(one.samples,two.samples,v.n)
 assert(math.abs(delta-v.delta)<1e-9 and math.abs(margin-v.margin)<1e-9,delta.." "..v.delta)
end
local his=mine(W.real(),kaelis);assert(his.race==S.live.race and S.same(his.talents,M.build(W.real(),DeltaSimDB).talents))
assert(row.value.n==200);check(row.value,his)
assert(#row.parts==6 and #row.diff==6)
for _,q in ipairs(row.parts) do
 assert(q.value and q.value.n>=B.firm and not q.error,q.slot)
 local b=W.real();b.gear[q.slot],b.ench[q.slot],b.suffix[q.slot]=kaelis.gear[q.slot],kaelis.ench[q.slot],nil
 check(q.value,M.build(b,DeltaSimDB))
end
assert(seen("Pièce par pièce"))
-- One piece alone on the character on trial, back, then the whole outfit: with the total of the bar, and undone.
local first;for _,q in ipairs(row.parts) do if q.slot==16 then first=q end end
press(S.describe.name(17068));settle();S.Draw()
assert(S.sheet.gear[16]==17068 and S.sheet.gear[3]==S.live.gear[3] and S.sheet.ench[16]==1900 and S.results.gain>0)
W.undo();settle();S.Draw();press("La tenue de Kaelis");press("Essayer");settle();S.Draw()
for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==kaelis.gear[slot],slot) end
assert(S.same(S.sheet.talents,S.live.talents) and W.trying() and S.results.gain>S.results.gainMargin)
W.undo();settle()
assert(not W.trying() and serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})==real)
-- Nothing of him is in the saved file until the player keeps the outfit. Then only the outfit, under this name.
local function file() return serialize(DeltaSimDB) end
assert(not file():find("Kaelis",1,true) and not file():find(kaelis.guid,1,true))
S.Draw();press("La tenue de Kaelis");local value=Z.picked.value.delta
press("Garder");settle();S.Draw()
assert(#K.seen==0 and #S.state.saved==1 and S.state.saved[1].name=="La tenue de Kaelis" and not S.state.saved[1].talents)
assert(not file():find(kaelis.guid,1,true) and Z.picked.saved==1 and Z.picked.value.delta==value,"the same outfit, the same number")
strip("Vois ce que sa tenue donnerait sur toi.",true)
kept=file()
''')
    other=session(saved=vm.eval("kept"))
    other.execute('''
room()
assert(#S.state.saved==1 and #K.seen==0);S.Draw();press("La tenue de Kaelis");settle();S.Draw()
assert(Z.picked.saved==1 and Z.picked.value and seen("tes talents") and Z.picked.outfit.gear[16]==17068)
press("Essayer");settle();assert(S.sheet.gear[16]==17068 and S.same(S.sheet.talents,S.live.talents));W.undo();settle();S.Draw()
press("La tenue de Kaelis");press("Supprimer");press(S.texts["sets.sure"]);assert(#S.state.saved==0 and not serialize(DeltaSimDB):find("Kaelis",1,true))
''')
    print("Same class: one question, his pieces on my character, the numbers of the engine, kept only by a click OK")

def refusals():
    """Every reason the client can have to say no, told before the click or after it. Never a second question alone."""
    vm=session()
    vm.execute('''
room()
local n=0
local function no(o,text,button) target(o);strip(text,button);assert(not K.read("target") and #requests==n,text) end
no(someone({name="Hogger",npc=true}),"Cible un joueur de ta classe")
no(someone({name="Brannoch",class="Chaman",token="SHAMAN"}),"DeltaSim ne compare ici que des tenues de Voleur")
assert(seen("Brannoch, Chaman de niveau 60"))
no(someone({name="Vol",enemy=true}),"Le jeu ne laisse pas inspecter un adversaire")
no(someone({name="Loin",far=true}),"Trop loin. Approche-toi, puis clique.",true)
no(someone({name="Refus",refused=true}),"Le jeu ne le permet pas pour l’instant.",true)
no(someone({name="Moi",guid=UnitGUID("player")}),"C’est toi.")
local ghost=someone({name="Ombre"});hidden[ghost.guid]=true
no(ghost,"Le jeu cache l’identité des joueurs ici");hidden={}
local masked=someone({name="Masque",token="hidden"});hidden["hidden"]=true;no(masked,"Le jeu cache l’identité");hidden={}
-- A name alone can be hidden: the outfit can still be read.
local unnamed=someone({name="Secret",gear=M.copy(gearT)});hidden["Secret"]=true;target(unnamed);strip("Ce joueur, Voleur de niveau 60",true);hidden={}
-- He was too far when the strip was drawn. The click looks again.
local far=someone({name="Loin",far=true,gear=M.copy(gearT)});target(far);far.far=nil
press("Lire sa tenue");n=n+1;assert(#requests==n);mockEvent("INSPECT_READY",far.guid);frames(3);assert(#K.seen==1)
-- Too fast: the server would drop the question.
target(kaelis);press("Lire sa tenue");assert(#requests==n);strip("Trop vite",true)
mockTime=mockTime+1;press("Lire sa tenue");assert(#requests==n);strip("Trop vite",true)
mockTime=mockTime+1.5;press("Lire sa tenue");n=n+1;assert(#requests==n)
-- One question at a time, and no answer: said once, never asked again by itself.
assert(not K.read("target") and #requests==n)
frames(400);strip("Pas de réponse du jeu",true);assert(not K.wait and cleared==2 and mockDrain(50)==1 and #requests==n)
-- Late, his answer finds nobody waiting.
mockEvent("INSPECT_READY",kaelis.guid);frames(20);assert(#K.seen==1 and mockDrain(50)==1)
-- Gone before the answer.
mockTime=mockTime+5;press("Lire sa tenue");n=n+1;target(nil);strip("Lecture de sa tenue");mockEvent("INSPECT_READY",kaelis.guid);frames(20)
strip("Parti avant la réponse");assert(seen("Kaelis, Voleur de niveau 60") and not K.wait and #K.seen==1)
target(someone({name="Autre",gear=M.copy(gearT)}));strip("Vois ce que sa tenue",true);target(nil);strip("Cible un joueur de ta classe")
-- Another target, and he is still in the group: his outfit all the same.
mockTime=mockTime+5;target(kaelis);press("Lire sa tenue");n=n+1;units.party1=kaelis;target(someone({name="Autre"}));mockEvent("INSPECT_READY",kaelis.guid);frames(3)
assert(#K.seen==2 and K.seen[1].name=="Kaelis" and K.seen[1].gear[16]==17068 and Z.picked and #requests==n);units.party1=nil
-- Everything taken off, or nothing read: the client is asked again for its answer only, then it is said.
local bare=someone({name="Nu"});mockTime=mockTime+5;target(bare);press("Lire sa tenue");n=n+1;mockEvent("INSPECT_READY",bare.guid);frames(20);assert(K.wait)
frames(300);strip("Le jeu n’a donné aucune pièce",true);assert(#requests==n and mockDrain(50)==1)
-- The same player twice is one line. Six outfits at most.
for j=1,8 do mockTime=mockTime+5;read(someone({name="Joueur "..j,gear=M.copy(gearT)}));n=n+1 end
assert(#K.seen==6 and K.seen[1].name=="Joueur 8" and K.seen[6].name=="Joueur 3")
mockTime=mockTime+5;local same=units.target;press("Relire");n=n+1;mockEvent("INSPECT_READY",same.guid);frames(3);settle();assert(#K.seen==6 and K.seen[1].guid==same.guid and #requests==n)
assert(not K.lastError and not serialize(DeltaSimDB):find("Joueur",1,true))
''')
    print("Refusals: no target, creature, class, enemy, far, hidden, too fast, silent, gone, empty: said, never repeated OK")

def combat():
    """In combat nothing is asked, what was asked is forgotten, and nothing comes back alone after it."""
    vm=session()
    vm.execute('''
room();target(kaelis)
local function fight() mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED") end
local function peace() mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED") end
fight();assert(not S.frame:IsShown() and not K.read("target") and #requests==0)
-- Not even the distance: the client says out loud that an addon was refused.
local near=CheckInteractDistance;function CheckInteractDistance() error("asked in combat") end;kaelis.far=true
mockEvent("PLAYER_TARGET_CHANGED");mockEvent("INSPECT_READY",kaelis.guid);assert(#K.seen==0 and mockDrain(50)==1 and not K.look("target") and not K.lastError);CheckInteractDistance=near;kaelis.far=nil;peace()
SlashCmdList.DELTASIM("");mockDrain(60000);E.lab("sets");S.Draw();settle()
press("Lire sa tenue");assert(K.wait and #requests==1);frames(5);fight();assert(not K.wait)
mockEvent("INSPECT_READY",kaelis.guid);frames(50);assert(#K.seen==0 and #requests==1);peace();mockDrain(60000);frames(50)
assert(#K.seen==0 and #requests==1 and not K.lastError)
-- Combat between the answer and the reading.
SlashCmdList.DELTASIM("");mockDrain(60000);E.lab("sets");S.Draw();settle();mockTime=mockTime+5
press("Lire sa tenue");mockEvent("INSPECT_READY",kaelis.guid);mockCombat=true;frames(5);assert(#K.seen==0 and not K.wait);mockCombat=nil
assert(#requests==2 and mockDrain(60000))
''')
    print("Combat: no question, no reading, nothing left behind OK")

def missing():
    """Links that come late, pieces that the data do not know, places that the client hides."""
    vm=session()
    vm.execute('''
room()
-- The id is there, the whole link comes a moment later: with its enchant and its suffix.
local gear=M.copy(gearT);gear[16],gear[15]=17068,15421
local slow=someone({name="Tard",gear=gear,ench={[16]=1900},late={[16]=true,[15]=true}})
-- What the lists on screen asked for their names is another matter.
target(slow);for j=#loads,1,-1 do loads[j]=nil end
press("Lire sa tenue");mockEvent("INSPECT_READY",slow.guid);frames(5)
local called={};for _,id in ipairs(loads) do called[id]=(called[id] or 0)+1 end
assert(K.wait and #K.seen==0 and called[17068]==1 and called[15421]==1);slow.late=nil;frames(30);settle()
assert(#K.seen==1 and K.seen[1].ench[16]==1900 and K.seen[1].bare==0 and not S.inspect.note(K.seen[1]) and #requests==1)
-- A link that never comes: the piece counts, its enchant does not, and it is told.
mockTime=mockTime+5
local never=someone({name="Jamais",gear=gear,ench={[16]=1900},late={[16]=true}});read(never);frames(300);settle();S.Draw()
assert(#K.seen==2 and K.seen[1].gear[16]==17068 and not K.seen[1].ench[16] and K.seen[1].bare==1 and seen("1 enchantement illisible, non compté."))
-- An enchant that the data do not know, a suffix with its points, one that never came, a piece from nowhere.
mockTime=mockTime+5
gear=M.copy(gearT);gear[15],gear[9],gear[1]=15603,11764,999999
local odd=someone({name="Étrange",gear=gear,ench={[16]=424242},suffix={[15]=-12718}})
read(odd);assert(K.wait);frames(300);settle();S.Draw()
local o=K.seen[1]
assert(o.name=="Étrange" and not o.ench[16] and o.bare==1 and o.gear[15]==15603 and o.suffix[15]==12718,serialize(o))
assert(not o.gear[1] and o.miss[1] and not o.gear[9] and o.miss[9],"no whole link, or no data: the piece is not counted")
local z,real=Z.picked,W.real()
for slot in pairs(o.miss) do assert(z.outfit.gear[slot]==real.gear[slot] and z.outfit.ench[slot]==real.ench[slot],"my own piece stays there") end
for _,q in ipairs(z.parts) do assert(not o.miss[q.slot] and q.slot~=16,"an unknown piece is no difference") end
assert(#z.parts==1 and z.parts[1].slot==15 and z.outfit.suffix[15]==12718)
assert(S.inspect.note(o)=="2 pièces inconnues : les tiennes restent à leur place. 1 enchantement illisible, non compté.",S.inspect.note(o))
assert(seen("2 pièces inconnues") and S.share.outfit(z):find("Une partie de cette tenue n’a pas pu être lue.",1,true))
-- Kept, it still says so, and my piece of the day stays where nobody could read his.
press("Garder");settle();S.Draw();z=Z.picked
assert(z.saved==1 and seen("2 pièces inconnues") and S.state.saved[1].gear[1]==nil and #z.parts==1 and z.outfit.gear[1]==gearT[1] and S.share.outfit(z):find("^La tenue d’Étrange : ") and S.share.outfit(z):find("Une partie de cette tenue",1,true))
S.live.gear[1]=nil;Z.stamp=Z.stamp+1;S.Draw();assert(Z.picked.saved==1 and Z.picked.outfit.gear[1]==nil and #Z.picked.parts==1,"no piece of mine passes for his");S.live.gear[1]=gearT[1];table.remove(S.state.saved,1);Z.stamp=Z.stamp+1;S.Draw()
-- A place that the client hides, whatever it holds.
mockTime=mockTime+5
gear=M.copy(gearT);gear[13]=11815;hidden[11815]=true
local shy=someone({name="Discret",gear=gear});local get=GetInventoryItemLink
function GetInventoryItemLink(u,s) local link=get(u,s);if u~="player" and s==13 then hidden[link]=true end;return link end
read(shy);settle();assert(K.seen[1].miss[13] and not K.seen[1].gear[13] and not K.seen[1].miss[14]);GetInventoryItemLink=get;hidden={}
assert(not K.lastError)
''')
    print("Missing data: late links, unknown enchant, suffix and piece, hidden place: told, never guessed OK")

NATIVE='''
-- The inspect window of the game. Whatever DeltaSim writes on it stops the test.
local function plain(o) o=o or {};o.shown=o.shown~=false;function o:IsShown() return o.shown end;return o end
inspection={unit=nil,shown=false,ModeTabs=plain({Tabs={plain(),plain(),plain({shown=false})}})}
function inspection:IsShown() return self==InspectFrame and inspection.shown end
InspectFrame=setmetatable({},{__index=inspection,__newindex=function(_,k) error("DeltaSim wrote InspectFrame."..tostring(k),2) end})
function inspect(o) inspection.unit,units.target="target",o;inspection.shown=true;mockEvent("PLAYER_TARGET_CHANGED");mockEvent("INSPECT_READY",o.guid);frames(3) end
function uninspect() inspection.unit,inspection.shown=nil,false end
function badge() for _,f in ipairs(mockFrames) do if f.tip==S.texts["other.badge"] then return f end end end
'''
def window():
    """The inspect window of the game stays the player's: read without a question, never closed, never written to."""
    vm=session()
    vm.execute(NATIVE+'''
-- The button beside it: same class, level 60, out of combat. It opens the room on his outfit.
inspect(someone({name="Brannoch",class="Chaman",token="SHAMAN"}));assert(not badge(),"another class has no button")
mockCombat=true;inspect(kaelis);assert(not badge(),"nothing is created in combat");mockCombat=nil
inspect(kaelis);local b=assert(badge());assert(b.shown and not S.frame and #requests==0)
-- Whatever closes the window of the game at this moment, his pieces are read before.
local open=S.open;S.open=function() uninspect();open() end
b.scripts.OnClick(b,"LeftButton");S.open=open;inspection.unit,inspection.shown="target",true;assert(#S.inspect.seen==1);frames(3);mockDrain(400000);W,B,Z,K,H=S.workshop,S.bench,S.workshop.rooms.sets,S.inspect,S.share
assert(S.frame:IsShown() and E.page==5 and W.room=="sets" and Z.view=="list")
S.Draw();assert(#K.seen==1 and Z.picked.name=="La tenue de Kaelis" and #requests==0 and cleared==0,"the window of the game had his pieces already")
-- Read again from the room while that window shows him: still no question, and the client keeps following him.
press("Relire");frames(3);settle();assert(#K.seen==1 and #requests==0 and cleared==0)
-- It shows somebody else than the target: his turn.
units.party1=kaelis;inspection.unit="party1"
target(someone({name="Autre",gear=M.copy(gearT)}));strip("La fenêtre d’inspection du jeu montre quelqu’un d’autre");assert(not K.read("target") and #requests==0)
uninspect();strip("Vois ce que sa tenue",true)
-- The talents of somebody in the window of talents count as well, once it is on screen.
PlayerSpellsFrame={inspectUnit="party1",shown=true,IsShown=function(self) return self.shown end};strip("montre quelqu’un d’autre")
PlayerSpellsFrame.shown=false;strip("Vois ce que sa tenue",true)
-- A question of ours never ends the one that the game has just asked: its unit is written before the window shows.
press("Lire sa tenue");assert(#requests==1);mockEvent("INSPECT_READY",units.target.guid);frames(3);assert(#K.seen==2 and cleared==0)
PlayerSpellsFrame=nil;mockTime=mockTime+5;press("Relire");mockEvent("INSPECT_READY",units.target.guid);frames(3);assert(#requests==2 and cleared==1)
-- The button leaves with the class, with combat, and comes back.
inspect(someone({name="Brannoch",class="Chaman",token="SHAMAN"}));assert(not b.shown)
inspect(kaelis);assert(b.shown and badge()==b);mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not b.shown);mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");mockDrain(60000)
assert(not K.lastError,K.lastError)
''')
    low=display.session(first=True,level=27)
    low.execute(progression.SETUP+"S=DeltaSim;"+OTHER+NATIVE+'''
worn={[16]=1935,[5]=2041};login();E,M=S.essential,DeltaSimProfiles
inspect(someone({name="Kaelis",level=27,gear={[16]=1935}}));assert(not badge(),"no comparison of outfits before level 60")
SlashCmdList.DELTASIM("");E.lab("sets");S.Draw();assert(S.workshop.room~="sets")
''')
    print("Inspect window of the game: read as it is, a button for the same class, nothing written, nothing closed OK")

def hands():
    """Two hands, unique blades, rings in the other order, one name for two outfits."""
    vm=session()
    vm.execute('''
local db=DeltaSimCatalog.items
room()
-- The same rings and trinkets on the other side are no difference.
local gear=M.copy(gearT);gear[11],gear[12],gear[13],gear[14]=gear[12],gear[11],gear[14],gear[13]
read(someone({name="Miroir",gear=gear}));assert(#Z.picked.diff==0 and seen("Aucune différence") or #Z.picked.diff==0,#Z.picked.diff)
-- One ring in common on the other side, one new: one line, against the ring that leaves.
mockTime=mockTime+5;gear=M.copy(gearT);gear[11],gear[12]=gear[12],18821;read(someone({name="Anneau",gear=gear}))
assert(#Z.picked.parts==1 and Z.picked.parts[1].slot==11 and Z.picked.shown.gear[11]==18821,serialize(Z.picked.shown.gear))
-- Alone, a change is the whole change.
assert(Z.picked.value and seen("Ce qui change"))
-- A unique blade that goes from one hand to the other changes with its neighbour.
mockTime=mockTime+5
local real=W.real()
gear=M.copy(gearT);gear[16],gear[17]=gear[17],12590;local other=gear[16]
assert(M.fits(db[other],16) and M.fits(db[12590],17))
local was=db[other].unique;db[other].unique=true
read(someone({name="Croisé",gear=gear}))
assert(#Z.picked.parts==1 and Z.picked.parts[1].pair and Z.picked.parts[1].slot==16 and Z.picked.parts[1].value and seen("Les deux mains"),#Z.picked.parts);db[other].unique=was
-- Two outfits kept under one name: each has its own number, and its own line.
S.state.saved={{name="Une",gear=(function() local g=M.copy(gearT);g[16]=19019;return g end)(),ench={},suffix={},talents=M.copy(S.sheet.talents),options=M.copy(S.sheet.options)},
 {name="Une",gear=(function() local g=M.copy(gearT);g[16]=17068;return g end)(),ench={},suffix={},talents=M.copy(S.sheet.talents),options=M.copy(S.sheet.options)}}
Z.stamp=(Z.stamp or 0)+1;S.Draw();settle();S.Draw()
local one,two;for _,q in ipairs(Z.rows) do if q.saved==1 then one=q elseif q.saved==2 then two=q end end
assert(one.pick~=two.pick and one.key~=two.key and one.value.delta~=two.value.delta)
''')
    for token in ("HUNTER","PALADIN","WARRIOR"):
        for mode in ("DPS","EP"):
            vm=display.session(token,first=True);vm.globals().mode=mode
            vm.execute(workshop.SETUP+workshop.CLASSES+OTHER+"gearT={};for s,id in pairs(DeltaSimPresets[1].gear) do gearT[s]=id end;gearT[1]=nil;gearT[8]=nil;login()",name="others")
            vm.execute('''
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
room()
local twin=DeltaSimPresets[1]
read(someone({name="Double",gear=M.copy(twin.gear),ench=M.copy(twin.ench)}))
local row=Z.picked
assert(row.seen and row.value and #row.parts>=2 and (S.ep or row.value.n>=B.firm),#row.parts)
for _,q in ipairs(row.parts) do assert(q.value or q.error,q.slot);assert(not (S.ep and q.value and q.value.margin)) end
local two;for id,i in pairs(DeltaSimCatalog.items) do if i.hand==4 and i.kind and M.fits(i,16) and (not two or id<two) then two=id end end
if two and (DeltaSimCatalog.items[gearT[16]] or {}).hand~=4 then
 mockTime=mockTime+5;local gear=M.copy(gearT);gear[16],gear[17]=two,nil;read(someone({name="Lourd",gear=gear}))
 assert(#Z.picked.parts==1 and Z.picked.parts[1].slot==16 and (Z.picked.parts[1].pair or not gearT[17]),#Z.picked.parts)
end
assert(not K.lastError)
''')
            workshop.picture(vm,"other player "+token+" "+mode)
    print("Hands: two-handed, unique, sides, one name twice, Hunter, Paladin and Warrior, DPS and points OK")

# ---- one sentence in the chat line
CHAT='''
-- Every link that the client gives is known here. The server refuses any other one.
made={}
local names=setmetatable({},{__index=function(_,id) local i=DeltaSimCatalog.items[id];return i and i.name end})
function mockItem(id,ench,suffix)
 local tail=":"..(ench and ench>0 and ench or "").."::::"..(suffix and suffix~=0 and suffix or "")..":60:::::"
 local link="|cffa335ee|Hitem:"..id..tail.."|h["..(names[id] or "Objet "..id).."]|h|r"
 made[link]=true
 return link
end
C_Item=C_Item or {}
C_Item.GetItemInfo=function(what) local id=tonumber(what) or tonumber(tostring(what):match("item:(%d+)"));if names[id] then return names[id],mockItem(id) end end
chat={opened={},inserted={}}
local line={Insert=function(self,text) chat.inserted[#chat.inserted+1]=text end}
ChatFrameUtil={OpenChat=function(text) chat.opened[#chat.opened+1]=text end,GetActiveWindow=function() if chat.active then return line end end}
-- Nothing is ever sent by the addon, nor written in the place of the player by a slash command.
function SendChatMessage() error("DeltaSim sent a message") end
C_ChatInfo={SendChatMessage=SendChatMessage,SendAddonMessage=SendChatMessage};SendAddonMessage=SendChatMessage
ChatEdit_SendText=SendChatMessage;ChatFrame_SendTell=SendChatMessage
-- What the line of the client accepts: its own links as they are, no other code, 255 visible bytes, one line, no command.
function legal(text)
 assert(type(text)=="string",tostring(text))
 local rest=text:gsub("|c%x%x%x%x%x%x%x%x|Hitem:[^|]+|h%[[^|]+%]|h|r",function(link) assert(made[link],"a link that the client did not make: "..link);return link:match("%[.-%]") end)
 assert(not rest:find("[|%c]") and rest==DeltaSim.share.visible(text),text)
 assert(#rest<=255 and #text<=1023,#rest.." visible bytes: "..rest)
 assert(rest:sub(1,1)~="/" and rest:find(" (DeltaSim)",1,true)==#rest-10,rest)
 return rest
end
'''
def sentences():
    """The words of every answer: clear, close, equal, at least, partial, in points, below level 60, another fight."""
    vm=workshop.rogue()
    vm.execute(CHAT+OTHER+'''
mockBags[0]={mockItem(12590),mockItem(15063),mockItem(17768),mockItem(12082),mockItem(13965),mockItem(9492,0),mockItem(19019)}
login()'''+KAELIS)
    vm.execute('''
local H,V,T=S.share,S.verdict,S.texts
DeltaSimDB.duration=15;S.context.write(DeltaSimDB,"raid");S.changed();SlashCmdList.DELTASIM("");mockDrain(400000);E.navigate(1);S.Draw();mockDrain(400000)
local faces={}
for _,e in ipairs(S.essentialModel().items) do
 local r=e.focus
 local face=V.answer(r)
 local text=H.piece(r,e)
 assert((text~=nil)==(face~="none" and r.settled~=nil) or not r.delta,e.name)
 if text then
  local words=legal(text)
  faces[r.partial and "partial" or r.delta==0 and "equal" or face]=words
  -- The number of the sentence is the one of the page, with its margin and its fight.
  if r.delta~=0 then
   assert(words:find("DPS",1,true) and words:find("en raid",1,true) and words:find(" près",1,true),words)
   local told=tonumber((words:match("([%+%-][%d,]+) DPS"):gsub(",",".")))
   assert(math.abs(told-r.delta)<=(math.abs(r.delta)<9.95 and .051 or .51),words.." / "..r.delta)
  end
  if face~="up" and face~="down" then assert(not words:find("pour moi en raid, à",1,true) or r.partial or r.least,"more sure than the verdict: "..words) end
  -- The piece of the bag with its own link, the worn one with its own.
  assert(text:find(e.link,1,true)==1 and text:find(GetInventoryItemLink("player",r.slot),1,true),text)
 end
end
assert(faces.up and faces.equal and faces.partial,serialize(faces))
assert(faces.equal:find("aucun écart pour moi en raid.",1,true) and faces.partial:find("sans compter un de ses effets",1,true))
-- A synthetic answer for each word.
local pick={id=17068,link=mockItem(17068)}
local function row(t) local r={slot=16,old={id=S.live.gear[16]},unit="DPS",samples=200,settled=true,status="settled"};for k,v in pairs(t) do r[k]=v end;return r end
local function say(t) return legal(H.piece(row(t),pick)) end
local a,b="[Deathbringer] au lieu de ["..DeltaSimCatalog.items[S.live.gear[16]].name.."]"
assert(say({delta=31.4,margin=4.2,direction="gain"})==a.." : +31 DPS pour moi en raid, à 4 près. (DeltaSim)")
assert(say({delta=-31.4,margin=4.2,direction="loss"})==a.." : -31 DPS pour moi en raid, à 4 près. (DeltaSim)")
assert(say({delta=3.04,margin=1.26,direction="gain"})==a.." : +3 DPS pour moi en raid, à 1,3 près. (DeltaSim)")
assert(say({delta=2,margin=4.2,direction="uncertain"})==a.." : trop proche pour trancher en raid (+2 DPS, à 4,2 près). (DeltaSim)")
-- Rounding never lets the margin catch up with a clear gap, nor a doubtful one leave its margin.
assert(say({delta=12.4,margin=11.6,direction="gain"}):find("+12,4 DPS pour moi en raid, à 11,6 près",1,true))
assert(say({delta=11.6,margin=12.4,direction="uncertain"}):find("trop proche pour trancher en raid (+12 DPS, à 12 près)",1,true))
assert(say({delta=12.6,margin=13.4,direction="uncertain"}):find("trop proche pour trancher en raid (+13 DPS, à 13 près)",1,true))
assert(say({delta=31,margin=4,direction="gain",least=true}):find("au moins +31 DPS pour moi en raid",1,true))
assert(say({delta=31,margin=4,direction="gain",partial=true}):find("+31 DPS pour moi en raid, à 4 près, sans compter un de ses effets",1,true))
assert(say({delta=0,margin=0,direction="equal"}):find("aucun écart",1,true))
assert(legal(H.piece(row({delta=31,margin=4,direction="gain",old={}}),pick)):find("^%[Deathbringer%] : %+31 DPS"),"an empty place has no other piece")
for _,t in ipairs({{status="pending"},{status="stopped",delta=5,margin=1},{delta=31,margin=4,direction="gain",settled=false},{delta=5},{cause="level_item",facts={}},{cause="untrained",facts={}},{status="unknown"}}) do
 local r=row(t);if t.settled==false then r.settled=nil end
 assert(not H.can(r) and H.piece(r,pick)==nil,serialize(t))
end
-- The colour of a link can be a name since the last clients.
local named="|cnIQ4:|Hitem:17068::::::::60:::::|h[Deathbringer]|h|r";assert(H.link(17068,named)==named and H.visible("x "..named.." y")=="x [Deathbringer] y")
-- A client that has not the piece yet, or that hides its link: the name alone, without a code.
local get=C_Item.GetItemInfo
C_Item.GetItemInfo=function() end;assert(H.link(17068)=="Deathbringer");C_Item.GetItemInfo=function() error("not now") end;assert(H.link(17068)=="Deathbringer")
C_Item.GetItemInfo=function(id) local link=mockItem(id);hidden[link]=true;return "x",link end;assert(H.link(17068)=="Deathbringer");hidden={}
C_Item.GetItemInfo=function() return "x","|cffa335ee|Hitem:17068|h[Deathbringer]|h" end;assert(H.link(17068)=="Deathbringer");C_Item.GetItemInfo=get
-- The fight of the player: its length and its enemies, not "avec tes réglages".
DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.target.level=33,0,62;S.changed()
assert(say({delta=31.4,margin=4.2,direction="gain"}):find("pour moi sur 33 s contre une cible de niveau 62, à 4 près",1,true))
DeltaSimDB.target.count=3;S.encounter.normalize(DeltaSimDB);S.changed();assert(say({delta=31.4,margin=4.2,direction="gain"}):find("contre 3 cibles de niveau 62",1,true))
for _,key in ipairs({"solo","dungeon","raid"}) do S.context.apply(({solo="solo",dungeon="donjon",raid="raid"})[key]);assert(say({delta=31.4,margin=4.2,direction="gain"}):find("pour moi "..T["tip.in."..key]..", à",1,true)) end
''')
    # In points, for the classes that have weights: no fight, no margin.
    for token in ("HUNTER","PALADIN","WARRIOR"):
        vm=display.session(token,first=True);vm.globals().mode="EP"
        vm.execute(workshop.SETUP+workshop.CLASSES+CHAT+"local twin=DeltaSimPresets[1];mockBags[0]={};for _,s in ipairs({1,16,8,5}) do mockBags[0][#mockBags[0]+1]=mockItem(twin.gear[s]) end;login();SlashCmdList.DELTASIM('');E.navigate(1);S.Draw();mockDrain(60000)")
        vm.execute('''
local n=0
for _,e in ipairs(S.essentialModel().items) do
 local text=S.share.piece(e.focus,e)
 if text then n=n+1;local words=legal(text);assert(words:find("EP pour moi, statistiques seules",1,true) and not words:find("DPS",1,true) and not words:find("près",1,true),words) end
end
assert(n>=2,n)
''')
    # Below level 60: the statistics that change, never a DPS, whatever the length.
    vm=display.session(first=True,level=27)
    gear,bags=progression.GEAR["ROGUE",27]
    vm.execute(progression.SETUP+CHAT+"worn=%s;mockBags[0]=%s;login();S=DeltaSim;SlashCmdList.DELTASIM('');mockDrain(60000);E=S.essential;E.navigate(1);S.Draw()"%(gear,bags))
    vm.execute('''
local H,n=S.share,0
for _,e in ipairs(S.essentialModel().items) do
 local text=H.piece(e.focus,e)
 assert((text~=nil)==(S.verdict.answer(e.focus)~="none"),e.name)
 if text then
  n=n+1
  local words=legal(text)
  assert(words:find("au niveau 27 :",1,true) and not words:find("DPS",1,true) and not words:find("60",1,true),words)
  for _,cell in ipairs(e.focus.view.cells) do assert(words:find(cell.text,1,true) or words:find("…",1,true),words) end
 end
end
assert(n>=4,n)
-- More statistics than the line can hold: as many as fit, and the sign that says so.
local e;for _,q in ipairs(S.essentialModel().items) do if not e and H.can(q.focus) then e=q end end
local r=DeltaSimProfiles.copy(e.focus);local one=r.facts[1];r.facts={};for j=1,40 do r.facts[j]=one end
local words=legal(H.piece(r,e));assert(words:find("…. (DeltaSim)",1,true) and #words>200,words)
r.facts={};assert(legal(H.piece(r,e)):find("aucun écart de statistiques",1,true))
''')
    print("Sentences: gain, loss, close, equal, partial, at least, points, level 27, any fight, legal links OK")

def outfits():
    """The sentence of an outfit, in the fight of the bar and in the three others, and the one of a real fight."""
    vm=workshop.rogue()
    vm.execute(CHAT+OTHER+"login()"+KAELIS)
    vm.execute('''
S.context.write(DeltaSimDB,"dungeon");S.changed()
room();read(kaelis)
local row=Z.picked
local words=legal(H.outfit(row))
assert(words:find("^La tenue de Kaelis : %+%d+ DPS pour moi en donjon, à %d+[,%d]* près%. Surtout %[Deathbringer%] %(%+%d+%)"),words)
-- The two pieces of the sentence are the two biggest clear gains.
local best={};for _,q in ipairs(row.parts) do best[#best+1]=q end;table.sort(best,function(a,b) return a.value.delta>b.value.delta end)
assert(words:find("["..DeltaSimCatalog.items[best[2].slot and kaelis.gear[best[2].slot]].name.."]",1,true),words)
for _,q in ipairs(row.places) do
 local text=legal(H.outfit(row,q))
 assert(text:find(S.texts["tip.in."..q.where],1,true) and not text:find("Surtout",1,true),text)
end
-- Kept, tried, and an outfit of the player: each under its own words. A name is typed by hand: no code, no flood.
press("Garder");settle();S.Draw();assert(legal(H.outfit(Z.picked))==words)
press("Essayer");settle();S.Draw();for _,q in ipairs(Z.rows) do if q.trial then row=q end end
assert(legal(H.outfit(row)):find("^Une tenue que j’essaie : "))
Z.keep("|cffff0000Raid|r   "..string.rep("é",80));settle();S.Draw()
words=legal(H.outfit(Z.picked));assert(words:find("^La tenue « cffff0000Raidr é") and words:find("é… » : +",1,true),words)
W.undo();settle();S.Draw()
-- Other talents are told: the gap is not the one of the pieces alone.
local learned
for j=1,#DeltaSimPresets do
 local b=M.copy(S.sheet);b.talents,b.options=M.preset(j,true,"Human").talents,{}
 if not learned and not S.same(b.talents,S.sheet.talents) and not M.build(b,DeltaSimDB).error then learned=b.talents end
end
S.state.saved={{name="Finesse",gear=M.copy(S.sheet.gear),ench=M.copy(S.sheet.ench),suffix={},talents=assert(learned),options={}}};Z.stamp=(Z.stamp or 0)+1;Z.key=nil;S.Draw();settle();S.Draw()
row=Z.picked;assert(row.talents and #row.parts==1);words=legal(H.outfit(row));assert(words:find("^La tenue « Finesse », avec d’autres talents : ") and not words:find("Surtout",1,true),words)
-- A loss carries no list of gains, a doubt stays a doubt, a number on its way is not told.
row={name="x",outfit={},parts={},shown={gear={}},value={n=200,delta=2,margin=5}};assert(legal(H.outfit(row)):find("trop proche de la mienne pour trancher en donjon (+2 DPS, à 5 près)",1,true))
row.value={n=200,delta=-20,margin=5};assert(legal(H.outfit(row)):find(" : -20 DPS pour moi en donjon, à 5 près. (DeltaSim)",1,true))
row.value={n=6,delta=20,margin=5};assert(not H.outfit(row));row.value=nil;assert(not H.outfit(row));row.value={n=0,delta=0,margin=0,same=true};assert(not H.outfit(row))
row.value={n=200,delta=20,margin=5,note="x"};assert(legal(H.outfit(row)):find("sans compter un de ses effets",1,true))
row.value={n=200,delta=20,margin=5,note="x",floor="gain"};assert(legal(H.outfit(row)):find("au moins +20 DPS",1,true))
-- A real fight: a boss by its name, any other one without the word of the counter, a typed one as typed.
local function fight(t) return legal(H.fight(t)) end
assert(fight({dps=402.4,duration=94.2,label="Le chef de guerre",boss=true,model=733})=="Le chef de guerre : 402 DPS en 94 s. C’est 55 % de ce que la simulation attend de ma tenue. (DeltaSim)")
assert(fight({dps=371,duration=61,label="Session Blizzard"})=="Un de mes combats : 371 DPS en 61 s. (DeltaSim)")
assert(fight({dps=318,duration=48,label="Saisie manuelle",manual=true})=="318 DPS en 48 s, saisis à la main. (DeltaSim)")
fight({dps=318,duration=48,label="|cffff0000"..string.rep("Très long ",40).."|r",boss=true,model=300})
''')
    print("Sentences: another player, kept, tried, other talents, a doubt, three fights, real fights OK")

def english():
    """The same answers in English: words, numbers, percent, links, length."""
    import english as other
    vm=other.client("ROGUE","enUS")
    vm.globals().length=15
    vm.execute(workshop.SETUP+CHAT+OTHER+"mockBags[0]={mockItem(12590),mockItem(15063),mockItem(17768),mockItem(9492)};login()"+KAELIS,name="english")
    vm.execute('''
local H=S.share
-- The walk of tests/english.py has a slow clock of its own.
function debugprofilestop() return os.clock()*1000 end
assert(S.language.key=="en");S.context.write(DeltaSimDB,"raid");S.changed();SlashCmdList.DELTASIM("");mockDrain(400000);E.navigate(1);S.Draw();mockDrain(400000)
local n=0;for _,e in ipairs(S.essentialModel().items) do local text=H.piece(e.focus,e);if text then n=n+1;legal(text) end end;assert(n>=3,n)
local pick={id=17068,link=mockItem(17068)}
local function say(t) local r={slot=16,old={id=S.live.gear[16]},unit="DPS",samples=200,settled=true,status="settled"};for k,v in pairs(t) do r[k]=v end;return legal(H.piece(r,pick)) end
assert(say({delta=31.4,margin=4.2,direction="gain"})=="[Deathbringer] instead of [Force of the Hippogryph]: +31 DPS for me in a raid, give or take 4. (DeltaSim)")
assert(say({delta=2.54,margin=4.2,direction="uncertain"}):find(": too close to call in a raid (+2.5 DPS, give or take 4.2). (DeltaSim)",1,true))
DeltaSimDB.duration,DeltaSimDB.durationVariation=33,0;S.changed();assert(say({delta=31.4,margin=4.2,direction="gain"}):find("+31 DPS for me over 33 sec against a level 63 target, give or take 4.",1,true));S.context.apply("raid")
assert(legal(H.fight({dps=1402.4,duration=94.2,label="Onyxia",boss=true,model=1733}))=="Onyxia: 1,402 DPS in 94 sec. That is 81% of what the simulation expects from my outfit. (DeltaSim)")
S.frame:Hide();room();target(kaelis);assert(seen("Kaelis, Rogue, level 60"));press("Read outfit");mockEvent("INSPECT_READY",kaelis.guid);frames(3);settle();S.Draw()
assert(legal(H.outfit(Z.picked)):find("^Outfit of Kaelis: %+%d+ DPS for me in a raid, give or take %d+[.%d]*%. Mostly %[Deathbringer%] %(%+%d+%)"),H.outfit(Z.picked))
Z.keep("Raid");settle();S.Draw();for _,q in ipairs(Z.rows) do if q.saved then q.value={n=200,delta=20,margin=5};assert(legal(H.outfit(q)):find("^The outfit “Raid”: %+20 DPS")) end end
''')
    print("Sentences in English: words, decimal point, percent, legal links OK")

def chat():
    """The controls: one button beside the answer, the key on its number. The line of the player opens, nothing is sent."""
    vm=workshop.rogue()
    vm.execute(CHAT+OTHER+"mockBags[0]={mockItem(12590),mockItem(15063)};login()"+KAELIS)
    vm.execute('''
local H,T=S.share,S.texts
local shift=false
function IsShiftKeyDown() return shift end
SlashCmdList.DELTASIM("");mockDrain(400000);E.navigate(1);S.Draw();mockDrain(400000);S.Draw()
local function last() return chat.opened[#chat.opened] end
local v=S.essentialModel()
press("Partager");assert(#chat.opened==1 and last()==H.piece(v.selected.focus,v.selected) and S.message==T["share.done"]);legal(last())
-- The line is open already: the sentence is added where the player writes.
chat.active=true;press("Partager");assert(#chat.opened==1 and #chat.inserted==1 and chat.inserted[1]==last());chat.active=nil
-- The number: nothing on a plain click, the sentence with the key, and its tooltip says so.
local function number(text) for _,c in ipairs(S.layout()) do if c.k=="hit" and (c.tip or ""):find(T["share.shift"],1,true) and (not text or c.tip:find(text,1,true)) then return c end end end
local c=assert(number());clickAt(c.x+5,c.y+5);assert(#chat.opened==1);shift=true;clickAt(c.x+5,c.y+5);assert(#chat.opened==2);shift=false;legal(last())
-- The chart of one place.
E.pickSlot(16);S.Draw();mockDrain(400000);S.Draw();c=assert(number());shift=true;clickAt(c.x+5,c.y+5);shift=false;assert(#chat.opened==3);legal(last())
-- An outfit, and each of its three fights.
E.lab("sets");W,B,Z,K=S.workshop,S.bench,S.workshop.rooms.sets,S.inspect;S.Draw();settle();read(kaelis)
press("Partager");assert(#chat.opened==4 and last()==H.outfit(Z.picked))
for j,where in ipairs({"Solo","Donjon","Raid"}) do c=assert(number(where),where);shift=true;clickAt(c.x+5,c.y+5);shift=false;assert(#chat.opened==4+j and last():find("pour moi "..T["tip.in."..Z.picked.places[j].where],1,true)) end
-- A real fight.
S.state.reviews={{at=1,dps=402,total=402*94,duration=94,label="Le chef de guerre",boss=true,spells={}}}
E.navigate(3);E.face("real");S.review.choose(1);S.Draw();press("Partager");assert(#chat.opened==8 and last()==H.fight(S.state.reviews[1]))
-- Older names of the client, then none: said, never an error.
ChatFrameUtil={GetActiveWindow=function() error("later") end};local old;function ChatFrame_OpenChat(text) old=text end;press("Partager");assert(old==last())
ChatFrame_OpenChat=nil;ChatFrameUtil=nil;press("Partager");assert(S.message==T["share.none"])
ChatFrameUtil={OpenChat=function() error("not now") end};press("Partager");assert(S.message==T["share.none"] and not S.lastDrawError)
-- No answer yet, no control.
S.changed();E.navigate(1);S.auto.set(false);S.auto.reset();S.Draw()
for _,c in ipairs(S.layout()) do assert(c.text~="Partager" or S.essentialModel().selected.focus.settled) end
''')
    print("Chat: button, key on the number, open line, older client, no client: nothing is ever sent OK")

# ---- the way of the character
CLOCK='''
clock=1764806400 -- the 4th of December 2025
function time() return clock end
local months={31,28,31,30,31,30,31,31,30,31,30,31}
function date(format,at)
 local n,y,m=math.floor((at or clock)/86400),1970,1
 while n>=(y%4==0 and 366 or 365) do n=n-(y%4==0 and 366 or 365);y=y+1 end
 while n>=months[m]+(m==2 and y%4==0 and 1 or 0) do n=n-months[m]-(m==2 and y%4==0 and 1 or 0);m=m+1 end
 return format=="*t" and {year=y,month=m,day=n+1} or string.format("%02d/%02d",n+1,m)
end
function wear(hours,pieces)
 clock=clock+hours*3600
 for slot,id in pairs(pieces) do gearT[slot]=id or nil end
 mockEvent("PLAYER_EQUIPMENT_CHANGED",16);settle();S.Draw()
end
function kept() return S.state.history or {} end
-- What the page measured, and what the engine says of the same outfits when it is asked directly.
function check(row,a,b,n)
 local X=DeltaSimEngine
 local v=row.value
 assert(v and v.n==(n or 200),v and v.n)
 local one,two=X.Run(M.build(a,DeltaSimDB),v.n,S.seed),X.Run(M.build(b,DeltaSimDB),v.n,S.seed)
 local delta,margin=S.pairedDiff(one.samples,two.samples,v.n)
 assert(math.abs(delta-v.delta)<1e-9 and math.abs(margin-v.margin)<1e-9,delta.." / "..v.delta)
end
function worn(pieces) local b=W.real();for slot,id in pairs(pieces) do b.gear[slot]=id;b.ench[slot]=nil;b.suffix[slot]=nil end;return b end
function past() E.navigate(3);E.face("past");S.Draw();settle();S.Draw() end
-- The areas of the columns, from the oldest one.
function columns()
 local list={}
 for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and c.h>250 then list[#list+1]=c end end
 table.sort(list,function(a,b) return a.x<b.x end)
 return list
end
'''
def steps():
    """One point for a new outfit, one an hour, and numbers that are those of the engine today."""
    vm=workshop.rogue()
    vm.execute(CLOCK+OTHER+'''
login();DeltaSimDB.iterations=60
local first=M.copy(gearT)
assert(not S.state.history,"nothing is noted before a total is settled")
SlashCmdList.DELTASIM("progression");assert(seen("Ta tenue sera notée dès que son total sera calculé.") and not S.state.history);settle();W,B,H=S.workshop,S.bench,S.history
assert(#kept()==1 and kept()[1].at==clock and not H.lastError)
past();assert(seen("Ta première tenue est notée.") and #columns()==0)
-- The total of a new outfit comes alone while the window is open. Less than an hour later it is drawn, not kept.
wear(.5,{[16]=17068});assert(S.results and S.results.gain==nil and #kept()==1)
assert(#columns()==2 and seen("Maintenant") and columns()[2].tip:find("^Maintenant : Deathbringer, %+"),columns()[2].tip)
check(B.rows[1],worn(first),W.real())
wear(.6,{});assert(#kept()==2 and kept()[2].at==clock,"an hour later the next total keeps it")
S.Draw();assert(not seen("Maintenant") and columns()[2].tip:find("^4 déc%. : Deathbringer, %+%d+ DPS, à %d+[,%d]* près"),columns()[2].tip)
-- Back to the first outfit, or the same rings on the other side: nothing new.
wear(30,{[16]=first[16]});assert(#kept()==2 and #columns()==3 and seen("Maintenant"));wear(1,{[16]=17068,[11]=first[12],[12]=first[11]});assert(#kept()==2 and #columns()==2)
wear(24,{[11]=18821,[12]=first[12]});wear(24*7,{[3]=12082,[10]=15063,[1]=false});wear(24*14,{[1]=first[1],[13]=13965})
assert(#kept()==5 and #columns()==5)
-- Only what was worn and when: no DPS in the file, whoever reads it later.
for _,q in ipairs(kept()) do for k,v in pairs(q) do assert(k=="at" and type(v)=="number" or (k=="o" or k=="t") and type(v)=="string",k) end end
assert(#serialize(kept())<1400,#serialize(kept()))
-- Each step against the one before, the whole way against the first outfit, and the steps add up to it.
local all={worn(first),worn({[16]=17068,[11]=first[11]}),nil}
all[1],all[2]=worn(first),worn(first);all[2].gear[16]=17068
all[3]=M.copy(all[2]);all[3].gear[11]=18821
all[4]=M.copy(all[3]);all[4].gear[3],all[4].gear[10],all[4].gear[1]=12082,15063,nil
all[5]=W.real()
local sum=0
for j=2,5 do check(B.rows[j-1],all[j-1],all[j]);sum=sum+B.rows[j-1].value.delta end
check(B.rows[5],all[1],all[5]);assert(math.abs(sum-B.rows[5].value.delta)<1e-9)
local tips=columns()
assert(tips[1].tip:find("^4 déc%.\\nLa première tenue notée") and tips[4].tip:find("Epaulets",1,true) or tips[4].tip:find("et 1 autre",1,true),tips[4].tip)
assert(tips[5].tip:find("^2[67] déc%. : "),tips[5].tip)
-- A click shows what changed at this step, a piece taken off included.
local c=tips[4];clickAt(c.x+c.w/2,c.y+9);assert(seen("sans "..S.describe.name(first[1])) and seen(S.describe.name(12082)) and seen(S.describe.name(15063)))
-- An effect that the calculation leaves out is told as such. It is no doubt of the measure, and can make it surer.
local v,whole=B.rows[1].value,B.rows[5].value
v.note,whole.note="Effet perdu","Effet perdu";S.Draw();assert(columns()[2].tip:find("DPS, à [%d,]+ près, un effet non compté\\n") and columns()[2].tip:find("Effet perdu",1,true),columns()[2].tip)
assert(seen("DPS depuis le") and seen("Un effet n’est pas compté") and seen(W.number(whole.delta))==S.native.tone.same)
v.floor,whole.floor="gain","gain";S.Draw();assert(columns()[2].tip:find(", au moins +",1,true) and seen("Au moins : un effet de la pièce") and seen(W.number(whole.delta))==S.native.tone.up)
v.note,v.floor,whole.note,whole.floor=nil,nil,nil,nil;S.Draw()
-- Another fight: the same outfits, other numbers, the total of the bar on top. Nothing is written by looking.
local before,file=B.rows[5].value.delta,serialize(kept())
press("Raid");settle();S.Draw();assert(S.context.current().key=="raid" and seen("près, en raid"));check(B.rows[1],all[1],all[2]);assert(B.rows[5].value.delta~=before)
S.context.apply("solo");S.total();settle();S.Draw();settle();S.Draw();assert(seen("près, en solo") or seen("Pas d’écart net"));assert(serialize(kept())==file)
-- Another preparation: every old outfit takes it too.
M.toggleBuff(S.sheet,"greaterBlessingOfKings");S.changed();S.total();settle();S.Draw();settle();S.Draw();all[1],all[2]=worn(first),worn(first);all[2].gear[16]=17068;check(B.rows[1],all[1],all[2])
-- A piece on trial changes the sheet, not the way: the last point stays the worn outfit.
local own,delta=S.results.dps,B.rows[1].value.delta
W.change(function(b) M.equip(b,16,19019) end);settle();S.Draw();settle();S.Draw()
assert(math.abs(S.results.dps-S.results.gain-own)<1e-9 and B.rows[1].value.delta==delta and #kept()==5 and #columns()==5);W.undo();settle()
-- Other talents are a step like a piece.
local mine=S.live.talents
local other;for j=1,#DeltaSimPresets do local b=W.real();b.talents,b.options=M.preset(j,true,"Human").talents,{};if not other and not S.same(b.talents,mine) and not M.build(b,DeltaSimDB).error then other=j end end
S.state.talentString=DeltaSimPresets[assert(other)].code;clock=clock+7200;S.read(true);S.total();settle();S.Draw();settle();S.Draw()
assert(#kept()==6 and columns()[6].tip:find("Talents %d") and kept()[6].t~=kept()[5].t and kept()[6].o==kept()[5].o,columns()[6].tip)
c=columns()[6];clickAt(c.x+c.w/2,c.y+9);assert(seen("Talents") and seen("la même tenue")==nil)
local b=W.real();b.talents=M.copy(mine);b.options.useSnD,b.options.backstab,b.options.ambush,b.options.ambushVanish,b.options.ambushGhost=nil,nil,nil,nil,nil
check(B.rows[5],b,W.real())
assert(not H.lastError and not B.error and not S.lastDrawError)
saved=serialize(DeltaSimDB)
''')
    # Another version of the calculation: whatever was seen yesterday, both sides fight by the rules of today.
    numbers=vm.eval("serialize({DeltaSim.bench.rows[1].value.delta,DeltaSim.bench.rows[6].value.delta})")
    after=display.session(first=True,saved=vm.eval("saved"))
    after.execute(workshop.SETUP+CLOCK,name="later")
    after.globals().gear=vm.eval("serialize(gearT)");after.globals().numbers=numbers;after.globals().seed=vm.eval("DeltaSim.seed")
    after.execute('''
gearT=loadstring("return "..gear)();numbers=loadstring("return "..numbers)()
-- A fight gives its length: a quarter more damage every second is a shorter one.
local fight=DeltaSimEngine.RunIteration
DeltaSimEngine.RunIteration=function(c) return fight(c)/1.25 end
clock=1764806400+90*86400
login();S.seed=seed;SlashCmdList.DELTASIM("");settle();W,B,H=S.workshop,S.bench,S.history;past()
assert(#kept()==6 and #columns()==6)
for j,row in ipairs({1,6}) do assert(math.abs(B.rows[row].value.delta-1.25*numbers[j])<1e-6,B.rows[row].value.delta.." / "..numbers[j]) end
''')
    print("Steps: one an hour, one outfit once, today's rules for every outfit, any fight, trial, talents OK")

def saved():
    """A full list, two characters, an old file, a damaged one, pieces that left the data."""
    vm=workshop.rogue()
    vm.execute(CLOCK+OTHER+'''
login();DeltaSimDB.iterations=20;SlashCmdList.DELTASIM("");settle();W,B,H=S.workshop,S.bench,S.history
-- Two dozen at most: the first one stays, the others are the last ones.
local rings={};for id,i in pairs(DeltaSimCatalog.items) do if M.fits(i,11) and not i.suffix then rings[#rings+1]=id end end
table.sort(rings);local start=clock
for j=1,30 do wear(24,{[11]=rings[j*3]}) end
assert(#kept()==24 and kept()[1].at==start and kept()[24].at==clock and kept()[2].at==start+8*86400,(kept()[2].at-start)/86400)
for j=2,24 do assert(kept()[j].at>kept()[j-1].at) end
assert(#serialize(kept())<6500,#serialize(kept()))
-- The clock of the machine was set back: the list goes on.
local last=#kept();clock=start-86400*30;wear(0,{[11]=rings[100]});assert(kept()[24].at==clock and #kept()==24)
-- In combat, in points, with a talent sheet that cannot be read: nothing is noted, nothing fails.
local file=serialize(S.state.history)
clock=clock+86400*60;gearT[11]=rings[101];mockCombat=true;mockEvent("PLAYER_EQUIPMENT_CHANGED",11);H.note();assert(serialize(S.state.history)==file);mockCombat=nil
S.live.pendingLinks={[11]=1};S.stale=nil;H.note();assert(serialize(S.state.history)==file);S.live.pendingLinks=nil
-- Looking at a full list writes nothing, and it stays readable.
mockEvent("PLAYER_REGEN_ENABLED");S.frame:Hide();SlashCmdList.DELTASIM("");settle();S.Draw();past();file=serialize(DeltaSimDB);for i=1,5 do S.Draw() end;settle();assert(serialize(DeltaSimDB)==file and #columns()>=24)
assert(not H.lastError and not B.error and not S.lastDrawError)
saved=serialize(DeltaSimDB)
''')
    text=vm.eval("saved")
    # Another character of the same account has a way of its own.
    other=display.session(first=True,saved=text,guid="Mock-2")
    other.execute(workshop.SETUP+CLOCK,name="another character")
    other.execute('''login();SlashCmdList.DELTASIM("");settle();S.state.talentString=DeltaSimPresets[3].code;S.read(true);S.total();settle()
assert(#kept()==1 and #DeltaSimDB.characters["Mock-1"].history==24 and #DeltaSimDB.characters["Mock-2"].history==1)''')
    # A file that a crash or a hand has damaged, and one from before: what can be read is, the rest is ignored.
    vm=workshop.rogue()
    vm.execute(CLOCK+OTHER+"login();DeltaSimDB.iterations=20;SlashCmdList.DELTASIM('');settle();W,B,H=S.workshop,S.bench,S.history")
    vm.execute('''
local good=kept()[1]
local now=M.copy(gearT)
for j,broken in ipairs({"text",12,true,{},{1,2},{"x",{}},{{at="x",o="1=2"}},{{at=1}},{{o="1=2"}},{{at=1,o=5}},{{at=1,o=""}},{{at=1,o="rien"}},{{at=1,o="1=2=3,,16=x"}},{[3]=good},{{at=-5,o=good.o,t="zz"}},{{at=1e12,o="1=999999999/77/88,16=17068",t="999"}},{{at=0,o="99=17068,16=17068"}}}) do
 S.state.history=broken;gearT[16]=j%2==0 and 17068 or now[16];clock=clock+7200
 mockEvent("PLAYER_EQUIPMENT_CHANGED",16);settle();S.Draw();past();settle();S.Draw()
 assert(not S.lastDrawError and not B.error and not H.lastError,j..": "..tostring(S.lastDrawError)..tostring(B.error)..tostring(H.lastError))
 assert(type(S.state.history)=="table" and #kept()>=1,j)
 for _,c in ipairs(columns()) do clickAt(c.x+c.w/2,c.y+9);assert(not S.lastDrawError,S.lastDrawError) end
end
-- A piece without data: its change weighs nothing, and it is told. The other changes of the step count, and the next known
-- piece is measured against the last one that was.
gearT=M.copy(now);S.state.history=nil;clock=clock+7200
local function unknown(id) assert(not DeltaSimCatalog.items[id]);return id end
wear(2,{[5]=unknown(900001)});wear(2,{[5]=now[5]});wear(2,{[5]=unknown(900002),[16]=17068});wear(2,{[16]=unknown(900003),[17]=now[17]});wear(2,{[16]=12590})
assert(#kept()==5);past()
local tips=columns();assert(#tips==5)
assert(tips[2].tip:find("non compté",1,true) and B.rows[1].value.delta==0,tips[2].tip)
local one,two=worn(now),worn(now);one.gear[16],two.gear[16]=now[16],17068
check(B.rows[2],one,two);assert(tips[3].tip:find("DPS, à",1,true))
assert(tips[4].tip:find("non compté",1,true) and B.rows[3].value.delta==0,tips[4].tip)
one.gear[16],two.gear[16]=17068,12590;check(B.rows[4],one,two);assert(tips[5].tip:find("Felstriker, ",1,true) and tips[5].tip:find("DPS",1,true),tips[5].tip)
clickAt(tips[3].x+5,tips[3].y+9);assert(seen("pièce inconnue") and seen("Deathbringer"))
clickAt(tips[5].x+5,tips[5].y+9);assert(not seen("pièce inconnue") and seen("Felstriker"))
-- An outfit that the rules of today refuse, without a weapon or with talents for two daggers: the steps go around it.
S.state.history=nil;gearT=M.copy(now);clock=clock+7200;wear(2,{});wear(2,{[16]=17068})
local list=kept();table.insert(list,2,{at=clock-100,o=S.exchange.pack({gear={[5]=now[5]},ench={},suffix={}}),t=list[1].t});S.state.history=list;S.Draw();settle();S.Draw()
assert(#kept()==3 and #columns()==2 and columns()[2].tip:find("Deathbringer, +",1,true),#columns());one.gear[16],two.gear[16]=now[16],17068;check(B.rows[1],one,two)
-- The first pieces of all had no data: the way starts with the ones that came after them.
S.state.history=nil;gearT=M.copy(now);clock=clock+7200;wear(2,{[5]=900004,[16]=900005,[11]=900006});wear(2,now);past();assert(#columns()==2 and B.rows[1].value.delta==0 and columns()[2].tip:find("non compté",1,true))
''')
    print("Saved list: full, damaged, old, two characters, clock set back, unknown pieces OK")

LEVELS='''
average=6.4
function GetAverageItemLevel() return average+1,average,average end
function reach(n,value,pieces)
 for s,id in pairs(pieces or {}) do worn[s]=id or nil end
 mockLevel,average=n,value
 mockEvent("PLAYER_LEVEL_UP",n);mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");mockDrain(60000)
end
function settle() local n=0;while (S.busy or S.bench.awake) and n<60000 do advance();n=n+1 end;assert(not S.lastDrawError,S.lastDrawError) end
'''
def levels():
    """Below level 60: the average of the character sheet, one step for each level, and no DPS anywhere."""
    vm=display.session(first=True,level=9)
    vm.execute(progression.SETUP+LEVELS+CLOCK.replace("function worn(","function clothed(").replace("gearT[slot]=id","worn[slot]=id"))
    vm.execute('''
worn={[16]=2092,[5]=2379,[8]=1121};mockBags[0]={mockItem(776)};login();S,E,M,H=DeltaSim,DeltaSim.essential,DeltaSimProfiles,DeltaSim.history
SlashCmdList.DELTASIM("");mockDrain(60000);E.navigate(3);S.Draw()
-- The game shows that number from level 10 on: nothing before.
assert(not S.state.levels and not H.kind() and not seen("Ma progression"))
reach(10,6.4);S.Draw();assert(seen("Ma progression") and S.state.levels[10].i==6);press("Ma progression");assert(seen("Le niveau moyen de tes pièces est de 6.") and seen("Ton combat"))
-- The game counts a moment after the change: the level keeps its last number and its last pieces.
reach(11,7.9);worn[16]=14151;mockEvent("PLAYER_EQUIPMENT_CHANGED",16);average=9.2;mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");mockDrain(60000)
assert(S.state.levels[11].i==9 and S.state.levels[11].o:find("16=14151",1,true) and S.state.levels[10].o:find("16=2092",1,true))
reach(13,8.1,{[5]=false});reach(14,12,{[5]=2041,[10]=4768,[11]=1156})
S.Draw();local c=columns();assert(#c==4 and c[2].tip:find("^Niveau 11 : ") and c[2].tip:find(", 9 de moyenne, +3",1,true) and c[3].tip:find("sans ",1,true) and c[3].tip:find("8 de moyenne, -1",1,true),c[3].tip)
assert(seen("12") and seen("Il était de 6 au niveau 10. Un repère, pas une note.") and seen("Niveau 14"))
-- A landmark is not an answer: no colour of a gain, no DPS but the offer of the beta.
for _,q in ipairs(S.layout()) do if q.k=="label" and not q.text:find("Avant le niveau 60",1,true) and not q.text:find("bêta",1,true) then assert(not q.text:find("DPS",1,true) and q.color~=S.native.tone.up and q.color~=S.native.tone.down,q.text) end end
assert(engineCalls==0)
-- What the client hides or does not have writes nothing.
local file=serialize(S.state.levels)
function issecretvalue(v) return v==33 end;average=33;mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");assert(serialize(S.state.levels)==file);issecretvalue=nil
mockCombat=true;average=34;mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");assert(serialize(S.state.levels)==file);mockCombat=nil
local get=GetAverageItemLevel;function GetAverageItemLevel() error("later") end;mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");assert(serialize(S.state.levels)==file and not H.lastError);GetAverageItemLevel=get
for _,broken in ipairs({"x",{[12]=5,[13]={i="a",o="1=2"},[14]={i=3},[15]={i=3,o="x"}},{}}) do S.state.levels=broken;S.Draw();assert(not S.lastDrawError and #columns()==0);average=12;mockEvent("PLAYER_AVG_ITEM_LEVEL_UPDATE");assert(S.state.levels[14].i==12 and not H.lastError) end
S.state.levels=loadstring("return "..file)()
for n=15,59 do reach(n,12+n/3) end
local n=0;for k in pairs(S.state.levels) do n=n+1 end;assert(n==49 and #serialize(S.state.levels)<9000,n)
S.Draw();assert(#columns()==49)
-- At level 60 the page follows the DPS. The levels are one click away.
DeltaSimDB.duration,DeltaSimDB.durationVariation,DeltaSimDB.iterations=15,0,20;S.state.talentString=DeltaSimPresets[3].code
reach(60,40);S.frame:Hide();SlashCmdList.DELTASIM("");settle();E.navigate(3);E.face("past");S.Draw();settle();S.Draw()
assert(#kept()==1 and seen("Ta première tenue est notée.") and not S.state.levels[60])
clock=clock+86400;worn[16]=12590;mockEvent("PLAYER_EQUIPMENT_CHANGED",16);settle();S.Draw();settle();S.Draw()
assert(#kept()==2 and #columns()==2 and seen("DPS depuis le"));press("Avant le niveau 60");assert(#columns()==49 and seen("Le niveau moyen de tes pièces, niveau après niveau."));press("Depuis le niveau 60");assert(#columns()==2)
press("Avant le niveau 60");E.face();E.face("past");S.Draw();assert(#columns()==2,"the page opens on the DPS")
''')
    for token in ("HUNTER","PALADIN","WARRIOR"):
        for mode in ("DPS","EP"):
            vm=display.session(token,first=True);vm.globals().mode=mode
            vm.execute(workshop.SETUP+workshop.CLASSES+OTHER+CLOCK+"gearT={};for s,id in pairs(DeltaSimPresets[1].gear) do gearT[s]=id end;local head=gearT[1];gearT[1]=nil;login()",name="way of a class")
            vm.execute('''
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
DeltaSimDB.iterations=20;SlashCmdList.DELTASIM("");settle();W,B,H=S.workshop,S.bench,S.history;S.total();settle();E.navigate(3);S.Draw()
if S.ep then assert(not H.kind() and not S.state.history and not seen("Ma progression"));return end
local before=#kept();E.face("past");S.Draw();wear(48,{[1]=DeltaSimPresets[1].gear[1]});assert(#kept()==before+1 and #columns()==before+1 and B.rows[1].value.n==200,#kept())
assert(not H.lastError and not B.error)''')
    print("Levels: average of the sheet, one step a level, no DPS, damaged list, looked at from level 60, other classes OK")

def pages():
    """Every state of the three features fits its box, with the letters of the game."""
    vm=workshop.rogue(length=45)
    vm.execute(CHAT+OTHER+CLOCK+"mockBags[0]={mockItem(12590),mockItem(15063)};login()"+KAELIS)
    look=lambda name:workshop.picture(vm,name)
    vm.execute("SlashCmdList.DELTASIM('');W,B,H=S.workshop,S.bench,S.history;DeltaSimDB.iterations=60;S.Draw()")
    vm.execute("E.navigate(3);E.face('past');S.Draw()");look("way of one outfit")
    vm.execute("settle();for j,pieces in ipairs({{[16]=17068},{[11]=18821},{[3]=12082,[10]=15063,[1]=false,[13]=13965},{[1]=19984}}) do wear(26,pieces) end;S.Draw()");look("way of five outfits")
    vm.execute("for j,c in ipairs(columns()) do if j==4 then clickAt(c.x+5,c.y+9) end end");look("way, four changes")
    vm.execute("press('Raid');S.Draw()");look("way, measuring");vm.execute("for i=1,40 do advance() end;S.Draw()");look("way, first numbers");vm.execute("settle()");look("way in a raid")
    vm.execute('''
local rings={};for id,i in pairs(DeltaSimCatalog.items) do if M.fits(i,11) and not i.suffix then rings[#rings+1]=id end end
table.sort(rings);for j=1,24 do wear(24*3,{[11]=rings[j*5],[16]=j%3==0 and 17068 or j%3==1 and 12590 or 9684}) end;S.Draw()''');look("way of two dozen outfits")
    vm.execute("wear(.2,{[16]=17068,[5]=900001})");look("way, unknown piece")
    vm.execute("S.replace((function() local b=M.copy(S.sheet);b.talents={};b.needsTalents=true;return b end)());S.Draw()");look("way without talents");vm.execute("S.restore();S.Draw();settle()")
    # The room of the outfits, with the longest names the game allows.
    vm=session()
    look=lambda name:workshop.picture(vm,name)
    vm.execute("room()");look("strip, nobody")
    vm.execute('''names={"none","ready"}
people={none=false,ready=kaelis,other=someone({name="Wwwwwwwwwwww",class="Chevalier de la mort",token="DEATHKNIGHT"}),enemy=someone({name="Wwwwwwwwwwww",enemy=true}),far=someone({name="Wwwwwwwwwwww",far=true}),refused=someone({name="Wwwwwwwwwwww",refused=true}),self=someone({name="Wwwwwwwwwwww",guid=UnitGUID("player")})}''')
    for name in ("ready","other","enemy","far","refused","self"):
        vm.execute("target(people['%s'])"%name);look("strip, "+name)
    vm.execute("target(kaelis);press('Lire sa tenue')");look("strip, reading");vm.execute("frames(400)");look("strip, silent")
    vm.execute("press('Lire sa tenue')");look("strip, too fast")
    vm.execute("mockTime=mockTime+9;kaelis.name='Wwwwwwwwwwww';kaelis.gear[1],kaelis.gear[2]=999999,999998;kaelis.ench[16]=424242;press('Lire sa tenue');mockEvent('INSPECT_READY',kaelis.guid);frames(1);S.Draw()");look("outfit just read")
    vm.execute("frames(400);settle()");look("outfit measured, with what is missing")
    vm.execute("K.failed={why='gone',who={name='Wwwwwwwwwwww',class='Voleur',level=60}};target(nil);K.failed={why='gone',who={name='Wwwwwwwwwwww',class='Voleur',level=60}}");look("strip, gone")
    vm.execute("K.failed={why='empty',who={guid=kaelis.guid}};units.target=kaelis");look("strip, empty")
    vm.execute("press('Garder');settle()");look("outfit kept")
    vm.execute("press('Essayer');settle()");look("outfit tried")
    print("Pages: every state of the outfits, the way and the strip fits OK")

ALL=[same_class,refusals,combat,missing,window,hands,sentences,outfits,english,chat,steps,saved,levels,pages]
if __name__=="__main__":
    import parallel
    names=[f.__name__ for f in ALL]
    parallel.run("social",[(name,()) for name in [a for a in sys.argv[1:] if a in names] or names])
    print("Outfits of others, sentences, way of the character OK")
