// Offline reference runner for the healers: Priest, Paladin, Shaman and Druid. Run from the WoWSims checkout with -tags=with_db.
//
//	../bin/heal_bench cases.json refs.json                plays every case and writes what each one healed
//	../bin/heal_bench cases.json trace <name> [words...]  one fight line by line, the lines that hold one of the words.
//	    TRACE_SEED picks the fight.
//
// A case holds what the reference reads: the whole player as its pages save it (talents, pieces, list, drinks), the buffs of
// the raid and of the party, how many people can be healed (group: 1 is somebody else alone, 5 a whole party with the healer in it),
// the length of the fight. python tests/heal_check.py cases writes them, with the list that DeltaSim plays: which spells, in
// which order, and when the healer keeps his mana. The dummies of the reference never lose health and never say when they are full:
// what comes out is what the spells can heal, shields included, not what a fight would have asked for.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	druid "github.com/wowsims/forever/sim/druid/restoration"
	"github.com/wowsims/forever/sim/paladin/holy"
	priest "github.com/wowsims/forever/sim/priest/healer"
	shaman "github.com/wowsims/forever/sim/shaman/restoration"
	"google.golang.org/protobuf/encoding/protojson"
	goproto "google.golang.org/protobuf/proto"
)

type sample struct {
	Name                string
	N, Group            int
	Duration, Variation float64
	Player, Raid, Party json.RawMessage
}
type action struct {
	Casts, Healing, Shielding, Hits, Crits, Ticks, CritTicks float64
}
type result struct {
	Name, Revision string
	N              int
	HPS, SD        float64 // healing and shields, a second
	Stats, Pseudo  []float64
	Sets           []string          `json:",omitempty"`
	Actions        map[string]action // of one fight, by spell: what is healed a second
	Mana           map[string]float64
}

func setting(name string) int64 { v, _ := strconv.ParseInt(os.Getenv(name), 10, 64); return v }
func check(err error) {
	if err != nil {
		panic(err)
	}
}
func parse(raw json.RawMessage, into goproto.Message) {
	if len(raw) > 0 {
		check(protojson.UnmarshalOptions{DiscardUnknown: true}.Unmarshal(raw, into))
	}
}
func fight(s sample) (*proto.Raid, *proto.Encounter) {
	p, rb, pb := &proto.Player{}, &proto.RaidBuffs{}, &proto.PartyBuffs{}
	parse(s.Player, p)
	parse(s.Raid, rb)
	parse(s.Party, pb)
	raid := core.SinglePlayerRaidProto(p, pb, rb, &proto.Debuffs{})
	raid.TargetDummies = max(1, int32(s.Group)-1)
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration, enc.DurationVariation = s.Duration, s.Variation
	return raid, enc
}
func key(id *proto.ActionID) string {
	name := strconv.Itoa(int(id.GetSpellId()))
	if name == "0" {
		name = strings.Join(strings.Fields(id.String()), " ")
	}
	if id.GetTag() != 0 {
		name += "/" + strconv.Itoa(int(id.GetTag()))
	}
	return name
}

func main() {
	if len(os.Args) < 3 {
		panic("heal_bench cases.json refs.json, or heal_bench cases.json trace name")
	}
	priest.RegisterHealerPriest()
	holy.RegisterHolyPaladin()
	shaman.RegisterRestorationShaman()
	druid.RegisterRestorationDruid()
	common.RegisterAllEffects()
	var cases []sample
	raw, err := os.ReadFile(os.Args[1])
	check(err)
	check(json.Unmarshal(raw, &cases))
	if os.Args[2] == "trace" {
		for _, s := range cases {
			if s.Name != os.Args[3] {
				continue
			}
			raid, enc := fight(s)
			r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: max(1, setting("TRACE_SEED")), Debug: true}})
			if r.Error != nil {
				panic(r.Error)
			}
			for _, line := range strings.Split(r.Logs, "\n") {
				keep := len(os.Args) == 4
				for _, w := range os.Args[4:] {
					keep = keep || strings.Contains(line, w)
				}
				if keep {
					fmt.Println(line)
				}
			}
		}
		return
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	check(err)
	var output []result
	for _, s := range cases {
		raid, enc := fight(s)
		stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(s.N), RandomSeed: 12345}})
		if r.Error != nil {
			panic(s.Name + ": " + r.Error.String())
		}
		one := r.RaidMetrics.Parties[0].Players[0]
		row := result{Name: s.Name, Revision: strings.TrimSpace(string(hash)), N: s.N, HPS: one.Hps.Avg, SD: one.Hps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats,
			Sets: stats.Sets, Actions: map[string]action{}, Mana: map[string]float64{}}
		n := float64(s.N)
		for _, a := range one.Actions {
			v := row.Actions[key(a.Id)]
			for _, m := range a.Targets {
				v.Casts += float64(m.Casts) / n
				v.Healing += m.Healing / n / s.Duration
				v.Shielding += m.Shielding / n / s.Duration
				v.Hits += float64(m.Hits) / n
				v.Crits += float64(m.Crits) / n
				v.Ticks += float64(m.Ticks) / n
				v.CritTicks += float64(m.CritTicks) / n
			}
			if v != (action{}) {
				row.Actions[key(a.Id)] = v
			}
		}
		for _, a := range one.Resources {
			if a.Type == proto.ResourceType_ResourceTypeMana && a.ActualGain > 0 {
				row.Mana[key(a.Id)] += a.ActualGain / n
			}
		}
		fmt.Printf("%s %.1f (%.1f)\n", s.Name, row.HPS, row.SD)
		output = append(output, row)
	}
	text, err := json.MarshalIndent(output, "", " ")
	check(err)
	check(os.WriteFile(os.Args[2], append(text, '\n'), 0644))
}
