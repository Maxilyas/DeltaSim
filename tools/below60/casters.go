// WoWSims Forever asked for a class that casts below level 60 (tools/below60/casters.py builds it in a copy of the reference that accepts
// another level, and gives it its list).
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/balance"
	"github.com/wowsims/forever/sim/mage"
	"github.com/wowsims/forever/sim/priest"
	"github.com/wowsims/forever/sim/shaman/elemental"
	"github.com/wowsims/forever/sim/warlock"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Text, Rotation string // the text of X.fight (Exchange.lua), the list of priorities
	Armor          string // the armor that a Mage wears
	Lack           int    // the points of skill that he lacks with a wand
	N              int
	Seed           int64
	Trace          []string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

// For each action: casts, damage a second, hits, critical strikes, ticks, critical ticks, misses, a fight. The name of a companion goes
// before its own.
func collect(x *proto.UnitMetrics, who string, foes int, n, seconds float64, out map[string][7]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		} else if a.Id.Tag != 0 {
			key += "/" + strconv.Itoa(int(a.Id.Tag))
		}
		key = who + key
		v := out[key]
		for _, m := range a.Targets {
			v[0] += float64(m.Casts) / n
			if int(m.UnitIndex) >= foes {
				continue
			}
			v[1] += m.Damage / n / seconds
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits + m.BlockedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			v[2] += float64(m.Hits+m.ResistedHits+m.PiercedHits+crits) / n
			v[3] += float64(crits) / n
			v[4] += float64(m.Ticks+m.ResistedTicks+m.PiercedTicks+ticks) / n
			v[5] += float64(ticks) / n
			v[6] += float64(m.Misses) / n
		}
		if v[0]+v[1] > 0 {
			out[key] = v
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+" ", foes, n, seconds, out)
	}
}
func play(a ask) (out map[string]any) {
	defer func() {
		if r := recover(); r != nil {
			out = map[string]any{"error": fmt.Sprint(r)}
		}
	}()
	s := &proto.IndividualSimSettings{}
	must((protojson.UnmarshalOptions{}).Unmarshal([]byte(a.Text), s))
	p := s.Player
	p.Rotation = &proto.APLRotation{}
	must(protojson.Unmarshal([]byte(a.Rotation), p.Rotation))
	p.DistanceFromTarget = 5 // the creature runs to him
	if m := p.GetMage(); m != nil {
		m.Options.ClassOptions.DefaultMageArmor = proto.MageArmor(proto.MageArmor_value[a.Armor])
	}
	if a.Lack > 0 {
		p.WeaponSkills = append(p.WeaponSkills, &proto.WeaponSkillValue{Skill: proto.WeaponSkill_WeaponSkillWands, Value: core.CharacterLevel*5 - int32(a.Lack)})
	}
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if stats.ErrorResult != "" {
		return map[string]any{"error": stats.ErrorResult}
	}
	final := stats.RaidStats.Parties[0].Players[0].FinalStats
	if len(a.Trace) > 0 {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: a.Seed, Debug: true}})
		for _, line := range strings.Split(r.Logs, "\n") {
			for _, word := range a.Trace {
				if strings.Contains(line, word) {
					fmt.Println(line)
					break
				}
			}
		}
		return nil
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: int32(a.N), RandomSeed: a.Seed}})
	if r.Error != nil {
		return map[string]any{"error": r.Error.Message}
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	actions := map[string][7]float64{}
	collect(x, "", len(s.Encounter.Targets), float64(a.N), s.Encounter.Duration, actions)
	all := r.RaidMetrics.Dps // his companion with him
	return map[string]any{"dps": all.Avg, "sd": all.Stdev, "by": actions, "stats": final.Stats, "pseudo": final.PseudoStats}
}
func main() {
	common.RegisterAllEffects()
	mage.RegisterMage()
	priest.RegisterPriest()
	warlock.RegisterWarlock()
	elemental.RegisterElementalShaman()
	balance.RegisterBalanceDruid()
	raw, err := os.ReadFile(os.Args[1])
	must(err)
	var list []ask
	must(json.Unmarshal(raw, &list))
	out := make([]map[string]any, len(list))
	for i, a := range list {
		out[i] = play(a)
	}
	raw, err = json.Marshal(out)
	must(err)
	if len(os.Args) > 2 {
		must(os.WriteFile(os.Args[2], raw, 0644))
	} else {
		fmt.Println(string(raw))
	}
}
