-- Generated from wowsims/forever 55cd345487e2d4b3d993e616439817c986850e3b (MIT), tools/rotation.py
function DeltaSimAPL(c,cast,sequence,price,cooldowns)
 local T,known = c.talents,c.known
 local c11198 = cast[11198]
 local c11269 = cast[11269]
 local c11290 = cast[11290]
 local c1857 = cast[1857]
 local c14278 = cast[14278]
 local c14185 = cast[14185]
 local c14183 = cast[14183]
 local c14177 = cast[14177]
 local c1329549 = cast[1329549]
 local c20572 = cast[20572]
 local c13750 = cast[13750]
 local c1259799 = cast[1259799]
 local c1259812 = cast[1259812]
 local cPotion = cast[-1]
 local c7676 = cast[7676]
 local c1325758 = cast[1325758]
 local c11275 = cast[11275]
 local c6774 = cast[6774]
 local c11300 = cast[11300]
 local c1241584 = cast[1241584]
 local c16511 = cast[16511]
 local c11281 = cast[11281]
 local c11294 = cast[11294]
 local k1 = c11198 and c.expose
 local k2 = c.stealth and c.ambush
 local k3 = c.useVanishGarrote and c.ambushVanish
 local k4 = T.GhostlyStrike ~= nil
 local k5 = (c11290 and (not c.ambush or (c.useVanishGarrote and not c.ambushVanish)))
 local k6 = c.useVanishGarrote and not c.ambushVanish
 local k7 = T.Premeditation ~= nil
 local k8 = T.ColdBlood ~= nil
 local k9 = T.BladeFlurry ~= nil
 local k10 = known[13877]
 local k11 = T.DeathMark ~= nil
 local k12 = known[20572] and known[13877]
 local k13 = (((T.BootKnife or 0) >= 5) or ((T.BootKnife or 0) >= 4) or ((T.BootKnife or 0) >= 3) or ((T.BootKnife or 0) >= 2) or (T.BootKnife ~= nil))
 local k14 = c13750 and not known[1259799] and not known[20572]
 local k15 = known[20572] and known[13750] and known[1259799]
 local k16 = c13750 and not known[1259799]
 local k17 = known[1259799] and known[13750]
 local k18 = (not c.ruptureMode and ((T.BloodSplatter ~= nil) or (T.Hemorrhage ~= nil)) and not (T.FlawlessExecution ~= nil))
 local k19 = c.ruptureMode==1
 local k20 = c6774 and c.useSnD
 local k21 = ((T.DeathMark or 0) >= 1)
 local k22 = T.Mutilate ~= nil
 local k23 = (not (T.DeathMark ~= nil) or (T.FlawlessExecution ~= nil))
 local k24 = c.evisCP
 local k25 = c.backstab
 local k26 = (c.ruptureMode==2 or not (T.SerratedBlades ~= nil) or (T.FlawlessExecution ~= nil))
 local k27 = c.ambushGhost
 local k28 = c16511 and c.backstab
 local k29 = c11281 and c.backstab
 local k30 = c16511 and not c.backstab
 local k31 = c11294 and not known[1241584] and not known[16511] and not c.backstab
 local k32 = c.prioSlice
 local k33 = c.expose
 -- One pass of the priority list. True after a cast: look again.
 local function free(t,en,cp,left,coldBlood,sndUntil,bfUntil,markUntil,exposeUntil,garroteUntil,ruptureUntil,hemoUntil,ghostUntil,arUntil,eluneUntil,eurekaUntil,bfReady,arReady,bloodFuryReady,eluneReady,eurekaReady,shankReady,cbReady,premedReady,ghostReady)
  local v9 = (cp < 5) -- Current Points less than 5
  local v10 = (k32 and (sndUntil-t <= 2)) -- SnD Fall Imminent
  local v12 = (k32 or (cp >= 1)) -- Above SnD Point Threshold
  local v14 = (en >= 75) -- In Danger of Energy Capping
  local v15 = (left <= 6) -- Fight About to End
  local v16 = (k33 and (not (t < exposeUntil) or (exposeUntil-t <= 16))) -- Expose - Low Duration
  local v18 = (k33 and v16) -- Expose - Prevent Other Finishers
  local v19 = (not c1259812 or (t < eurekaUntil) or not (c1259812 and (eurekaReady-t <= .4)) or (c1259812 and (eurekaReady-t <= .4) and (arReady-t <= 120))) -- Gnome Eureka - Active or Not Ready
  local v20 = (c1259812 and (eurekaReady-t <= .4) and (not c13750 or (t < arUntil) or (arReady-t > 120) or (left < arReady-t))) -- Gnome Eureka - Should Cast
  if k1 and ((cp == 5) and v16) and c11198() then return true end
  if c11269 and ((k2 and (t == 0)) or (k3 and (not k4 or (garroteUntil-t > 7)))) and v9 and c11269() then return true end
  if k5 and v9 and not (t < garroteUntil) and c11290() then return true end
  if c1857 and ((k6 and not (t < garroteUntil) and (en >= price(11290)) and v9 and (t >= 1)) or (k3 and (ghostReady <= t or garroteUntil-t >= ghostReady-t) and (en >= price(11269)) and (cp <= 3) and (t >= 1)) or (k4 and not (t < garroteUntil) and not (c14278 and (ghostReady-t <= .4)) and not (t < ghostUntil))) and c1857() then return true end
  if c14185 and (not k4 or not (c14278 and (ghostReady-t <= .4))) and (not k7 or not (c14183 and (premedReady-t <= .4))) and (not k8 or not (c14177 and (cbReady-t <= .4))) and (not k9 or not (k10 and (bfReady-t <= .4))) and (en <= 75) and not (c1329549 and (shankReady-t <= .4)) and (not k11 or (t < ruptureUntil)) and c14185() then return true end
  if c20572 and (not k10 or (t < bfUntil)) and c20572() then return true end
  if k12 and (bfReady-t <= .4) and sequence(20572,13877) then return true end
  if ((t < sndUntil) or (t < markUntil)) and cooldowns() then return true end
  if v20 and not (en >= 90) then return false end
  if c1329549 and ((k13 and (cp <= 3) and (en <= 80)) or (not k13 and (en <= 80))) and c1329549() then return true end
  if k14 and (en <= 50) and (t < sndUntil) and c13750() then return true end
  if k15 and (arReady-t <= .4) and (bloodFuryReady-t <= .4) and (eluneReady-t <= .4) and (t < sndUntil) and sequence(20572,13750) then return true end
  if k16 and (t < sndUntil) and c13750() then return true end
  if k17 and (arReady-t <= .4) and (eluneReady-t <= .4) and (t < sndUntil) and sequence(1259799,13750) then return true end
  if c1259799 and (arReady-t >= 114.0) and c1259799() then return true end
  if c1259812 and v20 and c1259812() then return true end
  if cPotion and (not k10 or (t < bfUntil)) and cPotion() then return true end
  if c7676 and ((not k11 and (en <= 15)) or (c1259812 and (en <= 25)) or (k11 and (en <= 25) and (garroteUntil-t <= 5) and (ruptureUntil-t <= 5)) or ((left <= 20) and (en <= 25))) and (k11 or (t < eurekaUntil) or (cp < 5) or v16 or (left <= 20)) and c7676() then return true end
  if c14183 and (cp <= 3) and c14183() then return true end
  if c1325758 and (cp >= 4) and not v15 and c1325758() then return true end
  if c11275 and ((k18 and ((cp >= 4) or (not k11 and (cp >= 3))) and not (t < ruptureUntil) and not v15 and not v18) or (k19 and (cp>=4 and t>=ruptureUntil) and not v15 and not v18)) and c11275() then return true end
  if k20 and (sndUntil-t <= 0) and v12 and not v15 and not v18 and (not k21 or (cp <= 3)) and c6774() then return true end
  if c14177 and ((cp == 5) or (k22 and (cp >= 4))) and not v10 and (en >= price(11300)) and not v18 and not (t < eluneUntil) and c14177() then return true end
  if c11300 and not v18 and (k23 or v15) and not v10 and ((not k24 and ((cp >= 5) or (k25 and (cp >= 4)) or ((cp >= 3) and (c1241584 or v15)) or coldBlood)) or (k24 and ((cp >= k24) or coldBlood or (v15 and (cp >= 3))))) and (k26 or (ruptureUntil-t >= 3)) and c11300() then return true end
  if c14278 and v9 and ((garroteUntil-t <= 4) or (k27 and (garroteUntil-t >= 21) and (hemoUntil-t >= 2))) and c14278() then return true end
  if k28 and not (t < hemoUntil) and v9 and c16511() then return true end
  if k29 and not (t < ghostUntil) and v9 and (not v10 or ((en > (price(6774) + price(11281))) and not v10) or not v12 or v14 or v16) and v19 and c11281() then return true end
  if c1241584 and v9 and (not v10 or ((en > (price(6774) + price(1241584))) and not v10) or not v12 or v14 or v16) and v19 and c1241584() then return true end
  if k30 and (v9 or v14) and (not v10 or ((en > (price(6774) + price(16511))) and not v10) or not v12 or v14 or v16) and v19 and (not k4 or ((garroteUntil-t >= 6) and (not k27 or ((garroteUntil-t > 4) and (garroteUntil-t < 21)))) or v14) and c16511() then return true end
  if k31 and v9 and (not v10 or ((en > (price(6774) + price(11294))) and not v10) or not v12 or v14 or v16) and v19 and c11294() then return true end
  return false
 end
 -- The same list while the global cooldown runs: the spells that ignore it.
 local function locked(t,en,cp,left,coldBlood,sndUntil,bfUntil,markUntil,exposeUntil,garroteUntil,ruptureUntil,hemoUntil,ghostUntil,arUntil,eluneUntil,eurekaUntil,bfReady,arReady,bloodFuryReady,eluneReady,eurekaReady,shankReady,cbReady,premedReady,ghostReady)
  local v10 = (k32 and (sndUntil-t <= 2)) -- SnD Fall Imminent
  local v16 = (k33 and (not (t < exposeUntil) or (exposeUntil-t <= 16))) -- Expose - Low Duration
  local v18 = (k33 and v16) -- Expose - Prevent Other Finishers
  local v20 = (c1259812 and (eurekaReady-t <= .4) and (not c13750 or (t < arUntil) or (arReady-t > 120) or (left < arReady-t))) -- Gnome Eureka - Should Cast
  if c20572 and (not k10 or (t < bfUntil)) and c20572() then return true end
  if ((t < sndUntil) or (t < markUntil)) and cooldowns(true) then return true end
  if v20 and not (en >= 90) then return false end
  if c1259799 and (arReady-t >= 114.0) and c1259799() then return true end
  if c1259812 and v20 and c1259812() then return true end
  if cPotion and (not k10 or (t < bfUntil)) and cPotion() then return true end
  if c14183 and (cp <= 3) and c14183() then return true end
  if c14177 and ((cp == 5) or (k22 and (cp >= 4))) and not v10 and (en >= price(11300)) and not v18 and not (t < eluneUntil) and c14177() then return true end
  return false
 end
 return free,locked
end
