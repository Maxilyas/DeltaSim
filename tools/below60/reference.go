// WoWSims Forever asked for a Rogue at any level: the text that DeltaSim writes for the pages of wowsims.com (X.fight,
// Exchange.lua), with a list of priorities. tools/below60/reference.py builds it in a copy of the reference that accepts another
// level, and gives it its list.
//
//	RS_LEVEL=40 RS_STR=55 RS_AGI=84 RS_STA=52 RS_AP=60 RS_HP=703 RS_CRITAGI=0.0556 below list.json out.json
//
// RS_TRACE=7 prints fight 7 of the first of them line by line instead, the lines that hold one of the words that follow.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"runtime/debug"
	"strconv"
	"strings"

	"github.com/wowsims/forever/assets/database"
	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/rogue"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Text, Rotation string
	Front, Turns   bool       // in front of the target, or as soon as he has opened from stealth
	Lack           [2]float64 // points of skill that each hand lacks
	N              int32
	Seed           int64
}
type answer struct {
	DPS, SD float64
	Stats   []float64            // strength, agility, attack power, hit, spell hit, crit, spell crit, expertise, armor penetration, flat damage, haste, health
	Actions map[string][]float64 // damage a second, casts, hits, crits, glances, blocks, misses, dodges, parries, ticks and their crits
	Error   string `json:",omitempty"`
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}
func collect(prefix string, x *proto.UnitMetrics, foes int, n, seconds float64, out map[string][]float64) {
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
			if out[prefix+key] == nil {
				out[prefix+key] = make([]float64, len(row))
			}
			for i, v := range row {
				out[prefix+key][i] += v
			}
		}
	}
	for _, pet := range x.Pets {
		collect(pet.Name+"/", pet, foes, n, seconds, out)
	}
}
func play(a ask, trace int64) (out answer) {
	defer func() {
		if r := recover(); r != nil {
			out = answer{Error: fmt.Sprint(r)}
		}
	}()
	s := &proto.IndividualSimSettings{}
	must(protojson.UnmarshalOptions{}.Unmarshal([]byte(a.Text), s))
	p := s.Player
	p.Rotation = core.APLRotationFromJsonString(a.Rotation)
	p.ReactionTimeMs, p.ReactionTimeMaxMs = 10, 0
	p.InFrontOfTarget = a.Front || a.Turns
	os.Setenv("RS_TURNS", map[bool]string{true: "1", false: ""}[a.Turns])
	if a.Lack != [2]float64{} {
		p.BonusStats = &proto.UnitStats{Stats: make([]float64, 60), PseudoStats: make([]float64, 60)}
		p.BonusStats.PseudoStats[proto.PseudoStat_PseudoStatMainHandWeaponSkill] = -a.Lack[0]
		p.BonusStats.PseudoStats[proto.PseudoStat_PseudoStatOffHandWeaponSkill] = -a.Lack[1]
	}
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		whole.MinBaseDamage = 1
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	sheet := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if sheet.ErrorResult != "" {
		return answer{Error: sheet.ErrorResult}
	}
	f := sheet.RaidStats.Parties[0].Players[0].FinalStats
	options := &proto.SimOptions{Iterations: a.N, RandomSeed: a.Seed}
	if trace > 0 {
		options = &proto.SimOptions{Iterations: 1, RandomSeed: trace, Debug: true}
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: options})
	if r.Error != nil {
		return answer{Error: r.Error.Message}
	}
	if trace > 0 {
		for _, line := range strings.Split(r.Logs, "\n") {
			keep := len(os.Args) < 4
			for _, word := range os.Args[min(3, len(os.Args)):] {
				keep = keep || strings.Contains(line, word)
			}
			if keep {
				fmt.Println(line)
			}
		}
		return
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	out = answer{DPS: r.RaidMetrics.Dps.Avg, SD: r.RaidMetrics.Dps.Stdev, Actions: map[string][]float64{}}
	out.Stats = []float64{f.Stats[proto.Stat_StatStrength], f.Stats[proto.Stat_StatAgility], f.Stats[proto.Stat_StatAttackPower], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHitPercent],
		f.PseudoStats[proto.PseudoStat_PseudoStatSpellHitPercent], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeCritPercent], f.PseudoStats[proto.PseudoStat_PseudoStatSpellCritPercent],
		f.PseudoStats[proto.PseudoStat_PseudoStatExpertisePercent], f.Stats[proto.Stat_StatArmorPenetration], f.Stats[proto.Stat_StatPhysicalDamage], 1 + f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHastePercent]/100, f.Stats[proto.Stat_StatHealth]}
	collect("", x, len(s.Encounter.Targets), float64(a.N), s.Encounter.Duration, out.Actions)
	return out
}
func main() {
	debug.SetGCPercent(800)
	common.RegisterAllEffects()
	rogue.RegisterRogue()
	if os.Args[1] == "effects" {
		// The pieces and the enchants whose effect the reference plays.
		var items, enchants []int32
		db := database.Load()
		for _, item := range db.Items {
			if core.HasItemEffect(item.Id) {
				items = append(items, item.Id)
			}
		}
		for _, enchant := range db.Enchants {
			if core.HasEnchantEffect(enchant.EffectId) {
				enchants = append(enchants, enchant.EffectId)
			}
		}
		raw, err := json.Marshal(map[string][]int32{"items": items, "enchants": enchants})
		must(err)
		fmt.Println(string(raw))
		return
	}
	raw, err := os.ReadFile(os.Args[1])
	must(err)
	var list []ask
	must(json.Unmarshal(raw, &list))
	if trace, _ := strconv.ParseInt(os.Getenv("RS_TRACE"), 10, 64); trace > 0 {
		if x := play(list[0], trace); x.Error != "" {
			panic(x.Error)
		}
		return
	}
	out := make([]answer, len(list))
	for i, a := range list {
		out[i] = play(a, 0)
	}
	raw, err = json.Marshal(out)
	must(err)
	must(os.WriteFile(os.Args[2], raw, 0644))
}
