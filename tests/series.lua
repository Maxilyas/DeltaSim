local S,M,E=DeltaSim,DeltaSimProfiles,DeltaSimEngine
DeltaSimDB.iterations=60
S.newSeed()
local calls=0
local old=E.RunIteration
E.RunIteration=function(c) calls=calls+1;return old(c) end
local function run(weights)
 S.simulate(weights)
 local preview
 while advance() do
  if S.results and S.results.preview then
   preview=S.results
   assert(preview.iterations==20)
  end
 end
 return preview
end
local preview=run(false)
assert(calls==60 and preview and S.results.iterations==60)
local previous=S.results
S.changed();assert(not run(false) and calls==60 and S.results.dps==previous.dps)
S.sheet.ench[16]=nil;S.changed()
preview=run(false)
assert(calls==120 and preview and math.abs(S.results.delta-(S.results.dps-previous.dps))<1e-6)
run(true);assert(#S.weights==6 and calls==480)
E.RunIteration=old
local p=S.profile()
local first=E.Run(p,20,S.seed);local all=E.Run(p,60,S.seed)
assert(first.dps==preview.dps and all.dps==S.results.dps)
S.newSeed();S.simulate(false)
while S.busy and not S.results do advance() end
assert(S.results.preview)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
assert(not S.results and not S.busy)
mockCombat=false
print("Preview, weights, resuming, cache reuse, single-enchant invalidation and combat cancellation OK")
