-- What a healer gives back in a dungeon before level 60, worked out at once, without a fight (docs/AVANT-60.md, « Les quatre soigneurs »). One per
-- cent: over the same dungeon, without one more pause, his heals can give back one per cent more life.
-- Two ends hold every healer. Somebody is in danger: how much a heal gives is all that counts, but one time in five his mana is gone, and
-- then what it lets him cast counts too. Or nobody is, and he lacks nothing but time: his mana decides how much he heals before he drinks.
-- Nobody knows which of the two a player feels: the answer stands between them, and its margin holds both.
local class=DeltaSimClasses and DeltaSimClasses.active
-- fed: the share of the mana of his heals that healing power feeds; shields hardly are. base: how much they give without it, beside a usual one.
local kind=({DRUID={fed=.85,base=.95},PALADIN={fed=.9,base=.75},PRIEST={fed=.7,base=.9},SHAMAN={fed=.95,base=1.6,chain=.65,globes=.02}})[class and class.key]
if not kind then return end
local S,G=DeltaSim,DeltaSimGrowth
local min,max,abs,sqrt=math.min,math.max,math.abs,math.sqrt
local D={}
DeltaSimDungeon=D
-- What real healers do, the same for the four classes and at every level (tools/below60/healing.py). dry: how often his mana decides when somebody
-- is in danger. Then, when it is gone, bars: how many times the mana of his outfit he paid into heals since he was full; each: the seconds
-- that one of them lasts; still: the part of these out of the five seconds that follow a spell. run, long and calm: the same three over a whole
-- dungeon. fed: beside the share of his class.
local usual={dry=.2,bars=1.5,each=66,still=.3,run=11,long=102,calm=.44,fed=1}
-- One healer is not another, and nobody knows the next dungeon: a quarter of them go further than these.
local OTHERWISE={{"dry",.1},{"bars",.95},{"each",97},{"still",.4},{"run",7},{"long",127},{"calm",.52},{"fed",.8}}
D.usual=usual
local KEEPS={meditation={.17,.33,.5},reflection={.17,.33,.5},mindfulness={.17,.33,.5},reverence={.15,.3}}
local function outfit(total,b)
 local level,t=S.live.level,total.stats
 local function v(name) return b.talents[name] or 0 end
 local bare,o=G.bare(b.race,level),{}
 local int=(bare.int+(t.int or 0))*(1+.03*v"mentalStrength"+.02*(v"heartOfTheWild"+v"divineIntellect"))
 local spirit=(bare.spi+(t.spi or 0))*(1+.05*v"livingSpirit")
 o.mana=bare.mana+15*int-280+(t.mana or 0)
 o.back=min(50,spirit)/4+max(0,spirit-50)/8
 o.mp5=(t.mp5 or 0)/5
 o.keep=0
 for name,by in pairs(KEEPS) do o.keep=max(o.keep,by[v(name)] or 0) end
 local crit=.01*(5+G.intellect(level)*int+(t.sc or 0)+(t.cr or 0)/14)
 o.base=kind.base*(level>=40 and kind.chain or 1)*(50+level*level/4)
 -- Bloom gives back his Spirit each time that a Rejuvenation ends.
 o.power=(t.heal or 0)+(.05*v"spiritualGuidance"+.65*v"bloom")*spirit
 -- A critical heal is worth half as much again, and gives a Paladin a part of its price back.
 o.size=(o.base+o.power)*(1+.5*(1+.1*v"holyPower")*crit)
 o.price=1-.14*v"illumination"*crit
 return o
end
local function flow(o,seconds,still) return seconds*(o.mp5+o.back*(still+o.keep*(1-still))) end
-- How much more he gives back than today, at each of the two ends.
local function gains(a,b,x)
 local fed,more=kind.fed*x.fed,(b.mana-a.mana)/a.mana
 local size=1+fed*(b.size/a.size-1)
 local thrift=size*a.price/b.price
 local low=thrift*(1+more*(1/x.bars+(kind.globes or 0))+(flow(b,x.each,x.still)-flow(a,x.each,x.still))/a.mana)
 return (1-x.dry)*size+x.dry*low-1,thrift*(1+more*(1/x.run+(kind.globes or 0))+(flow(b,x.long,x.calm)-flow(a,x.long,x.calm))/a.mana)-1
end
function D.answer(sheet,trial,slot,before,after)
 if sheet.needsTalents or sheet.fallback or S.live.unreadable then return end
 local a,b=outfit(before,sheet),outfit(after,trial)
 local short,long=gains(a,b,usual)
 local first,second=0,0
 for _,q in ipairs(OTHERWISE) do
  local was=usual[q[1]]
  usual[q[1]]=q[2]
  local x,y=gains(a,b,usual)
  usual[q[1]]=was
  first,second=first+(x-short)^2,second+(y-long)^2
 end
 first,second=sqrt(first),sqrt(second)
 -- The margin goes as far as the end that comes the nearest to nothing, or to the other side: both of them are inside.
 local middle=(short+long)/2
 local margin=middle>0 and middle-min(short-first,long-second) or max(short+first,long+second)-middle
 return {key="fights",side="heal",slot=slot,delta=100*middle,margin=100*margin,dps=100,n=0,torn=short*long<0 and 100*(abs(middle)+min(abs(short),abs(long))) or nil,better=short>long and ".danger" or ".rests",
  rate=S.path.rate(100*kind.fed/(a.base+a.power),"heal")}
end
D.outfit,D.gains=outfit,gains
