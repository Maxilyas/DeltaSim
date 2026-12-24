"""What DeltaSim recommends to a class below level 60, on paper: for a role, a level and a plausible outfit, every piece the
page of each slot offers, what it changes and where it comes from, then what else could be worn. For whoever knows the
class and wants to judge the advice.

    python tools/advice.py WARRIOR arms 30
    python tools/advice.py PALADIN - 39 --worn 16=13042,1=3836      an outfit of your own ("-": the usual role)
    python tools/advice.py HUNTER - 25 --faction Horde --slot 18,16 --all    these places, and the whole workshop list
    python tools/advice.py HUNTER sv_melee 45     a class without roles: the build that its talents go to
    options: --talents CODE (those already learned, a code of WoWSims), --luck N (another plausible outfit), --most N (lines
    for each place), --lang en"""
import argparse,os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tests'))
SETUP=r'''
C_Traits=nil;C_SpecializationInfo=nil
if lang=="en" then function GetLocale() return "enUS" end end
UnitFactionGroup=function() return wantFaction,wantFaction end
side=wantFaction=="Horde" and 2 or 1
worn39={}
function GetInventoryItemID(_,slot) return worn39[slot] end
function GetInventoryItemLink(_,slot) local id=worn39[slot];return id and mockItem(id) or nil end
mockBags[0]={}
-- Every weapon and every armor of the class is learned: the advice is judged on the pieces.
C_PlayerInfo={CanUseItem=function() return true end}
C_SkillInfo={GetSkillLineInfoByID=function(id) local n=5*UnitLevel("player");return {name="line "..id,rank=n,maxRank=n,modifier=0} end}
-- Two weapons at once: the trainers teach it to a Rogue at level 10, to a Warrior and a Hunter at level 20.
function CanDualWield() local _,token=UnitClass("player");return UnitLevel("player")>=(({ROGUE=10,WARRIOR=20,HUNTER=20})[token] or 99) end
DeltaSimDB={duration=60,durationVariation=0,iterations=200,lootAuto=false,language=lang}
if learned~="" then
 local C=DeltaSimCharacter
 local read=C.Read
 function C.Read(settings) local p=read(settings);p.talents=C.ParseTalentString(learned);p.sources.talents="code";return p end
 function C.Talents() return C.ParseTalentString(learned) end -- a class that casts asks for them alone (CasterProfiles.lua)
end
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
S,M,db,D=DeltaSim,DeltaSimProfiles,DeltaSimCatalog,DeltaSimSources
G,W,F,I=S.goals,S.path,S.facts,S.insights
SlashCmdList.DELTASIM("");mockDrain(60000)
if wantRole then
 local names,way={},nil
 -- A Hunter has no roles: the destination of his talents says how he plays.
 for _,r in ipairs(S.roles.list or {}) do names[#names+1]=r.key end
 for _,b in ipairs(S.roles.list and {} or S.companion.builds()) do local style=b.options and b.options.style;names[#names+1]=style;if style==wantRole then way=b end end
 assert(way or S.roles.list and S.roles.find(wantRole),"ways to play this class: "..table.concat(names," "))
 if way then S.companion.choose(way) else S.roles.choose(wantRole) end
end
level=S.live.level
-- A plausible outfit: for each place, a middling piece of the last ten levels that quests, dungeons or craftsmen give.
if wornText~="" then for slot,id in wornText:gmatch("(%d+)=(%d+)") do worn39[tonumber(slot)]=tonumber(id) end
else
 local taken={}
 for n,slot in ipairs(M.slots) do
  local list={}
  for id,i in pairs(db.items) do
   local reach=W.reach(id)
   if D.items[id] and i.ilvl and not i.suffix and reach and reach<=level-3 and reach>=math.min(level-12,level*.5) and M.fits(i,slot) and not taken[id] and (not i.faction or i.faction==side) and M.canEquip(worn39,slot,id) then
    local v=W.measure(id);if v>0 then list[#list+1]={id=id,v=v} end
   end
  end
  table.sort(list,function(x,y) if x.v~=y.v then return x.v>y.v end return x.id<y.id end)
  local pick=list[math.max(1,math.min(#list,math.ceil(#list*(.2+.3*((n*7+5+(luck-1)*3)%10)/10))))]
  if pick then worn39[slot]=pick.id;taken[pick.id]=true end
 end
end
mockEvent("PLAYER_EQUIPMENT_CHANGED",1);mockDrain()
S.read(true);S.essential.navigate(2);S.Draw();mockDrain(60000)
assert(not S.lastDrawError,S.lastDrawError)
-- What the page of a slot offers, the best first: what can be worn today, then what waits for a level.
function offered(slot)
 local list={}
 -- The greens of the auction house stand apart: a suffix, not a piece that somebody can name.
 for _,one in ipairs(G.list(slot)) do if not one.row.item.suffix or withGreens then list[#list+1]=one end end
 table.sort(list,function(x,y) local p,q=x.value,y.value;if (p.later or false)~=(q.later or false) then return not p.later end return p.gap>q.gap end)
 return list
end
'''
REPORT=r'''
local out={}
local function say(...) out[#out+1]=string.format(...) end
local function plain(t) return (tostring(t):gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
local function stats(id)
 local t={}
 local i=db.items[id]
 if i.low and i.speed then t[1]=string.format("%.1f dps, vit. %.1f, %s%s",(i.low+i.high)/2/i.speed,i.speed,i.hand==4 and "2 mains " or "",i.wt or "distance") end
 for _,k in ipairs({"str","agi","sta","int","spi","ap","rap","sp","heal","holy","fire","frost","shadow","nature","arcane","cr","hr","haste","er","def","dodge","parry","block","blockv","mp5","arp"}) do if i.stats and i.stats[k] then t[#t+1]="+"..i.stats[k].." "..k end end
 if i.effects then t[#t+1]="(effet)" end
 return table.concat(t,", ")
end
say("%s %s, niveau %d, %s",S.class.key,S.roles.now and S.roles.now.key or wantRole or "",level,wantFaction)
do
 local w=W.weights();local t={}
 for k,v in pairs(w) do if v>0 then t[#t+1]={k,v} end end
 table.sort(t,function(x,y) if x[2]~=y[2] then return x[2]>y[2] end return x[1]<y[1] end)
 local s={};for _,q in ipairs(t) do s[#s+1]=string.format("%s %.2f",q[1],q[2]) end
 say("Poids du tri (jamais affichés au joueur) : %s",table.concat(s,"  "))
end
local only={};for n in slotText:gmatch("%d+") do only[tonumber(n)]=true end
for _,slot in ipairs(M.slots) do
 if slotText=="" or only[slot] then
  local id=S.live.gear[slot]
  say("\n== %s (%d) : %s",M.slotNames[slot],slot,id and string.format("%s [%d] niv. %s, objet %d : %s",db.items[id].name,id,tostring(W.reach(id)),db.items[id].ilvl or 0,stats(id)) or "vide")
  local list=offered(slot)
  if #list==0 then say("   (DeltaSim : rien de mieux)") end
  for j,one in ipairs(list) do
   if j>most then say("   … %d autres",#list-most);break end
   local facts={}
   for _,fact in ipairs(one.value.facts.list) do if fact.delta then facts[#facts+1]=(fact.neutral and "(" or "")..plain(F.text(fact))..(fact.neutral and ")" or "") end end
   if one.value.facts.mate then facts[#facts+1]="avec "..db.items[one.value.facts.mate.id].name.." en main gauche" end
   say("   %s%5.1f  %-34s [%d] niv. %s  %s : %s",one.value.later and "PLUS TARD " or "",one.value.gap,one.row.item.info.name,one.row.item.id,tostring(one.value.reach),G.name(one.place),table.concat(facts,", "))
  end
  if wholeList then
   S.essential.lab("pieces",slot);local R=S.workshop.rooms.pieces;R.filter="easy";S.Draw()
   say("   -- Atelier, « Mon niveau » : %d pièces",#(R.shown or {}))
   for j,row in ipairs(R.shown or {}) do
    if j>most*3 then break end
    say("      %5.1f  %-34s [%d] niv. %s  %s : %s",row.order or 0,row.suffix and S.names.suffixed(row.id,row.suffix) or row.info.name,row.id,tostring(W.reach(row.id)),plain(I.label(I.where(row.id)[1])),row.suffix and plain(S.describe.suffix(row.info,db.suffixes[row.suffix])) or stats(row.id))
   end
  end
 end
end
return table.concat(out,"\n")
'''
def session(token,role=None,level=30,faction='Alliance',worn='',luck=1,lang='fr',talents=''):
    """A character of this class with this outfit ("16=13042,1=3836"), or a plausible one, and its goals already found."""
    import display
    vm=display.session(token,first=True,level=level)
    g=vm.globals()
    g.wantRole,g.wantFaction,g.wornText,g.luck,g.lang,g.learned=role,faction,worn,luck,lang,talents
    vm.execute(SETUP,name='advice')
    return vm
def main():
    os.chdir(root)
    ap=argparse.ArgumentParser()
    ap.add_argument('token');ap.add_argument('role');ap.add_argument('level',type=int)
    ap.add_argument('--faction',default='Alliance');ap.add_argument('--worn',default='');ap.add_argument('--slot',default='')
    ap.add_argument('--luck',type=int,default=1);ap.add_argument('--most',type=int,default=8);ap.add_argument('--all',action='store_true')
    ap.add_argument('--lang',default='fr');ap.add_argument('--talents',default='')
    a=ap.parse_args()
    vm=session(a.token.upper(),None if a.role=='-' else a.role,a.level,a.faction,a.worn,a.luck,a.lang,a.talents)
    g=vm.globals();g.most,g.wholeList,g.slotText=a.most,a.all,a.slot
    print(vm.execute(REPORT,name='report'))
if __name__=='__main__':main()
