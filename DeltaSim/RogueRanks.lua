-- Generated from wowsims/forever 4226019690c510b59e35680e867ee602dab5374a (MIT), tools/rogue_ranks.py
-- What the first ranks of a Rogue need beside Data.lua, for the fights before level 60 (Engine.lua, Abilities.lua).
if DeltaSimClasses and (not DeltaSimClasses.active or DeltaSimClasses.active.key~="ROGUE") then return end
local ranks=DeltaSimData.ranks
-- How far apart two hits of one rank are, in parts of its own points: half of it on each side.
ranks.Eviscerate.spread={1.333333373,1.142857194,1.076923132,1,1,1,1,1,1}
ranks.InstantPoison.spread={0.2727272809,0.2352941185,0.2399999946,0.2368421108,0.2476190478,0.2769230902}
-- The most that a Death Mark gives back, before the attack power: so many points, then so many for each combo point.
ranks.DeathMark.cap={{63,102},{98,158},{138,217},{156,245}}
