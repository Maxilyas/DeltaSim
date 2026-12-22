// Offline reference runner for the Warrior who deals damage. Run from the WoWSims checkout with -tags=with_db,
// as tools/class_bench.go: go run -tags=with_db <this file>, or build it once (tools/setup_reference.sh).
//
//	RS_TRIALS=5000 warrior_bench                       -> tests/warrior_refs.json
//	RS_TRIALS=5000 RS_VARIATION=5 warrior_bench        -> tests/warrior_varied_refs.json
//	RS_TRIALS=5000 RS_TARGETS=1,2,3,4,5,8 warrior_bench -> tests/warrior_multi_refs.json
//	RS_TRIALS=5000 RS_HABITS=1 warrior_bench           -> tests/warrior_habits_refs.json
//	RS_TRIALS=5000 RS_PIECES=1 warrior_bench          -> tests/warrior_pieces_refs.json
//	RS_TRIALS=5000 RS_TALENTS=1 warrior_bench         -> tests/warrior_talents_refs.json
//	RS_SETS=1 warrior_bench                            -> tests/warrior_sets.json, the plain statistics of item sets
//
// RS_ONLY=fury keeps one build and RS_OUT writes elsewhere while a rule is being worked on. RS_TRACE=1 prints one
// fight instead, line by line: RS_ONLY=arms RS_CASE=raid RS_TRACE=1 warrior_bench Execute Rend. RS_WEAR=12:21670,14:0
// plays the buffed pre-raid fight with these pieces instead, by slot of the reference, and -14:803 with this enchant; it
// needs RS_OUT.
package main

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"os/exec"
	"slices"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/warrior/dps"
)

const dir = "ui/specs/warrior/dps"

type build struct{ name, talents, apl, pre, bis string }

// The three builds of the reference (presets.ts).
var builds = []build{
	{"fury", "30303213102-050530035122100231", "fury", "prebis_fury", "bis_fury"},
	{"fury_2h", "30303213032-050500350122110231", "fury_2h", "prebis_fury_2h", "bis_fury_2h"},
	{"arms", "30303213132215201-05050005012-1", "arms", "prebis_arms", "bis_arms"},
}

type sample struct {
	Name, Talents, GearName, Race, Revision string
	Gear                                    *proto.EquipmentSpec
	Consumables                             *proto.ConsumesSpec `json:",omitempty"`
	Habits                                  []string            `json:",omitempty"` // the groups of the rotation whose switch is turned
	N                                       int
	Duration                                float64
	Buffed                                  bool
	Targets                                 int
	DPS, SD                                 float64
	Stats, Pseudo                           []float64
	Sets                                    []string
	Actions                                 map[string][2]float64 // casts and DPS
	Rage                                    map[string][2]float64 // events and rage kept, by source; spent rage is negative
	Auras                                   map[string]float64    // seconds up
}

type scenario struct {
	name       string
	bis, raid  bool
	duration   float64
	race       proto.Race
	change     func(gear []*proto.ItemSpec, dual bool)
	consumes   *proto.ConsumesSpec
	habits     []string
	dualOnly   bool
	armsOnly   bool
	twoHand    bool
	expose     bool
	noSunder   bool
	targetType proto.MobType
	talent     *talent // turned over: no rank where the build has some, every rank where it has none
}

// Where a talent sits in the string of a build, and how many ranks it has.
type talent struct {
	name        string
	tree, index int
	ranks       byte
}

// Every talent that changes the damage of a Warrior who is not hit (warrior.proto gives the order).
var talents = []talent{
	{"improvedHeroicStrike", 0, 0, '3'}, {"improvedRend", 0, 2, '3'}, {"improvedCharge", 0, 3, '2'}, {"improvedTacticalMastery", 0, 4, '3'},
	{"improvedOverpower", 0, 5, '2'}, {"angerManagement", 0, 6, '1'}, {"deepWounds", 0, 7, '3'}, {"spearingStrike", 0, 8, '1'},
	{"twohandedWeaponSpecialization", 0, 9, '3'}, {"impale", 0, 10, '2'}, {"bloodthrill", 0, 11, '2'}, {"weaponmaster", 0, 13, '5'},
	{"improvedSlam", 0, 14, '2'}, {"mortalStrike", 0, 16, '1'}, {"boomingVoice", 1, 0, '5'}, {"cruelty", 1, 1, '5'}, {"unbridledWrath", 1, 3, '5'},
	{"furiousPrecision", 1, 4, '3'}, {"dualWieldSpecialization", 1, 8, '5'}, {"recklessSwings", 1, 9, '1'}, {"improvedExecute", 1, 10, '2'},
	{"improvedBerserkerRage", 1, 11, '2'}, {"deathWish", 1, 12, '1'}, {"improvedWhirlwind", 1, 15, '2'}, {"flurry", 1, 16, '3'}, {"bloodthirst", 1, 17, '1'},
	{"improvedBloodrage", 2, 0, '2'}, {"improvedSunderArmor", 2, 10, '3'}, {"focusedRage", 2, 15, '3'},
}

func (t *talent) turn(code string) string {
	trees := strings.Split(code, "-")
	for len(trees) < 3 {
		trees = append(trees, "")
	}
	ranks := []byte(trees[t.tree])
	for len(ranks) <= t.index {
		ranks = append(ranks, '0')
	}
	if ranks[t.index] == '0' {
		ranks[t.index] = t.ranks
	} else {
		ranks[t.index] = '0'
	}
	trees[t.tree] = string(ranks)
	return strings.Join(trees, "-")
}

func swap(slot int, id int32) func([]*proto.ItemSpec, bool) {
	return func(gear []*proto.ItemSpec, _ bool) { gear[slot].Id = id }
}
func strip(slot int) func([]*proto.ItemSpec, bool) {
	return func(gear []*proto.ItemSpec, _ bool) { gear[slot] = &proto.ItemSpec{} }
}

// Several pieces at once: slot, item, slot, item...
func wear(pairs ...int32) func([]*proto.ItemSpec, bool) {
	return func(gear []*proto.ItemSpec, _ bool) {
		for i := 0; i < len(pairs); i += 2 {
			if pairs[i] < 0 {
				gear[-pairs[i]].Enchant = pairs[i+1]
			} else {
				gear[pairs[i]].Id = pairs[i+1]
			}
		}
	}
}

// The consumables that the reference picks for itself (presets.ts), the off hand's stone left out for one weapon and
// the sapper charge left out too: the addon keeps one explosive.
func prepared(dual bool) *proto.ConsumesSpec {
	c := &proto.ConsumesSpec{FlaskId: 274274, FoodId: 20452, ExplosiveId: 260814, MhImbueId: 18262, OhImbueId: 18262,
		ExtraIds: []int32{12451, 12460, 5206, 8410, 12217}, ElixirIds: []int32{13452}, ResourcePotId: 13442}
	if !dual {
		c.OhImbueId = 0
	}
	return c
}

func key(id *proto.ActionID) string {
	k := strconv.Itoa(int(id.GetSpellId()))
	if k == "0" {
		// protobuf deliberately varies the spacing of String() between builds.
		return strings.Join(strings.Fields(id.String()), " ")
	}
	if id.Tag != 0 {
		k += "/" + strconv.Itoa(int(id.Tag))
	}
	return k
}

func collect(x *proto.UnitMetrics, r *sample) {
	n := float64(r.N)
	for _, a := range x.Actions {
		v := r.Actions[key(a.Id)]
		for _, m := range a.Targets {
			v[0] += float64(m.Casts) / n
			v[1] += m.Damage / n / r.Duration
		}
		if v[0] != 0 || v[1] != 0 {
			r.Actions[key(a.Id)] = v
		}
	}
	for _, a := range x.Resources {
		if a.Type == proto.ResourceType_ResourceTypeRage {
			v := r.Rage[key(a.Id)]
			v[0] += float64(a.Events) / n
			v[1] += a.ActualGain / n
			r.Rage[key(a.Id)] = v
		}
	}
	for _, a := range x.Auras {
		if a.UptimeSecondsAvg > 0 {
			r.Auras[key(a.Id)] += a.UptimeSecondsAvg
		}
	}
	for _, pet := range x.Pets {
		for _, a := range pet.Actions {
			for _, m := range a.Targets {
				v := r.Actions[pet.Name+"/"+key(a.Id)]
				v[0] += float64(m.Casts) / n
				v[1] += m.Damage / n / r.Duration
				r.Actions[pet.Name+"/"+key(a.Id)] = v
			}
		}
	}
}

// The plain statistics that each set gives a Warrior, by number of pieces: pieces without any number of their own are
// put on one by one, and what a threshold adds is written down. Procs and changes of a technique are not in here.
func sets() {
	var db struct {
		Items []struct {
			SetId          int32
			ClassAllowlist []int32
		}
	}
	raw, err := os.ReadFile("assets/database/db.json")
	if err == nil {
		err = json.Unmarshal(raw, &db)
	}
	if err != nil {
		panic(err)
	}
	worn := map[int32]bool{}
	for _, i := range db.Items {
		if i.SetId != 0 && (len(i.ClassAllowlist) == 0 || slices.Contains(i.ClassAllowlist, int32(proto.Class_ClassWarrior))) {
			worn[i.SetId] = true
		}
	}
	read := func(gear *proto.EquipmentSpec) *proto.UnitStats {
		p := &proto.Player{Name: "Warrior", Race: proto.Race_RaceHuman, Class: proto.Class_ClassWarrior, Equipment: gear, Rotation: &proto.APLRotation{}, Consumables: &proto.ConsumesSpec{}, Buffs: &proto.IndividualBuffs{},
			Spec: &proto.Player_DpsWarrior{DpsWarrior: &proto.DpsWarrior{Options: &proto.DpsWarrior_Options{ClassOptions: &proto.WarriorOptions{}}}}}
		raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{}, &proto.Debuffs{})
		return core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: core.MakeSingleTargetEncounter(0)}).RaidStats.Parties[0].Players[0].FinalStats
	}
	out := map[string]map[string]map[string]float64{}
	for _, set := range core.ItemSets() {
		if !worn[set.ID] {
			continue
		}
		gear := &proto.EquipmentSpec{}
		before := read(gear)
		for i := int32(1); i <= 8; i++ {
			id := 9000000 + set.ID*10 + i
			core.AddToDatabase(&proto.SimDatabase{Items: []*proto.SimItem{{Id: id, Name: set.Name, SetId: set.ID, SetName: set.Name, Type: proto.ItemType(i), ScalingOptions: map[int32]*proto.ScalingItemProperties{0: {}}}}})
			gear.Items = append(gear.Items, &proto.ItemSpec{Id: id})
			if set.Bonuses[i] == nil {
				continue
			}
			after := read(gear)
			added := map[string]float64{}
			for k, v := range after.Stats {
				if d := math.Round((v-before.Stats[k])*1e6) / 1e6; d != 0 {
					added[proto.Stat(k).String()] = d
				}
			}
			for k, v := range after.PseudoStats {
				if d := math.Round((v-before.PseudoStats[k])*1e6) / 1e6; d != 0 {
					added[proto.PseudoStat(k).String()] = d
				}
			}
			if out[fmt.Sprint(set.ID)] == nil {
				out[fmt.Sprint(set.ID)] = map[string]map[string]float64{}
			}
			out[fmt.Sprint(set.ID)][fmt.Sprint(i)] = added
			before = after
		}
	}
	filename := "../../tests/warrior_sets.json"
	if wanted := os.Getenv("RS_OUT"); wanted != "" {
		filename = wanted
	}
	raw, err = json.MarshalIndent(out, "", " ")
	if err == nil {
		err = os.WriteFile(filename, append(raw, '\n'), 0644)
	}
	if err != nil {
		panic(err)
	}
	fmt.Println(len(out), "sets")
}

func main() {
	dps.RegisterDpsWarrior()
	common.RegisterAllEffects()
	if os.Getenv("RS_SETS") != "" {
		sets()
		return
	}
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	human := proto.Race_RaceHuman
	list := []scenario{
		{name: "pre", duration: 180, race: human}, {name: "pre", raid: true, duration: 180, race: human},
		{name: "bis", bis: true, duration: 180, race: human}, {name: "bis", bis: true, raid: true, duration: 180, race: human},
		{name: "pre", duration: 45, race: human}, {name: "pre", raid: true, duration: 45, race: human},
		{name: "bis", bis: true, duration: 45, race: human}, {name: "bis", bis: true, raid: true, duration: 45, race: human},
		{name: "pre", raid: true, duration: 300, race: human},
		// One slot changes at a time. The enchant stays on a replacement.
		{name: "weapon", raid: true, duration: 180, race: human, change: func(gear []*proto.ItemSpec, dual bool) {
			if dual {
				gear[14].Id = 17068 // Deathbringer
			} else {
				gear[14].Id = 278217 // the best set's two-hander
			}
		}},
		{name: "offhand", raid: true, duration: 180, race: human, dualOnly: true, change: swap(15, 278218)},
		{name: "no_trinket", raid: true, duration: 180, race: human, change: strip(12)},
		{name: "no_chest", raid: true, duration: 180, race: human, change: strip(4)},
		{name: "ring", raid: true, duration: 180, race: human, change: swap(10, 278311)},
		{name: "feet", raid: true, duration: 180, race: human, change: swap(9, 280900)},
		{name: "enchant", raid: true, duration: 180, race: human, change: func(gear []*proto.ItemSpec, dual bool) { gear[14].Enchant = 0 }},
	}
	filename := "../../tests/warrior_refs.json"
	variation, _ := strconv.ParseFloat(os.Getenv("RS_VARIATION"), 64)
	if variation > 0 {
		filename = "../../tests/warrior_varied_refs.json"
	}
	counts := []int{1}
	if s := os.Getenv("RS_TARGETS"); s != "" {
		counts = nil
		for _, v := range strings.Split(s, ",") {
			k, err := strconv.Atoi(strings.TrimSpace(v))
			if err != nil || k < 1 || k > 20 {
				panic("RS_TARGETS")
			}
			counts = append(counts, k)
		}
		list = list[1:2]
		filename = "../../tests/warrior_multi_refs.json"
	}
	if os.Getenv("RS_HABITS") != "" {
		// How the player plays, who he is and what he drinks, on the buffed pre-raid fight. The first row is the control.
		filename = "../../tests/warrior_habits_refs.json"
		row := func(name string, s scenario) scenario {
			s.name, s.raid, s.duration = name, true, 180
			if s.race == 0 {
				s.race = human
			}
			return s
		}
		list = []scenario{
			row("pre", scenario{}),
			row("noOverpower", scenario{habits: []string{"Overpower Weaving"}, armsOnly: false}),
			row("noRend", scenario{habits: []string{"Rend Weave ON/OFF"}}),
			row("noHamstring", scenario{habits: []string{"Hamstring Weave ON/OFF"}}),
			row("recklessness", scenario{habits: []string{"Recklessness ON/OFF"}}),
			row("noDance", scenario{habits: []string{"Stance Dance ON/OFF"}, armsOnly: true}),
			row("sunder", scenario{noSunder: true}),
			row("sunderNone", scenario{noSunder: true, habits: []string{"Sunder Armor"}}),
			row("sunderKeep", scenario{noSunder: true, habits: []string{"Sunder Armor: Refresh"}}),
			row("expose", scenario{noSunder: true, expose: true}),
			row("Orc", scenario{race: proto.Race_RaceOrc}),
			row("Troll", scenario{race: proto.Race_RaceTroll}),
			row("NightElf", scenario{race: proto.Race_RaceNightElf}),
			row("Gnome", scenario{race: proto.Race_RaceGnome}),
			row("Dwarf", scenario{race: proto.Race_RaceDwarf}),
			row("Undead", scenario{race: proto.Race_RaceUndead}),
			row("Tauren", scenario{race: proto.Race_RaceTauren}),
			row("WindshaperSkyborne", scenario{race: proto.Race_RaceWindshaperSkyborne}),
			row("HighOrderSkyborne", scenario{race: proto.Race_RaceHighOrderSkyborne}),
			row("prepared", scenario{consumes: &proto.ConsumesSpec{}}),
			row("dragonkin", scenario{targetType: proto.MobType_MobTypeDragonkin}),
			row("elune", scenario{race: proto.Race_RaceNightElf, habits: []string{"Recklessness ON/OFF"}}),
		}
	}
	if os.Getenv("RS_TALENTS") != "" {
		// One talent at a time on the buffed pre-raid fight, ranks taken away or added without a look at the tree.
		filename = "../../tests/warrior_talents_refs.json"
		list = []scenario{{name: "pre", raid: true, duration: 180, race: human}}
		for i := range talents {
			list = append(list, scenario{name: talents[i].name, raid: true, duration: 180, race: human, noSunder: talents[i].name == "improvedSunderArmor", talent: &talents[i]})
		}
	}
	if os.Getenv("RS_PIECES") != "" {
		// Every kind of weapon and of effect that a Warrior can wear, one at a time on the buffed pre-raid fight. The
		// weapons below level 40 are left out: the reference knows their procs and does not play them.
		filename = "../../tests/warrior_pieces_refs.json"
		row := func(name string, dual, arms bool, pairs ...int32) scenario {
			return scenario{name: name, raid: true, duration: 180, race: human, dualOnly: dual, armsOnly: arms, change: wear(pairs...)}
		}
		list = []scenario{
			row("pre", false, false),
			row("swords", true, false, 14, 17075, 15, 17705),
			row("daggers", true, false, 14, 2164, 15, 2163),
			row("thunderfury", true, false, 14, 19019),
			row("spider", true, false, 14, 13183, 15, 13218),
			row("gladiator", true, false, 4, 11726, 8, 11728, 0, 11729, 6, 11730, 9, 11731),
			row("bloodmail", true, false, 4, 14611, 8, 14612, 7, 14614, 6, 14615, 9, 14616),
			row("glory", true, false, 6, 280899, 9, 280900, 8, 280901, 4, 280902, 2, 280903),
			{name: "humanoid", raid: true, duration: 180, race: human, dualOnly: true, targetType: proto.MobType_MobTypeHumanoid, change: wear(6, 280899, 9, 280900, 8, 280901, 4, 280902, 2, 280903)},
			row("defias", true, false, 2, 276741, 8, 276746, 0, 287019, 4, 287020, 9, 287021),
			row("medallion", true, false, 12, 19949),
			row("badge", true, false, 12, 21670),
			row("clutches", true, false, 6, 278264),
			row("blackthorne", true, false, 9, 278501),
			row("valor", false, false, 4, 16730, 0, 16731, 8, 16732, 2, 16733, 9, 16734),
			row("charm", false, true, 12, 19951),
			row("unstoppable", false, true, 14, 19323),
			row("sulfuras", false, true, 14, 17182),
			row("staff", false, true, 14, 13249),
			row("mutilator", false, true, 14, 12469),
			row("claymore", false, true, 14, 280080),
			row("darkspear", false, true, 14, 12802),
			row("hydra", false, true, 14, 6909),
			row("fiery", false, true, 14, 870),
		}
	}
	if s := os.Getenv("RS_WEAR"); s != "" {
		var pairs []int32
		for _, v := range strings.FieldsFunc(s, func(r rune) bool { return r == ',' || r == ':' }) {
			k, err := strconv.Atoi(v)
			if err != nil {
				panic(err)
			}
			pairs = append(pairs, int32(k))
		}
		list = []scenario{{name: s, raid: true, duration: 180, race: human, change: wear(pairs...)}}
		filename = os.Getenv("RS_OUT")
	}
	only, tracing, wanted := os.Getenv("RS_ONLY"), os.Getenv("RS_TRACE") != "", os.Getenv("RS_CASE")
	if out := os.Getenv("RS_OUT"); out != "" {
		filename = out
	}
	var output []sample
	for _, b := range builds {
		if only != "" && !strings.Contains(","+only+",", ","+b.name+",") {
			continue
		}
		dual := b.name == "fury"
		for _, s := range list {
			if s.dualOnly && !dual || s.armsOnly && b.name != "arms" {
				continue
			}
			label := fmt.Sprintf("%s %s %.0f", s.name, map[bool]string{false: "solo", true: "raid"}[s.raid], s.duration)
			if wanted != "" && !strings.Contains(label, wanted) {
				continue
			}
			rotation := core.GetAplRotation(dir+"/apls", b.apl).Rotation
			missing := false
			for _, group := range s.habits {
				found := false
				for _, item := range rotation.PriorityList {
					if item.GetAction().GetGroupReference().GetGroupName() == group {
						item.Hide = !item.Hide
						found = true
					}
				}
				missing = missing || !found
			}
			if missing {
				continue
			}
			code := b.talents
			if s.talent != nil {
				code = s.talent.turn(code)
			}
			p := &proto.Player{
				Name: b.name, Race: s.race, Class: proto.Class_ClassWarrior,
				Equipment: core.GetGearSet(dir+"/gear_sets", map[bool]string{false: b.pre, true: b.bis}[s.bis]).GearSet, TalentsString: code, Consumables: &proto.ConsumesSpec{},
				Buffs: &proto.IndividualBuffs{}, Rotation: rotation,
				Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Blacksmithing,
				// The settings of the reference: OtherDefaults and DefaultOptions of presets.ts.
				DistanceFromTarget: 25, ReactionTimeMs: 150, ReactionTimeMaxMs: 350,
				Spec: &proto.Player_DpsWarrior{DpsWarrior: &proto.DpsWarrior{Options: &proto.DpsWarrior_Options{ClassOptions: &proto.WarriorOptions{
					QueueDelay: 250, StartingRage: 50, UseBattleShout: true, DefaultStance: proto.WarriorStance_WarriorStanceBerserker, StanceSnapshot: true}}}},
			}
			if s.change != nil {
				s.change(p.Equipment.Items, dual)
			}
			if s.consumes != nil {
				p.Consumables = prepared(dual)
			}
			rb := &proto.RaidBuffs{}
			if s.raid {
				rb = &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true, ArcaneIntellect: true}
				p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
			}
			raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: !s.noSunder, ExposeArmor: s.expose, CurseOfElements: true})
			for _, count := range counts {
				enc := core.MakeSingleTargetEncounter(0)
				enc.Duration = s.duration
				enc.DurationVariation = variation
				enc.Targets = []*proto.Target{core.FreshDefaultTargetConfig()}
				enc.Targets[0].Stats[27] = 3731
				enc.Targets[0].MobType = s.targetType
				for len(enc.Targets) < count {
					enc.Targets = append(enc.Targets, enc.Targets[0])
				}
				if tracing {
					seed, _ := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64)
					r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: max(seed, 1), Debug: true}})
					if r.Error != nil {
						panic(r.Error)
					}
					fmt.Println("==", b.name, label, count, "targets")
					for _, line := range strings.Split(r.Logs, "\n") {
						keep := len(os.Args) == 1
						for _, w := range os.Args[1:] {
							keep = keep || strings.Contains(line, w)
						}
						if keep {
							fmt.Println(line)
						}
					}
					continue
				}
				stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
				if r.Error != nil {
					panic(r.Error)
				}
				player := r.RaidMetrics.Parties[0].Players[0]
				row := sample{Name: b.name, Talents: code, GearName: s.name, Race: strings.TrimPrefix(s.race.String(), "Race"), Revision: strings.TrimSpace(string(hash)), Gear: p.Equipment, Habits: s.habits,
					N: n, Duration: s.duration, Buffed: s.raid, Targets: count, DPS: player.Dps.Avg, SD: player.Dps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
					Actions: map[string][2]float64{}, Rage: map[string][2]float64{}, Auras: map[string]float64{}}
				if s.consumes != nil {
					row.Consumables = p.Consumables
				}
				collect(player, &row)
				fmt.Printf("%s %s x%d %.1f\n", b.name, label, count, row.DPS)
				output = append(output, row)
			}
		}
	}
	if tracing {
		return
	}
	// One case a line: a change of one case is one line of the history.
	var text strings.Builder
	for i, x := range output {
		raw, err := json.Marshal(x)
		if err != nil {
			panic(err)
		}
		text.WriteString(map[bool]string{true: "[\n", false: ",\n"}[i == 0])
		text.Write(raw)
	}
	if err = os.WriteFile(filename, []byte(text.String()+"\n]\n"), 0644); err != nil {
		panic(err)
	}
}
