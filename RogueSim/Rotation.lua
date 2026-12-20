-- Generated from wowsims/forever 784897e1083b0a2cb0cc1bba9c969c92bdd29cf6 (MIT), tools/generate.py
local max = math.max
function RogueSimAPL(s)
 local c,t,en,cp = s.c,s.t,s.energy,s.cp
 local T = c.talents
 local v0 = c.useSnD -- Use Slice and Dice
 local v1 = c.backstab -- Use Backstab
 local v2 = c.stealth -- Start In Stealth
 local v3 = c.ambush -- Use Ambush Opener
 local v4 = c.expose -- Use Expose Armor
 local v5 = c.useVanishGarrote -- Use Vanish for Damage
 local v6 = c.ambushGhost -- Use Ambush with Ghostly
 local v7 = c.ambushVanish -- Use Ambush when Vanishing
 local v8 = c.prioSlice -- Prio Slice and Dice
 local v9 = (cp < 5) -- Current Points less than 5
 local v10 = ((max(0,s.sndUntil-t) <= 2) and v8) -- SnD Fall Imminent
 local v11 = (cp == 0) -- Current Points is 0
 local v12 = ((cp >= 1) or v8) -- Above SnD Point Threshold
 local v13 = (max(0,s.sndUntil-t) <= 0) -- At or Below SnD Clipping Threshold
 local v14 = (en >= 75) -- In Danger of Energy Capping
 local v15 = ((s.duration-t) <= 6) -- Fight About to End
 local v16 = (v4 and ((not (t < s.exposeUntil)) or (max(0,s.exposeUntil-t) <= 16))) -- Expose - Low Duration
 local v17 = ((cp == 5) and v16) -- Expose - Should Cast Check
 local v18 = (v4 and v16) -- Expose - Prevent Other Finishers
 local v19 = ((not c.known[1259812]) or (t < s.eurekaUntil) or (not (c.known[1259812] and t >= s.eurekaReady)) or ((c.known[1259812] and t >= s.eurekaReady) and (max(0,s.arReady-t) <= 120))) -- Gnome Eureka - Active or Not Ready
 local v20 = (c.known[1259812] and (c.known[1259812] and t >= s.eurekaReady) and ((not c.known[13750]) or (t < s.arUntil) or (max(0,s.arReady-t) > 120) or ((s.duration-t) < max(0,s.arReady-t)))) -- Gnome Eureka - Should Cast
 local v21 = (((T.BootKnife or 0) >= 5) or ((T.BootKnife or 0) >= 4) or ((T.BootKnife or 0) >= 3) or ((T.BootKnife or 0) >= 2) or (T.BootKnife ~= nil)) -- Boot Knife Known
 local v22 = ((T.DirtyDeeds or 0) >= 2) -- Dirty Deeds Known
 local v23 = ((max(0,s.garroteUntil-t) >= max(0,s.ghostReady-t)) and (en >= s:price(11269)) and (not v3) and v5 and (cp <= 3) and (not v10) and (t >= 1)) -- Ghostly - Use for Ambush
 local v24 = ((max(0,s.garroteUntil-t) >= 6) and (((max(0,s.garroteUntil-t) > 4) and (max(0,s.garroteUntil-t) < 21)) or (not v6))) -- Hemo+Ghostly - Check for Timers
 local v25 = ((not (t < s.garroteUntil)) and (en >= s:price(11290)) and v5 and (not v7) and v9 and (t >= 1)) -- Vanish - Garrote
 local v26 = ((max(0,s.garroteUntil-t) >= max(0,s.ghostReady-t)) and (en >= s:price(11269)) and v5 and v7 and (cp <= 3) and (t >= 1)) -- Vanish - Ambush
 local v27 = ((T.GhostlyStrike ~= nil) and (not (t < s.garroteUntil)) and (not (c.known[14278] and t >= s.ghostReady)) and (not (t < s.ghostUntil))) -- Vanish - Ghostly Missed
 if v4 then if v17 and s:cast(11198) then return true end end
 if (((v2 and v3 and (t == 0)) or (v5 and v7 and ((not (T.GhostlyStrike ~= nil)) or (max(0,s.garroteUntil-t) > 7)))) and v9) and s:cast(11269) then return true end
 if (((not v3) or (v5 and (not v7))) and v9 and (not (t < s.garroteUntil))) and s:cast(11290) then return true end
 if (v25 or v26 or v27) and s:cast(1857) then return true end
 if (((not (c.known[14278] and t >= s.ghostReady)) or (not (T.GhostlyStrike ~= nil))) and ((not (c.known[14183] and t >= s.premedReady)) or (not (T.Premeditation ~= nil))) and ((not (c.known[14177] and t >= s.cbReady)) or (not (T.ColdBlood ~= nil))) and ((not (c.known[13877] and t >= s.bfReady)) or (not (T.BladeFlurry ~= nil))) and (en <= 75) and (not (c.known[1329549] and t >= s.shankReady)) and ((not (T.DeathMark ~= nil)) or (t < s.ruptureUntil))) and s:cast(14185) then return true end
 if ((not c.known[13877]) or (t < s.bfUntil)) and s:cast(20572) then return true end
 if ((c.known[13877] and t >= s.bfReady) and c.known[20572]) and s:sequence(20572,13877) then return true end
 if ((t < s.sndUntil) or (t < s.markUntil)) and s:autoCooldowns() then return true end
 if true then if v20 and not (en >= 90) then return false end end
 if ((v21 and (cp <= 3) and (en <= 80)) or ((not v21) and (en <= 80))) and s:cast(1329549) then return true end
 if ((en <= 50) and (t < s.sndUntil) and (not c.known[1259799]) and (not c.known[20572])) and s:cast(13750) then return true end
 if ((c.known[13750] and t >= s.arReady) and (c.known[20572] and (c.known[20572] and t >= s.bloodFuryReady)) and (c.known[1259799] and (c.known[1259799] and t >= s.eluneReady)) and (t < s.sndUntil)) and s:sequence(20572,13750) then return true end
 if (not c.known[1259799]) and t<s.sndUntil and s:cast(13750) then return true end
 if ((c.known[13750] and t >= s.arReady) and (c.known[1259799] and t >= s.eluneReady) and (t < s.sndUntil)) and s:sequence(1259799,13750) then return true end
 if (max(0,s.arReady-t) >= 114.0) and s:cast(1259799) then return true end
 if v20 and s:cast(1259812) then return true end
 if ((not c.known[13877]) or (t < s.bfUntil)) and s:cast(-1) then return true end
 if ((((en <= 15) and (not (T.DeathMark ~= nil))) or (c.known[1259812] and (en <= 25) and (en <= 25)) or ((en <= 25) and (T.DeathMark ~= nil) and (max(0,s.garroteUntil-t) <= 5) and (max(0,s.ruptureUntil-t) <= 5)) or (((s.duration-t) <= 20) and (en <= 25))) and ((t < s.eurekaUntil) or (cp < 5) or v16 or (T.DeathMark ~= nil) or ((s.duration-t) <= 20))) and s:cast(7676) then return true end
 if (cp <= 3) and s:cast(14183) then return true end
 if ((cp >= 4) and (not v15)) and s:cast(1325758) then return true end
 if ((not c.ruptureMode and (((T.BloodSplatter ~= nil) or (T.Hemorrhage ~= nil)) and ((cp >= 4) or ((not (T.DeathMark ~= nil)) and (cp >= 3))) and (not (t < s.ruptureUntil)) and (not v15) and (not v18) and (not (T.FlawlessExecution ~= nil)))) or (c.ruptureMode==1 and cp>=4 and t>=s.ruptureUntil and not v15 and not v18)) and s:cast(11275) then return true end
 if (v13 and v12 and (not v15) and (not v18) and v0 and ((cp <= 3) or (not ((T.DeathMark or 0) >= 1)))) and s:cast(6774) then return true end
 if (((cp == 5) or ((T.Mutilate ~= nil) and (cp >= 4))) and (not v10) and (en >= s:price(11300)) and (not v18) and (not (t < s.eluneUntil))) and s:cast(14177) then return true end
 if (((not c.evisCP and ((cp >= 5) or ((cp >= 4) and v1) or ((cp >= 3) and (c.known[1241584] or v15)) or s.coldBlood)) or (c.evisCP and (cp >= c.evisCP or s.coldBlood or (v15 and cp >= 3)))) and (not v18) and ((not (T.DeathMark ~= nil)) or (T.FlawlessExecution ~= nil) or v15) and ((c.ruptureMode==2 or not (T.SerratedBlades ~= nil)) or (max(0,s.ruptureUntil-t) >= 3) or (T.FlawlessExecution ~= nil)) and (not v10)) and s:cast(11300) then return true end
 if (v9 and ((not false) or v22) and ((max(0,s.garroteUntil-t) <= 4) or ((max(0,s.garroteUntil-t) >= 21) and (max(0,s.hemoUntil-t) >= 2) and v6))) and s:cast(14278) then return true end
 if (v1 and (not (t < s.hemoUntil)) and v9) and s:cast(16511) then return true end
 if ((not (t < s.ghostUntil)) and v1 and v9 and ((not v10) or ((en > (s:price(6774) + s:price(11281))) and (not v10)) or (not v12) or v14 or v16) and v19) and s:cast(11281) then return true end
 if (v9 and ((not v10) or ((en > (s:price(6774) + s:price(1241584))) and (not v10)) or (not v12) or v14 or v16) and v19) and s:cast(1241584) then return true end
 if ((not v1) and (v9 or v14) and ((not v10) or ((en > (s:price(6774) + s:price(16511))) and (not v10)) or (not v12) or v14 or v16) and v19 and (v24 or (not (T.GhostlyStrike ~= nil)) or v14)) and s:cast(16511) then return true end
 if ((not c.known[1241584]) and (not c.known[16511]) and (not v1) and v9 and ((not v10) or ((en > (s:price(6774) + s:price(11294))) and (not v10)) or (not v12) or v14 or v16) and v19) and s:cast(11294) then return true end
 return false
end
