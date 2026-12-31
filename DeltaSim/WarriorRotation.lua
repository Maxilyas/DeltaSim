-- Generated from wowsims/forever e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb (MIT), tools/warrior_rotation.py
-- lists[style](c) gives four functions: the list when the global cooldown is over or ends within 0.4 s, what is left
-- of it while it runs, and the major cooldowns alone. Each returns a technique, or a stance and the technique that
-- needs it, or nothing. 0 stands for worn pieces, racials and explosives, -1 for the potion. The fourth one says
-- whether asking the second one is worth it.
local class=DeltaSimClasses.active
if not class or class.key~="WARRIOR" then return end
local min=math.min
local lists={}
class.combat.rotation=lists
function lists.fury(c)
 local T,known,O,cost = c.talents,c.known,c.habits,c.costs
 local k1 = O.sunder
 local k2 = c.exposed
 local k3 = O.sunderKeep
 local k4 = c.plainPotion and not c.ragePotion and known[-1]
 local k5 = known[12328]
 local k6 = O.recklessness
 local k7 = known[12723]
 local k8 = O.overpower
 local k9 = known[1310222]
 local k10 = not c.raidShout
 local k11 = known[23894]
 local k12 = O.hamstring and c.wind
 local k13 = c.ragePotion and known[-1]
 local k14 = not c.ragePotion
 local k15 = c.plainPotion and c.ragePotion and known[-1]
 local k16 = known[1329555]
 local k17 = T.improvedBerserkerRage
 local k18 = O.rend
 local function free(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  local v3 = (k8 and (opUntil > t and t-opFrom >= react) and (rage >= 5) and (opAt <= soon) and not ((foes == 1) and execute and (rage >= cost[20662]))) -- Overpower: Can Cast
  local v4 = (k18 and not execute and (rendUntil-t <= 15) and (rage >= 10)) -- Rend: Can Cast
  local v5 = ((stanceAt <= t) and (rage <= 35)) -- Battle Stance: Swap Ready
  if cdsAt <= t and gcd <= t then return 0 end
  if k1 and (foes == 1) and not (k2 or (sunders >= 5)) and (rage >= cost[11597]) then return 11597 end
  if k3 and (foes == 1) and not (k2 or not (v1 and (sunderUntil-t <= 10))) and (rage >= cost[11597]) then return 11597 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k6 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k7 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if (foes > 1) and (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if k8 and v3 and (opUntil > gcd) and v5 and (opAt <= t) and (form ~= 1) and (stanceAt <= soon) then return 2457,11585 end
  if k8 and v3 and (opUntil > t) and (form == 1) and (opAt <= soon) and (rage >= cost[11585]) then return 11585 end
  if k9 and (spearAt <= t) and v5 and not execute and v1 and (form ~= 1) and (stanceAt <= soon) then return 2457,1310222 end
  if k9 and battle and not ((foes == 1) and execute and (rage >= cost[20662])) and (form == 1) and (spearAt <= soon) then return 1310222 end
  if (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if k10 and v1 and (shoutUntil-t <= 10) and (left > 30) and (shoutUntil-t <= 3) and (rage >= cost[11551]) then return 11551 end
  if execute and (form ~= 2) and (rage >= cost[20662]) then return 20662 end
  if (foes > 1) and (rage >= 25) and press and (rage >= cost[20569]) then return 20569 end
  if k11 and (btAt <= soon) and (rage >= cost[23894]) then return 23894 end
  if (((foes == 1) and not execute and (rage >= 35)) or (v1 and (rage > 60))) and press and (rage >= cost[11567]) then return 11567 end
  if (foes == 1) and v4 and not (rendUntil > t) and v5 and (form ~= 1) and (stanceAt <= soon) then return 2457,11574 end
  if v4 and (form ~= 3) and (rage >= cost[11574]) then return 11574 end
  if battle and not (v3 or v4) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if k12 and v1 and not execute and (foes < 2) and (form ~= 2) and (rage >= cost[7373]) then return 7373 end
  if k13 and (k14 or (rage <= 30)) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k15 and (rage <= 30) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k16 and ((foes > 1) or not execute) and (swingsAt <= soon) then return 1329555 end
  if (((left > c.bloodCD) and (rage < 90)) or (left < 2) or (execute and (rage+10 >= cost[20662]) and not (execute and (form ~= 2) and (rage >= cost[20662])) and (min(mhNext,ohNext)-t > 0.5) and (berserk and t-berserkFrom >= react))) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k17 and v1 and (form == 3) and (gcd <= t) and (zerkAt <= soon) then return 18499 end
 end
 local function locked(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  local v3 = (k8 and (opUntil > t and t-opFrom >= react) and (rage >= 5) and (opAt <= soon) and not ((foes == 1) and execute and (rage >= cost[20662]))) -- Overpower: Can Cast
  local v4 = (k18 and not execute and (rendUntil-t <= 15) and (rage >= 10)) -- Rend: Can Cast
  if (foes > 1) and (rage >= 25) and press and (rage >= cost[20569]) then return 20569 end
  if (((foes == 1) and not execute and (rage >= 35)) or (v1 and (rage > 60))) and press and (rage >= cost[11567]) then return 11567 end
  if battle and not (v3 or v4) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
 end
 local function majors(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  if cdsAt <= t and gcd <= t then return 0 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k6 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k7 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if k13 and (k14 or (rage <= 30)) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k15 and (rage <= 30) and (gcd <= t) and (potAt <= soon) then return -1 end
  if (((left > c.bloodCD) and (rage < 90)) or (left < 2) or (execute and (rage+10 >= cost[20662]) and not (execute and (form ~= 2) and (rage >= cost[20662])) and (min(mhNext,ohNext)-t > 0.5) and (berserk and t-berserkFrom >= react))) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k17 and v1 and (form == 3) and (gcd <= t) and (zerkAt <= soon) then return 18499 end
 end
 local function may(rage,press,form,battle,foes,execute)
  return ((foes > 1) and (rage >= 25) and press and (rage >= cost[20569])) or ((((foes == 1) and not execute and (rage >= 35)) or (rage > 60)) and press and (rage >= cost[11567])) or (battle and (form ~= 3))
 end
 return free,locked,majors,may
end
function lists.fury_2h(c)
 local T,known,O,cost = c.talents,c.known,c.habits,c.costs
 local k1 = O.sunder
 local k2 = c.exposed
 local k3 = O.sunderKeep
 local k4 = c.plainPotion and not c.ragePotion and known[-1]
 local k5 = known[12328]
 local k6 = O.recklessness
 local k7 = known[12723]
 local k8 = O.overpower
 local k9 = (known[1310222] and ((c.mob == 3) or (c.mob == 5)))
 local k10 = known[1310222]
 local k11 = known[23894]
 local k12 = O.hamstring and c.wind
 local k13 = c.ragePotion and known[-1]
 local k14 = not c.ragePotion
 local k15 = c.plainPotion and c.ragePotion and known[-1]
 local k16 = known[1329555]
 local k17 = T.improvedBerserkerRage
 local k18 = not c.raidShout
 local k19 = O.rend
 local function free(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  local v2 = (k8 and (opUntil > t and t-opFrom >= react) and (rage >= 5) and (opAt <= soon)) -- Overpower: Can Cast
  local v3 = (k19 and not execute and not (rendUntil > t) and (rage >= 10)) -- Rend: Can Cast
  local v4 = (stanceAt <= t) -- Battle Stance: Swap Ready
  if cdsAt <= t and gcd <= t then return 0 end
  if k1 and (foes == 1) and not (k2 or (sunders >= 5)) and (rage >= cost[11597]) then return 11597 end
  if k3 and (foes == 1) and not (k2 or not (v1 and (sunderUntil-t <= 10))) and (rage >= cost[11597]) then return 11597 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k6 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k7 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if (foes > 1) and (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if k8 and v2 and (opUntil > gcd) and v4 and (rage <= 70) and (opAt <= t) and (form ~= 1) and (stanceAt <= soon) then return 2457,11585 end
  if k8 and v2 and (opUntil > t) and (form == 1) and (opAt <= soon) and (rage >= cost[11585]) then return 11585 end
  if k9 and (spearAt <= t) and v4 and not execute and v1 and (form ~= 1) and (stanceAt <= soon) then return 2457,1310222 end
  if k10 and battle and (form == 1) and (spearAt <= soon) then return 1310222 end
  if (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if execute and (form ~= 2) and (rage >= cost[20662]) then return 20662 end
  if (foes > 1) and (rage >= 30) and press and (rage >= cost[20569]) then return 20569 end
  if k11 and (btAt <= soon) and (rage >= cost[23894]) then return 23894 end
  if (((foes == 1) and not execute and (rage >= 70)) or (v1 and (rage > 70))) and press and (rage >= cost[11567]) then return 11567 end
  if v3 and v4 and (rage <= 30) and (form ~= 1) and (stanceAt <= soon) then return 2457,11574 end
  if v3 and (form ~= 3) and (rage >= cost[11574]) then return 11574 end
  if battle and not (v2 or v3) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if k12 and not execute and (foes < 3) and (form ~= 2) and (rage >= cost[7373]) then return 7373 end
  if k13 and (k14 or (rage <= 30)) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k15 and (rage <= 30) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k16 and (swingsAt <= soon) then return 1329555 end
  if (((left > c.bloodCD) and (rage < 90)) or (left < 2) or (execute and (rage+10 >= cost[20662]) and not (execute and (form ~= 2) and (rage >= cost[20662])) and (min(mhNext,ohNext)-t > 0.5) and (berserk and t-berserkFrom >= react))) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k17 and v1 and (form == 3) and (gcd <= t) and (zerkAt <= soon) then return 18499 end
  if k18 and v1 and (shoutUntil-t <= 10) and (shoutUntil-t <= 3) and (rage >= cost[11551]) then return 11551 end
 end
 local function locked(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  local v2 = (k8 and (opUntil > t and t-opFrom >= react) and (rage >= 5) and (opAt <= soon)) -- Overpower: Can Cast
  local v3 = (k19 and not execute and not (rendUntil > t) and (rage >= 10)) -- Rend: Can Cast
  if (foes > 1) and (rage >= 30) and press and (rage >= cost[20569]) then return 20569 end
  if (((foes == 1) and not execute and (rage >= 70)) or (v1 and (rage > 70))) and press and (rage >= cost[11567]) then return 11567 end
  if battle and not (v2 or v3) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
 end
 local function majors(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((btAt-t >= 1.5) and (wwAt-t >= 1.5)) -- Delay Check
  if cdsAt <= t and gcd <= t then return 0 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k6 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k7 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if k13 and (k14 or (rage <= 30)) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k15 and (rage <= 30) and (gcd <= t) and (potAt <= soon) then return -1 end
  if (((left > c.bloodCD) and (rage < 90)) or (left < 2) or (execute and (rage+10 >= cost[20662]) and not (execute and (form ~= 2) and (rage >= cost[20662])) and (min(mhNext,ohNext)-t > 0.5) and (berserk and t-berserkFrom >= react))) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k17 and v1 and (form == 3) and (gcd <= t) and (zerkAt <= soon) then return 18499 end
 end
 local function may(rage,press,form,battle,foes,execute)
  return ((foes > 1) and (rage >= 30) and press and (rage >= cost[20569])) or ((((foes == 1) and not execute and (rage >= 70)) or (rage > 70)) and press and (rage >= cost[11567])) or (battle and (form ~= 3))
 end
 return free,locked,majors,may
end
function lists.arms(c)
 local T,known,O,cost = c.talents,c.known,c.habits,c.costs
 local k1 = O.sunder
 local k2 = c.exposed
 local k3 = O.sunderKeep
 local k4 = c.plainPotion and not c.ragePotion and known[-1]
 local k5 = c.ragePotion and known[-1]
 local k6 = not c.ragePotion
 local k7 = c.plainPotion and c.ragePotion and known[-1]
 local k8 = known[12328]
 local k9 = O.recklessness and O.dance
 local k10 = known[12723]
 local k11 = T.improvedSlam
 local k12 = known[21553]
 local k13 = not c.raidShout
 local k14 = not T.improvedSlam
 local k15 = known[1310222]
 local k16 = O.hamstring and c.wind
 local k17 = known[1329555]
 local k18 = O.dance
 local function free(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v1 = ((msAt-t >= 1.5) and ((foes < 2) or (wwAt-t >= 1.5))) -- Delay Check
  local v2 = (k18 and not execute and berserk and (stanceAt <= t)) -- Battle Stance: Swap Ready
  local v3 = (foes >= 2) -- Whirlwind Weave
  local v4 = (v3 and (wwAt <= soon)) -- Whirlwind Weave: Ready
  if cdsAt <= t and gcd <= t then return 0 end
  if k1 and (foes == 1) and not (k2 or (sunders >= 5)) and (rage >= cost[11597]) then return 11597 end
  if k3 and (foes == 1) and not (k2 or not (v1 and (sunderUntil-t <= 10))) and (rage >= cost[11597]) then return 11597 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (k6 or ((foes == 1) and (rage <= 15))) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k7 and (rage <= 15) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k8 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k9 and not berserk and (stanceAt <= t) and (reckAt <= t) and (left <= 15 or left > 1807.5) and (form ~= 3) and (stanceAt <= soon) then return 2458,1719 end
  if k9 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k10 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if v2 and (opUntil > t and t-opFrom >= react) and (opUntil > gcd) and (rage >= 5) and (rage <= 30) and (opAt <= t) and (form ~= 1) and (stanceAt <= soon) then return 2457,11585 end
  if battle and (opUntil > t) and (form == 1) and (opAt <= soon) and (rage >= cost[11585]) then return 11585 end
  if v4 and ((foes >= 4) or ((rage >= 15) and (rage <= 40))) and (gcd <= soon) and not berserk and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if v3 and (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if k11 and (not execute or (rage >= 30)) and (slamAt <= soon) and (rage >= cost[11605]) then return 11605 end
  if k12 and (msAt <= soon) and (rage >= cost[21553]) then return 21553 end
  if k13 and v1 and (shoutUntil-t <= 10) and (left > 30) and (shoutUntil-t <= 3) and (rage >= cost[11551]) then return 11551 end
  if execute and (form ~= 2) and (rage >= cost[20662]) then return 20662 end
  if v2 and (rendUntil-t <= 1.5) and (rage >= 10) and (form ~= 1) and (stanceAt <= soon) then return 2457,11574 end
  if not execute and battle and (rendUntil-t <= 1.5) and (form ~= 3) and (rage >= cost[11574]) then return 11574 end
  if k14 and not execute and (t-mhLast <= react+0.3) and (slamAt <= soon) and (rage >= cost[11605]) then return 11605 end
  if k15 and battle and (form == 1) and (spearAt <= soon) then return 1310222 end
  if not battle and not v4 and (form ~= 1) and (stanceAt <= soon) then return 2457 end
  if k16 and not execute and v1 and not casting and (foes < 2) and (form ~= 2) and (rage >= cost[7373]) then return 7373 end
  if (foes > 1) and (rage >= 30) and press and (rage >= cost[20569]) then return 20569 end
  if not execute and (rage >= 80) and press and (rage >= cost[11567]) then return 11567 end
  if v4 and (foes >= 2) and not berserk and (gcd <= soon) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if k5 and (foes > 1) and (rage <= 15) and (gcd <= t) and (potAt <= soon) then return -1 end
  if (rage < 30) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k17 and (rage < 30) and (swingsAt <= soon) then return 1329555 end
 end
 local function locked(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v3 = (foes >= 2) -- Whirlwind Weave
  local v4 = (v3 and (wwAt <= soon)) -- Whirlwind Weave: Ready
  if v4 and ((foes >= 4) or ((rage >= 15) and (rage <= 40))) and (gcd <= soon) and not berserk and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if not battle and not v4 and (form ~= 1) and (stanceAt <= soon) then return 2457 end
  if (foes > 1) and (rage >= 30) and press and (rage >= cost[20569]) then return 20569 end
  if not execute and (rage >= 80) and press and (rage >= cost[11567]) then return 11567 end
  if v4 and (foes >= 2) and not berserk and (gcd <= soon) and (form ~= 3) and (stanceAt <= soon) then return 2458 end
 end
 local function majors(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  if cdsAt <= t and gcd <= t then return 0 end
  if k4 and (left <= c.potionLasts or left > 120+c.potionLasts/2) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k5 and (k6 or ((foes == 1) and (rage <= 15))) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k7 and (rage <= 15) and (gcd <= t) and (potAt <= soon) then return -1 end
  if k8 and (left <= 30 or left > 195) and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k9 and (left <= 15 or left > 1807.5) and (form == 3) and (gcd <= t) and (reckAt <= soon) then return 1719 end
  if k10 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if k5 and (foes > 1) and (rage <= 15) and (gcd <= t) and (potAt <= soon) then return -1 end
  if (rage < 30) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
 end
 local function may(rage,press,form,battle,foes,execute)
  return (((foes >= 4) or ((rage >= 15) and (rage <= 40))) and (form ~= 3)) or (not battle and (form ~= 1)) or ((foes > 1) and (rage >= 30) and press and (rage >= cost[20569])) or (not execute and (rage >= 80) and press and (rage >= cost[11567])) or ((foes >= 2) and (form ~= 3))
 end
 return free,locked,majors,may
end
function lists.solo(c)
 local T,known,O,cost = c.talents,c.known,c.habits,c.costs
 local k1 = O.zerk and known[2458]
 local k2 = known[12328]
 local k3 = known[12723]
 local k4 = O.overpower and known[11585]
 local k5 = known[20662]
 local k6 = known[21553]
 local k7 = known[23894]
 local k8 = known[1680]
 local k9 = T.improvedSlam and known[11605]
 local k10 = known[1310222]
 local k11 = O.rend and known[11574]
 local k12 = known[1329555]
 local k13 = known[2687]
 local k14 = known[20569]
 local k15 = known[11567]
 local k16 = known[11551]
 local k17 = not known[20662]
 local k18 = not (known[21553] or known[23894] or O.zerk)
 local function free(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v0 = ((k17 or not execute) and (k18 or (rage >= 45))) -- Rage To Spare
  if k1 and not berserk and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if cdsAt <= t and gcd <= t then return 0 end
  if k2 and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k3 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if k4 and (opUntil > t and t-opFrom >= react) and (opUntil > t) and (form == 1) and (opAt <= soon) and (rage >= cost[11585]) then return 11585 end
  if k5 and execute and (form ~= 2) and (rage >= cost[20662]) then return 20662 end
  if k6 and (msAt <= soon) and (rage >= cost[21553]) then return 21553 end
  if k7 and (btAt <= soon) and (rage >= cost[23894]) then return 23894 end
  if k8 and (form == 3) and (wwAt <= soon) and (rage >= cost[1680]) then return 1680 end
  if k9 and (slamAt <= soon) and (rage >= cost[11605]) then return 11605 end
  if k10 and (form == 1) and (spearAt <= soon) then return 1310222 end
  if k11 and not execute and not (rendUntil > t) and (form ~= 3) and (rage >= cost[11574]) then return 11574 end
  if k12 and (swingsAt <= soon) then return 1329555 end
  if k13 and (rage < 60) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
  if k14 and (foes > 1) and v0 and press and (rage >= cost[20569]) then return 20569 end
  if k15 and not (foes > 1) and v0 and press and (rage >= cost[11567]) then return 11567 end
  if k16 and (shoutUntil-t <= 3) and (rage >= cost[11551]) then return 11551 end
 end
 local function locked(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  local v0 = ((k17 or not execute) and (k18 or (rage >= 45))) -- Rage To Spare
  if k1 and not berserk and (form ~= 3) and (stanceAt <= soon) then return 2458 end
  if k14 and (foes > 1) and v0 and press and (rage >= cost[20569]) then return 20569 end
  if k15 and not (foes > 1) and v0 and press and (rage >= cost[11567]) then return 11567 end
 end
 local function majors(t,soon,gcd,rage,left,execute,foes,form,battle,berserk,berserkFrom,react,btAt,wwAt,msAt,opAt,slamAt,spearAt,stanceAt,wishAt,reckAt,sweepAt,bloodAt,zerkAt,swingsAt,cdsAt,potAt,shoutUntil,opFrom,opUntil,rendUntil,sunders,sunderUntil,press,mhNext,mhLast,ohNext,casting)
  if cdsAt <= t and gcd <= t then return 0 end
  if k2 and (gcd <= t) and (wishAt <= soon) and (rage >= cost[12328]) then return 12328 end
  if k3 and (foes > 1) and (form == 1) and (gcd <= t) and (sweepAt <= soon) and (rage >= cost[12723]) then return 12723 end
  if k13 and (rage < 60) and (gcd <= t) and (bloodAt <= soon) then return 2687 end
 end
 local function may(rage,press,form,battle,foes,execute)
  return (k1 and (form ~= 3)) or (k14 and (foes > 1) and press and (rage >= cost[20569])) or (k15 and not (foes > 1) and press and (rage >= cost[11567]))
 end
 return free,locked,majors,may
end
