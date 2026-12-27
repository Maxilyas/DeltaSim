// Any character in the reference: the text that DeltaSim writes for the pages of wowsims.com (X.fight, Exchange.lua), played with
// the list of priorities of the page of his class. Run from the WoWSims checkout with -tags=with_db (tools/setup_reference.sh).
//
//	RS_TRIALS=1000 RS_LIST=list.json RS_OUT=out.json ../bin/any_bench
//
// The list: [{"Token":"HUNTER","Style":"mm","Text":"{...}"}, ...]. A word of the text that the reference does not know stops
// everything. "List", the path of an .apl file without its two last words, plays another list of priorities than the one of the page. tests/any_check.py writes the list and reads the answer. RS_TRACE=7 prints fight 7 of the first of them line by line
// instead, the lines that hold one of the words of the command line. RS_WHEN=200 says how often each spell goes off, twenty seconds
// after twenty seconds, on the average of so many fights.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/balance"
	"github.com/wowsims/forever/sim/druid/feralcat"
	"github.com/wowsims/forever/sim/hunter"
	"github.com/wowsims/forever/sim/mage"
	"github.com/wowsims/forever/sim/paladin/retribution"
	"github.com/wowsims/forever/sim/priest"
	"github.com/wowsims/forever/sim/rogue"
	"github.com/wowsims/forever/sim/shaman/elemental"
	"github.com/wowsims/forever/sim/shaman/enhancement"
	"github.com/wowsims/forever/sim/siml"
	"github.com/wowsims/forever/sim/warlock"
	"github.com/wowsims/forever/sim/warrior/dps"
	"google.golang.org/protobuf/encoding/protojson"
)

type character struct{ Token, Style, Text, List string }
type answer struct {
	DPS, SD       float64
	Stats, Pseudo []float64
	Actions       map[string][6]float64 // casts, DPS, blows that land and critical strikes, ticks and theirs
	Mana          map[string][2]float64 // what each source gave, or cost: times and points
	Error         string
}

// The list of the page: a file of its own, a page that is one file, or the file of a build.
func apl(dir, name string) *proto.APLRotation { return core.GetAplRotation(dir+"/apls", name).Rotation }
func page(file string) *proto.APLRotation {
	f, err := siml.ReadFile(file)
	if err != nil {
		panic(err)
	}
	return f.Settings.Player.Rotation
}
func build(name string) *proto.APLRotation {
	raw, err := os.ReadFile("../../tools/kept/" + name + ".build.json")
	if err != nil {
		raw, err = os.ReadFile("ui/specs/warlock/dps/builds/" + name + ".build.json")
	}
	var file struct{ Player json.RawMessage }
	own := &proto.Player{}
	if err == nil {
		err = json.Unmarshal(raw, &file)
	}
	if err == nil {
		err = protojson.UnmarshalOptions{DiscardUnknown: true}.Unmarshal(file.Player, own)
	}
	if err != nil {
		panic(err)
	}
	return own.Rotation
}
func rotation(c character) *proto.APLRotation {
	if c.List != "" {
		return core.GetAplRotation(filepath.Dir(c.List), filepath.Base(c.List)).Rotation
	}
	name := func(names map[string]string) string {
		if v, ok := names[c.Style]; ok {
			return v
		}
		panic("no list for " + c.Token + " " + c.Style)
	}
	switch c.Token {
	case "ROGUE":
		// "slice" and "backstab" are the two switches of the page.
		r := apl("ui/specs/rogue/dps", "default")
		for _, v := range r.ValueVariables {
			switch v.Name {
			case "Use Slice and Dice":
				v.Value.GetConst().Val = strconv.FormatBool(strings.Contains(c.Style, "slice"))
			case "Use Backstab":
				v.Value.GetConst().Val = strconv.FormatBool(strings.Contains(c.Style, "backstab"))
			}
		}
		return r
	case "HUNTER":
		return apl("ui/specs/hunter/dps", name(map[string]string{"mm": "turret", "bm": "turret_hawk", "sv": "turret", "sv_melee": "melee", "sv_weave": "default"}))
	case "PALADIN":
		return apl("ui/specs/paladin/retribution", name(map[string]string{"unsealed_wrath": "default", "holy_shock": "holy_shock"}))
	case "WARRIOR":
		return apl("ui/specs/warrior/dps", name(map[string]string{"fury": "fury", "fury_2h": "fury_2h", "arms": "arms"}))
	case "MAGE":
		return apl("ui/specs/mage/dps", name(map[string]string{"arcane": "arcane", "arcaneFire": "arcaneFireFill", "frostfire": "ffb", "fire": "deepFire", "frost": "frost", "frostMana": "frost"}))
	case "PRIEST":
		return page("ui/specs/priest/dps/defaults.siml")
	case "WARLOCK":
		return build(name(map[string]string{"wrack": "aff_wrack", "ruin": "sm_ruin", "demoFire": "demo_fire_brand", "demoShadow": "demo_shadow_brand", "destruction": "destro"}))
	case "SHAMAN":
		if c.Style == "enhancement" {
			return page("ui/specs/shaman/enhancement/defaults.siml")
		}
		r := page("ui/specs/shaman/elemental/defaults.siml")
		if c.Style == "elemental_chain" {
			// The line of Chain Lightning names Lightning Mastery. Without this talent the reference drops the half of the
			// condition that it cannot read, and never casts the spell on a single target.
			for _, item := range r.PriorityList {
				if item.Action.GetCastSpell().GetSpellId().GetSpellId() == 10605 {
					item.Action.Condition = nil
				}
			}
		}
		return r
	case "DRUID":
		if c.Style == "cat" {
			return apl("ui/specs/druid/feralcat", "adaptive")
		}
		return page("ui/specs/druid/balance/defaults.siml")
	}
	panic("no such class: " + c.Token)
}
func collect(x *proto.UnitMetrics, prefix string, foes int, n, seconds float64, out map[string][6]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		}
		for _, m := range a.Targets {
			if m.Damage <= 0 || int(m.UnitIndex) >= foes {
				continue
			}
			v := out[prefix+key]
			v[0] += float64(m.Casts) / n
			v[1] += m.Damage / n / seconds
			// What lands, the critical strikes among it, then the same for the damage over time.
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			v[2] += float64(m.Hits+m.ResistedHits+m.PiercedHits+m.Glances+crits) / n
			v[3] += float64(crits) / n
			v[4] += float64(m.Ticks+m.ResistedTicks+m.PiercedTicks+ticks) / n
			v[5] += float64(ticks) / n
			out[prefix+key] = v
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+"/", foes, n, seconds, out)
	}
}

// How often each spell goes off in each twenty seconds of a fight, on the average of so many.
func when(raid *proto.Raid, enc *proto.Encounter, fights int) {
	line := regexp.MustCompile(`^\[(-?[\d.]+)\]\s+\[DeltaSim \(#1\)\]\s+Completed cast \{(\w+): (\d+)`)
	bins := int(enc.Duration/20) + 1
	seen := map[string][]float64{}
	for seed := 1; seed <= fights; seed++ {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: int64(seed), Debug: true}})
		for _, text := range strings.Split(r.Logs, "\n") {
			if m := line.FindStringSubmatch(text); m != nil {
				at, _ := strconv.ParseFloat(m[1], 64)
				key := m[2] + " " + m[3]
				if seen[key] == nil {
					seen[key] = make([]float64, bins)
				}
				seen[key][min(bins-1, int(max(0, at)/20))] += 1 / float64(fights)
			}
		}
	}
	for key, counts := range seen {
		fmt.Printf("%-16s", key)
		for _, v := range counts {
			fmt.Printf(" %5.2f", v)
		}
		fmt.Println()
	}
}
func play(c character, n int) (out answer) {
	defer func() {
		if r := recover(); r != nil {
			out = answer{Error: fmt.Sprint(r)}
		}
	}()
	s := &proto.IndividualSimSettings{}
	if err := (protojson.UnmarshalOptions{}).Unmarshal([]byte(c.Text), s); err != nil {
		return answer{Error: err.Error()}
	}
	p := s.Player
	p.Rotation = rotation(c)
	if c.Token == "ROGUE" {
		// His engine is held against fights with this reaction (tools/reference_test.go). A player's costs him half a percent at most.
		p.ReactionTimeMs, p.ReactionTimeMaxMs = 10, 0
	}
	// The blows of a boss, his size and what else a page keeps to itself.
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if stats.ErrorResult != "" {
		return answer{Error: stats.ErrorResult}
	}
	final := stats.RaidStats.Parties[0].Players[0].FinalStats
	if fights, _ := strconv.Atoi(os.Getenv("RS_WHEN")); fights > 0 {
		when(raid, s.Encounter, fights)
		return out
	}
	if seed, _ := strconv.ParseInt(os.Getenv("RS_TRACE"), 10, 64); seed > 0 {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: seed, Debug: true}})
		for _, line := range strings.Split(r.Logs, "\n") {
			keep := len(os.Args) < 2
			for _, word := range os.Args[1:] {
				keep = keep || strings.Contains(line, word)
			}
			if keep {
				fmt.Println(line)
			}
		}
		return out
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: luck()}})
	if r.Error != nil {
		return answer{Error: r.Error.Message}
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	out = answer{DPS: r.RaidMetrics.Dps.Avg, SD: r.RaidMetrics.Dps.Stdev, Stats: final.Stats, Pseudo: final.PseudoStats, Actions: map[string][6]float64{}, Mana: map[string][2]float64{}}
	collect(x, "", len(s.Encounter.Targets), float64(n), s.Encounter.Duration, out.Actions)
	for _, q := range x.Resources {
		if q.Type != proto.ResourceType_ResourceTypeMana {
			continue
		}
		key := strings.Join(strings.Fields(q.Id.String()), " ")
		v := out.Mana[key]
		v[0] += float64(q.Events) / float64(n)
		v[1] += q.ActualGain / float64(n)
		out.Mana[key] = v
	}
	return out
}

// Every case starts from one seed, so an average over many cases keeps its luck. RS_SEED=999 draws another one.
func luck() int64 {
	if seed, err := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64); err == nil {
		return seed
	}
	return 12345
}
func main() {
	rogue.RegisterRogue()
	hunter.RegisterHunter()
	retribution.RegisterRetributionPaladin()
	dps.RegisterDpsWarrior()
	mage.RegisterMage()
	priest.RegisterPriest()
	warlock.RegisterWarlock()
	elemental.RegisterElementalShaman()
	enhancement.RegisterEnhancementShaman()
	balance.RegisterBalanceDruid()
	feralcat.RegisterFeralCatDruid()
	common.RegisterAllEffects()
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 200
	}
	raw, err := os.ReadFile(os.Getenv("RS_LIST"))
	var list []character
	if err == nil {
		err = json.Unmarshal(raw, &list)
	}
	if err != nil {
		panic(err)
	}
	out := make([]answer, len(list))
	for i, c := range list {
		out[i] = play(c, n)
		if os.Getenv("RS_TRACE") != "" || os.Getenv("RS_WHEN") != "" {
			return
		}
	}
	text, err := json.Marshal(out)
	if err == nil {
		err = os.WriteFile(os.Getenv("RS_OUT"), text, 0644)
	}
	if err != nil {
		panic(err)
	}
}
