// WoWSims Forever asked for a Druid who fights as a cat below level 60, alone in front of a creature (tools/below60/cat.py builds it in a
// copy of the reference that accepts another level). The list is the only one of his page, with the ranks of his level.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"regexp"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/feralcat"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Text  string         // the text of X.fight (Exchange.lua)
	Ids   map[string]int // the rank of this level for each technique that the list names
	Drop  []string       // the words of the lines that the beta does not have
	Front bool
	N     int
	Seed  int64
	Trace []string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

var spell = regexp.MustCompile(`"spellId":\s*(\d+)`)

func rotation(a ask) *proto.APLRotation {
	raw, err := protojson.Marshal(core.GetAplRotation("ui/specs/druid/feralcat/apls", "adaptive").Rotation)
	must(err)
	text := spell.ReplaceAllStringFunc(string(raw), func(s string) string {
		if to, ok := a.Ids[spell.FindStringSubmatch(s)[1]]; ok {
			return `"spellId":` + strconv.Itoa(to)
		}
		return s
	})
	out := &proto.APLRotation{}
	must(protojson.Unmarshal([]byte(text), out))
	out.PrepullActions = nil // the creature is on him: neither Prowl nor Dash
	kept := out.PriorityList[:0]
	for _, item := range out.PriorityList {
		line, err := protojson.Marshal(item.Action)
		must(err)
		left := strings.ReplaceAll(string(line), " ", "")
		drop := false
		for _, word := range a.Drop {
			drop = drop || strings.Contains(left, word)
		}
		if !drop {
			kept = append(kept, item)
		}
	}
	out.PriorityList = kept
	return out
}
func collect(x *proto.UnitMetrics, foes int, n, seconds float64, out map[string][]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		} else if a.Id.Tag != 0 {
			key += "/" + strconv.Itoa(int(a.Id.Tag))
		}
		for _, m := range a.Targets {
			if int(m.UnitIndex) >= foes && m.Damage > 0 {
				continue
			}
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits + m.BlockedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			row := []float64{m.Damage / seconds, float64(m.Casts), float64(m.Hits + m.ResistedHits + m.PiercedHits), float64(crits), float64(m.Glances), float64(m.Blocks), float64(m.Misses), float64(m.Dodges), float64(m.Parries),
				float64(m.Ticks + m.ResistedTicks + m.PiercedTicks + ticks), float64(ticks)}
			some := false
			for i := range row {
				row[i] /= n
				some = some || row[i] != 0
			}
			if !some {
				continue
			}
			if out[key] == nil {
				out[key] = make([]float64, len(row))
			}
			for i, v := range row {
				out[key][i] += v
			}
		}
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
	p.Rotation = rotation(a)
	p.InFrontOfTarget = a.Front
	p.DistanceFromTarget = 5
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily, whole.BleedImmune = t.Level, t.MobType, t.CreatureFamily, t.BleedImmune
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if stats.ErrorResult != "" {
		return map[string]any{"error": stats.ErrorResult}
	}
	f := stats.RaidStats.Parties[0].Players[0].FinalStats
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
	actions, mana := map[string][]float64{}, map[string]float64{}
	n := float64(a.N)
	collect(x, len(s.Encounter.Targets), n, s.Encounter.Duration, actions)
	for _, q := range x.Resources {
		if q.Type == proto.ResourceType_ResourceTypeMana {
			mana[strings.Join(strings.Fields(q.Id.String()), " ")] += q.ActualGain / n
		}
	}
	return map[string]any{"dps": x.Dps.Avg, "sd": x.Dps.Stdev, "by": actions, "mana": mana,
		"stats": []float64{f.Stats[proto.Stat_StatStrength], f.Stats[proto.Stat_StatAgility], f.Stats[proto.Stat_StatIntellect], f.Stats[proto.Stat_StatSpirit], f.Stats[proto.Stat_StatMana], f.Stats[proto.Stat_StatAttackPower], f.Stats[proto.Stat_StatHealth],
			f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHitPercent], f.PseudoStats[proto.PseudoStat_PseudoStatSpellHitPercent], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeCritPercent], f.PseudoStats[proto.PseudoStat_PseudoStatSpellCritPercent],
			1 + f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHastePercent]/100, f.PseudoStats[proto.PseudoStat_PseudoStatExpertisePercent]}}
}
func main() {
	common.RegisterAllEffects()
	feralcat.RegisterFeralCatDruid()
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
