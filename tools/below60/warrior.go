// WoWSims Forever asked for a Warrior below level 60, alone in front of a creature that strikes him (tools/below60/warrior.py builds
// it in a copy of the reference that accepts another level, and gives it its list).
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
	"github.com/wowsims/forever/sim/warrior/dps"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Text, Rotation string         // the text of X.fight (Exchange.lua), the list of priorities
	Ids            map[string]int // the rank of this level for each technique that the list names
	Hidden         map[string]bool // the groups of the list that are off
	Front          bool
	Blow           float64 // what the creature strikes for on average, every two seconds
	Lack           [2]float64
	Rage           float64
	Bloodrage      string // how often it is ready as the fight starts
	N              int
	Seed           int64
	Trace          []string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

var spell = regexp.MustCompile(`"spellId":\s*(\d+)`)

func rotation(a ask) *proto.APLRotation {
	text := spell.ReplaceAllStringFunc(a.Rotation, func(s string) string {
		if to, ok := a.Ids[spell.FindStringSubmatch(s)[1]]; ok {
			return `"spellId":` + strconv.Itoa(to)
		}
		return s
	})
	out := &proto.APLRotation{}
	must(protojson.Unmarshal([]byte(text), out))
	for _, item := range out.PriorityList {
		if g := item.Action.GetGroupReference(); g != nil && a.Hidden[g.GroupName] {
			item.Hide = true
		}
	}
	return out
}
func collect(x *proto.UnitMetrics, foes int, n, seconds float64, out map[string][]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		}
		for _, m := range a.Targets {
			if int(m.UnitIndex) >= foes {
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
	options := p.GetDpsWarrior().Options.ClassOptions
	options.DefaultStance = proto.WarriorStance_WarriorStanceBattle
	options.StartingRage = a.Rage
	os.Setenv("RS_BLOODRAGE", a.Bloodrage)
	if a.Lack != [2]float64{} {
		p.BonusStats = &proto.UnitStats{Stats: make([]float64, 60), PseudoStats: make([]float64, 60)}
		p.BonusStats.PseudoStats[proto.PseudoStat_PseudoStatMainHandWeaponSkill] = -a.Lack[0]
		p.BonusStats.PseudoStats[proto.PseudoStat_PseudoStatOffHandWeaponSkill] = -a.Lack[1]
	}
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		// A fifth on each side of the average blow, no attack power beside it.
		whole.Stats[proto.Stat_StatAttackPower] = 0
		whole.SwingSpeed, whole.DamageSpread, whole.MinBaseDamage = 2, 0.5, .8*a.Blow
		s.Encounter.Targets[i] = whole
	}
	s.Encounter.ExecuteProportion_20 = .12 // an eighth of the time under a fifth of its health (WarriorCombat.lua, lowFrom)
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	if a.Front && a.Blow > 0 {
		raid.Tanks = []*proto.UnitReference{{Type: proto.UnitReference_Player, Index: 0}}
	}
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
	actions, rage := map[string][]float64{}, map[string][2]float64{}
	n := float64(a.N)
	collect(x, len(s.Encounter.Targets), n, s.Encounter.Duration, actions)
	for _, q := range x.Resources {
		if q.Type != proto.ResourceType_ResourceTypeRage {
			continue
		}
		key := strings.Join(strings.Fields(q.Id.String()), " ")
		v := rage[key]
		v[0] += float64(q.Events) / n
		v[1] += q.ActualGain / n
		rage[key] = v
	}
	f := final
	return map[string]any{"dps": x.Dps.Avg, "sd": x.Dps.Stdev, "by": actions, "rage": rage,
		"stats": []float64{f.Stats[proto.Stat_StatStrength], f.Stats[proto.Stat_StatAgility], f.Stats[proto.Stat_StatAttackPower], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHitPercent],
			f.PseudoStats[proto.PseudoStat_PseudoStatSpellHitPercent], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeCritPercent], f.PseudoStats[proto.PseudoStat_PseudoStatSpellCritPercent], f.PseudoStats[proto.PseudoStat_PseudoStatExpertisePercent],
			f.Stats[proto.Stat_StatArmorPenetration], f.Stats[proto.Stat_StatPhysicalDamage], 1 + f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHastePercent]/100, f.Stats[proto.Stat_StatHealth],
			f.PseudoStats[proto.PseudoStat_PseudoStatDodgePercent], f.PseudoStats[proto.PseudoStat_PseudoStatParryPercent], f.PseudoStats[proto.PseudoStat_PseudoStatBlockPercent]}}
}
func main() {
	common.RegisterAllEffects()
	dps.RegisterDpsWarrior()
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
