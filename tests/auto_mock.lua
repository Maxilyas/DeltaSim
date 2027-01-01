-- Only the client's existing line API is mocked. The text comes from the actual registered post-call.
function mockExternalTip()
 local t={lines={},owner={},shown=true}
 function t:GetItem()return "Objet",self.link end
 function t:GetOwner()return self.owner end
 function t:IsShown()return self.shown end
 function t:IsForbidden()return self.forbidden end
 function t:NumLines()return #self.lines end
 function t:GetProcessingTooltipInfo()return self.info end
 function t:GetPrimaryTooltipData()return self.data end
 function t:GetLeftLine(i)return self.lines[i] end
 function t:Show()self.shown=true end
 function t:Hide()self.shown=false end
 function t:AddLine(text)
  mockWritten(text)
  self.lines[#self.lines+1]={text=text,GetText=function(z)return z.text end,SetText=function(z,x)z.text=x end}
 end
 function t:hover(link,getter,opts)
  self.shown=true;self.lines={}
  self:AddLine("Native item");self:AddLine("Other addon")
  self.link=link;self.data={id=DeltaSimCharacter.LinkParts(link),hyperlink=link}
  self.info={getterName=getter or "GetBagItem",getterArgs=opts or {0,1}}
  mockItemTooltip(self,self.data)
 end
 function t:body()
  assert(self.lines[1].text=="Native item" and self.lines[2].text=="Other addon")
  local texts={}
  for i=3,#self.lines do texts[#texts+1]=self.lines[i].text end
  return table.concat(texts,"\n")
 end
 return t
end
-- The words of some lines, whatever their pictures, their colours and where they are folded.
function mockSaid(text)
 text=text:gsub("|T.-|t"," "):gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r",""):gsub("\194\160"," "):gsub("%s*\194\183%s*"," \194\183 ")
 return (text:gsub("%s+"," "))
end
function mockTold(body,text) return mockSaid(body):find(mockSaid(text),1,true)~=nil end
GameTooltip=mockExternalTip()
ItemRefTooltip=mockExternalTip()
-- Without a limit, so many images that only a task without an end needs them: how many it takes depends on the machine.
function mockDrain(limit)
 for i=1,limit or 400000 do
  local busy=advance()
  assert(not DeltaSim.auto.lastError,DeltaSim.auto.lastError)
  assert(not DeltaSim.auto.lastTipError,DeltaSim.auto.lastTipError)
  if not busy then return i end
 end
 error("Still at work after so many images")
end
