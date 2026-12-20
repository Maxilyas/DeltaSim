"""Render the five in-game guide views using the local UI harness and demo inventory."""
from functools import lru_cache
from PIL import ImageFont
import ui
ui.source('tests/loot_mock.lua')
g=ui.g;s=ui.s;p=s.planner
@lru_cache(None)
def font(size):
 return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",size)
@lru_cache(1024)
def measure(text,size):
 return font(size).getlength(text)
g.measureGuide=measure
ui.l.execute("""
function UIParent:CreateFontString()
 local f=CreateFrame("FontString")
 function f:SetFont(_,size) self.size=size end
 function f:GetStringWidth() return measureGuide(self.text,self.size) end
 return f
end
""")
g.RogueSimDB.duration=45
g.RogueSimDB.target.level=62
g.RogueSimDB.durationVariation=0
ui.l.execute("""
-- Deterministic demo prices for layout testing, no account data.
Auctionator={API={v1={GetAuctionPriceByItemID=function(_,id) return 3000+(id%13000) end}}}
mockBags[0]={mockItem(15063),mockItem(15062),mockItem(280212),mockItem(18821),mockItem(19120),mockItem(17068),mockItem(12590),mockItem(19019),mockItem(11815),mockItem(228165)}
RogueSim.state.wishes={[15063]=true,[12082]=true,[17068]=true,[11815]=true,[19019]=true,[10108]=true}
""")
for mode in [1,2,3,4,5]:
 p.open(mode)
 for i in range(12000):
  g.advance()
  if not p.running:break
 print(mode,p.done,p.total,len(p.rows),p.lastError,s.lastDrawError,p.message,flush=True)
 assert not p.running and not p.lastError and not s.lastDrawError and len(p.rows)>0
 ui.draw(8,"guide"+str(mode),strict=True)
 if mode==1:
  for key in ["zone","source","phase","slot","availability"]:
   p.picker=key;p.zoneText="";p.zoneType=0;s.pickerPage=1
   ui.draw(8,"filtre-"+key)
   if key=="zone":
    p.zoneType=2
    ui.draw(8,"raids-sortis")
  p.picker=None
 p.stop()
p.open(6)
seen=False
for i in range(40000):
 g.advance()
 if not p.running:break
 if not seen and s.outfit.finalCount and s.outfit.fraction and s.outfit.fraction>.1:
  ui.draw(8,"tenue-calcul",strict=True)
  seen=True
assert seen and s.outfit.complete and not p.lastError and not s.lastDrawError
ui.draw(8,"tenue")
ui.draw(5,"newcombat")
s.tab=6;s.builds.compare()
for i in range(12000):
 g.advance()
 if not s.busy:break
assert s.buildRows and not s.busy
ui.draw(6,"comparatif-talents")
