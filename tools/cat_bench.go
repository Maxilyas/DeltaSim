// Offline reference runner for the Druid who fights as a cat. Run from the WoWSims checkout with -tags=with_db,
// as tools/warrior_bench.go: go run -tags=with_db <this file>, or build it once (tools/setup_reference.sh).
//
//	RS_TRIALS=4000 cat_bench                          -> tests/cat_refs.json
//	RS_TRIALS=4000 RS_VARIATION=5 cat_bench           -> tests/cat_varied_refs.json
//	RS_TRIALS=4000 RS_TARGETS=1,2,3,4,5,8 cat_bench   -> tests/cat_multi_refs.json
//	RS_TRIALS=4000 RS_HABITS=1 cat_bench              -> tests/cat_habits_refs.json
//	RS_TRIALS=4000 RS_TALENTS=1 cat_bench             -> tests/cat_talents_refs.json
//	RS_TRIALS=4000 RS_WEAR=<file> cat_bench           -> tests/cat_wear_refs.json, one change of gear a line
//	RS_SETS=1 cat_bench                               -> tests/cat_sets.json, the plain statistics of item sets
//	RS_SHEETS=1 RS_WEAR=<file> RS_OUT=<file> cat_bench   the statistics and the paw of each line, without a fight
//
// RS_ONLY=cat keeps one build, RS_CASE="full 45" the cases that hold these words, and RS_OUT writes elsewhere. RS_TRACE=1
// prints one fight instead, line by line: RS_ONLY=cat RS_CASE="page raid 180" RS_TRACE=1 cat_bench Shred 9830. RS_SEED picks it.
// A line of RS_WEAR is a build and its changes, by slot of the reference: "cat 12:21180", "cat 14:19019,-14:803" (an enchant),
// "hybrid 12:0" (nothing there), "cat mh:18262" (another stone), "cat buff:flametongue", "cat mob:2 0:1234",
// "cat 14:19170 as:openArmor" (a habit of RS_HABITS), "cat pot:250953" (a potion for his blows), "cat bomb:10646",
// "cat extra:12450" (what has a place of its own), "cat mana:13444,12:13503,trade:1" (a potion of mana, for an alchemist).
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
	"github.com/wowsims/forever/sim/core/simsignals"
	"github.com/wowsims/forever/sim/druid"
	"github.com/wowsims/forever/sim/druid/feralcat"
	goproto "google.golang.org/protobuf/proto"
)

const dir = "ui/specs/druid/feralcat"

type build struct{ name, talents, gear string }

// Where an outfit is: in the reference, or in tools/kept for what left it. The one of the hybrid left it on 30 December 2026.
func folder(gear string) string {
	if _, err := os.Stat("../../tools/kept/" + gear + ".gear.siml"); err == nil {
		return "../../tools/kept"
	}
	return dir + "/gear_sets"
}

// The two builds of the reference (presets.ts). Both follow its only list.
var builds = []build{
	{"cat", "050021-53200032123012125001-055", "cat"},
	{"hybrid", "050012-50230302123110125011-055", "hybrid"},
}

type sample struct {
	Name, Talents, GearName, Race, State, Revision string
	Gear                                           *proto.EquipmentSpec
	Consumables                                    *proto.ConsumesSpec `json:",omitempty"`
	Habits                                         []string            `json:",omitempty"` // what the case changes in the way to play
	N                                              int
	Duration                                       float64
	Targets                                        int
	DPS, SD                                        float64
	Stats, Pseudo                                  []float64
	Sets                                           []string
	Actions                                        map[string][7]float64 // casts, DPS, hits, critical hits, misses and dodges, ticks, critical ticks
	Resources                                      map[string][2]float64 // events and what they brought, by kind and source
	Auras                                          map[string]float64    // seconds up
	Paw                                            []float64             `json:",omitempty"` // its lowest and its highest blow (RS_SHEETS)
}

type scenario struct {
	name, state string // solo, raid (that of the reference's page) or full (what its page drinks as well)
	duration    float64
	race        proto.Race
	change      func(p *proto.Player)
	habits      []string
	talent      *talent // turned over: no rank where the build has some, every rank where it has none
	foe         proto.MobType
	only        string
}

// Where a talent sits in the string of a build, and how many ranks it has.
type talent struct {
	name        string
	tree, index int
	ranks       byte
}

// Every talent that can change the damage of a cat, his run to the target included (druid.proto gives the order).
var talents = []talent{
	{"genesis", 0, 1, '5'}, {"naturesMajesty", 0, 4, '2'}, {"naturesReach", 0, 5, '2'}, {"ferocity", 1, 0, '5'}, {"furor", 1, 1, '5'}, {"feralSwiftness", 1, 2, '2'},
	{"shreddingAttacks", 1, 6, '3'}, {"savageFury", 1, 7, '2'}, {"sharpenedClaws", 1, 9, '2'}, {"predatoryStrikes", 1, 10, '3'},
	{"predatoryDiscipline", 1, 12, '1'}, {"bloodFrenzy", 1, 13, '2'}, {"leaderOfThePack", 1, 14, '1'}, {"naturalInstinct", 1, 15, '2'}, {"rendAndTear", 1, 16, '5'},
	{"shiftingPower", 1, 19, '1'}, {"heartOfTheWild", 2, 1, '5'}, {"naturalist", 2, 2, '5'}, {"reflection", 2, 3, '3'}, {"naturalShapeshifter", 2, 4, '3'}, {"livingSpirit", 2, 12, '3'},
}

func (t *talent) turn(code string) string {
	trees := strings.Split(code, "-")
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

// The enchant of the head, whose slot is 0.
const headEnchant = -100

// Several pieces at once: slot, item, slot, item... An enchant under the slot with a minus, nothing for the item 0.
func wear(pairs ...int32) func(*proto.Player) {
	return func(p *proto.Player) {
		gear := p.Equipment.Items
		for i := 0; i < len(pairs); i += 2 {
			slot, id := pairs[i], pairs[i+1]
			switch {
			case slot == headEnchant:
				gear[0].Enchant = id
			case slot < 0:
				gear[-slot].Enchant = id
			case id == 0:
				gear[slot] = &proto.ItemSpec{}
			default:
				gear[slot].Id, gear[slot].RandomSuffix = id, 0
			}
		}
	}
}

// What the page of the reference picks (DefaultConsumables of presets.ts). The swap set stays empty.
func prepared() *proto.ConsumesSpec {
	return &proto.ConsumesSpec{FlaskId: 274274, FoodId: 250072, ConjuredId: 12662, ExplosiveId: 260817, MhImbueId: 12643,
		ExtraIds: []int32{12460, 8412, 10646, 12451, 21151, 12217}, ElixirIds: []int32{13452, 250329, 250341, 9088, 247755, 13454, 6373}, ResourcePotId: 13444, OffensivePotId: 13442}
}

// Its raid (spec.ts), and the debuffs that every class of the addon finds on its target.
func company(p *proto.Player) (*proto.RaidBuffs, *proto.PartyBuffs) {
	p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
	return &proto.RaidBuffs{ArcaneIntellect: true, PrayerOfSpirit: true, MarkOfTheWild: true, PowerWordFortitude: true, StrengthOfEarthTotem: 1, GraceOfAirTotem: 1, WindfuryTotem: true, BattleShout: 1},
		&proto.PartyBuffs{ManaSpringTotem: proto.TristateEffect_TristateEffectRegular}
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

func collect(x *proto.UnitMetrics, prefix string, foes int, r *sample) {
	n := float64(r.N)
	for _, a := range x.Actions {
		k := prefix + key(a.Id)
		v := r.Actions[k]
		for _, m := range a.Targets {
			// A shield breaker also hurts its wearer.
			if int(m.UnitIndex) >= foes && m.Damage > 0 {
				continue
			}
			for i, one := range []float64{float64(m.Casts), m.Damage / r.Duration, float64(m.Hits + m.Glances + m.Blocks), float64(m.Crits + m.BlockedCrits), float64(m.Misses + m.Dodges + m.Parries), float64(m.Ticks), float64(m.CritTicks)} {
				v[i] += one / n
			}
		}
		if v != [7]float64{} {
			r.Actions[k] = v
		}
	}
	for _, a := range x.Resources {
		k := strings.TrimPrefix(a.Type.String(), "ResourceType") + " " + key(a.Id)
		v := r.Resources[k]
		v[0] += float64(a.Events) / n
		v[1] += a.ActualGain / n
		r.Resources[k] = v
	}
	for _, a := range x.Auras {
		if a.UptimeSecondsAvg > 0 {
			r.Auras[key(a.Id)] += a.UptimeSecondsAvg
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+"/", foes, r)
	}
}

func player(b build, race proto.Race) *proto.Player {
	return &proto.Player{
		Name: b.name, Race: race, Class: proto.Class_ClassDruid,
		Equipment: core.GetGearSet(folder(b.gear), b.gear).GearSet, TalentsString: b.talents, Consumables: &proto.ConsumesSpec{},
		Buffs: &proto.IndividualBuffs{}, Rotation: core.GetAplRotation(dir+"/apls", "adaptive").Rotation,
		// OtherDefaults and DefaultOptions of presets.ts, but for the bleed of somebody else: it is a choice of the player here.
		Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Enchanting,
		DistanceFromTarget: 25, ReactionTimeMs: 150, ReactionTimeMaxMs: 350,
		Spec: &proto.Player_FeralCatDruid{FeralCatDruid: &proto.FeralCatDruid{Options: &proto.FeralCatDruid_Options{ClassOptions: &proto.DruidOptions{}}}},
	}
}

// The plain statistics that each set gives a Druid, by number of pieces: pieces without any number of their own are put on one
// by one, and what a threshold adds is written down. Procs and changes of a technique are not in here.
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
		if i.SetId != 0 && (len(i.ClassAllowlist) == 0 || slices.Contains(i.ClassAllowlist, int32(proto.Class_ClassDruid))) {
			worn[i.SetId] = true
		}
	}
	read := func(gear *proto.EquipmentSpec) *proto.UnitStats {
		p := player(builds[0], proto.Race_RaceTauren)
		p.TalentsString, p.Equipment, p.Rotation = "", gear, &proto.APLRotation{}
		raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{}, &proto.Debuffs{})
		return core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: core.MakeSingleTargetEncounter(0)}).RaidStats.Parties[0].Players[0].FinalStats
	}
	out := map[string]map[string]map[string]float64{}
	for _, set := range core.ItemSets() {
		if !worn[set.ID] {
			continue
		}
		func() {
			// The bonus of another class can refuse this one.
			defer func() { _ = recover() }()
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
		}()
	}
	raw, err = json.MarshalIndent(out, "", " ")
	if err == nil {
		err = os.WriteFile(target("../../tests/cat_sets.json"), append(raw, '\n'), 0644)
	}
	if err != nil {
		panic(err)
	}
	fmt.Println(len(out), "sets")
}

func target(usual string) string {
	if out := os.Getenv("RS_OUT"); out != "" {
		return out
	}
	return usual
}

// A line of RS_WEAR.
func parse(line string) (string, scenario) {
	name, rest, _ := strings.Cut(strings.TrimSpace(line), " ")
	s := scenario{name: rest, state: "raid", duration: 180}
	var pairs []int32
	stone, flame, trade := int32(0), false, proto.Profession_Enchanting
	drinks := &proto.ConsumesSpec{}
	for _, word := range strings.FieldsFunc(rest, func(r rune) bool { return r == ',' || r == ' ' }) {
		left, right, _ := strings.Cut(word, ":")
		n, err := strconv.Atoi(right)
		switch left {
		case "mh":
			stone = int32(n)
		case "pot":
			drinks.OffensivePotId = int32(n)
		case "bomb":
			drinks.ExplosiveId = int32(n)
		case "extra":
			drinks.ExtraIds = append(drinks.ExtraIds, int32(n))
		case "mana":
			drinks.ResourcePotId = int32(n)
		case "trade":
			trade = proto.Profession(n)
		case "mob":
			s.foe = proto.MobType(n)
		case "buff":
			flame, err = right == "flametongue", nil
		case "as":
			s.habits, err = append(s.habits, right), nil
		default:
			slot, wrong := strconv.Atoi(left)
			if wrong != nil {
				err = wrong
			} else if left == "-0" {
				slot = headEnchant
			}
			pairs = append(pairs, int32(slot), int32(n))
		}
		if err != nil {
			panic(line)
		}
	}
	dress := wear(pairs...)
	s.change = func(p *proto.Player) {
		dress(p)
		p.Consumables = drinks
		p.Consumables.MhImbueId = stone
		p.Profession2 = trade
	}
	if flame {
		s.habits = append(s.habits, "flametongue")
	}
	return name, s
}

func main() {
	feralcat.RegisterFeralCatDruid()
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
	var list []scenario
	for _, state := range []string{"solo", "raid", "full"} {
		for _, seconds := range []float64{180, 45, 300} {
			list = append(list, scenario{name: "page", state: state, duration: seconds})
		}
	}
	// One slot changes at a time. The enchant stays on a replacement.
	one := func(name string, change func(*proto.Player)) {
		list = append(list, scenario{name: name, state: "raid", duration: 180, change: change})
	}
	one("staff", wear(14, 20522))           // Feral Staff: another table damage
	one("fast", wear(14, 19167))            // Blackfury strikes every 2.1 s in the hands, every second as a paw
	one("one_hand", func(p *proto.Player) { // Mace of Unending Life: attack power in forms, nothing in the other hand
		wear(14, 21407)(p)
		wear(-14, 1897)(p) // the enchant of the page only goes on a weapon for two hands
	})
	one("pummeler", wear(14, 9449))     // Manual Crowd Pummeler, worn as the weapon for the whole fight
	one("no_weapon", wear(14, 0))       // bare paws
	one("no_trinket", wear(12, 0))      // without the trinket that is used
	one("no_chest", wear(4, 0))         //
	one("ring", wear(10, 13098))        // Painweaver Band
	one("wolfshead", wear(0, 8345))     // five more energy from Shifting Power
	one("enchant", wear(-14, 0))        //
	one("ferocity", wear(16, 22397))    // the idols, that the list looks at
	one("dream", wear(16, 220606))      //
	one("howling", wear(16, 272427))    //
	one("attraction", wear(16, 278969)) // Shred makes Rake last longer
	one("tides", wear(16, 263411))      //
	one("no_idol", wear(16, 0))         //
	filename := "../../tests/cat_refs.json"
	variation, _ := strconv.ParseFloat(os.Getenv("RS_VARIATION"), 64)
	if variation > 0 {
		filename = "../../tests/cat_varied_refs.json"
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
		list = []scenario{{name: "page", state: "raid", duration: 180}, {name: "page", state: "full", duration: 180}}
		filename = "../../tests/cat_multi_refs.json"
	}
	if os.Getenv("RS_HABITS") != "" {
		// How the player plays, who he is and whom he fights, on the page's raid. The first row is the control.
		filename = "../../tests/cat_habits_refs.json"
		row := func(name string, s scenario) {
			s.name = name
			if s.state == "" {
				s.state = "raid"
			}
			if s.duration == 0 {
				s.duration = 180
			}
			list = append(list, s)
		}
		list = nil
		row("page", scenario{})
		row("bleeding", scenario{habits: []string{"bleeding"}})
		row("front", scenario{habits: []string{"front"}})
		row("behind", scenario{habits: []string{"cannotShred"}})
		row("front solo", scenario{habits: []string{"front"}, state: "solo", duration: 45})
		row("bloodless", scenario{habits: []string{"bloodless"}})
		row("bloodless front", scenario{habits: []string{"bloodless", "front"}})
		row("ready", scenario{habits: []string{"ready"}})
		row("ready 45", scenario{habits: []string{"ready"}, duration: 45})
		row("faerie", scenario{habits: []string{"faerie"}})
		row("faerie ready", scenario{habits: []string{"faerie", "ready"}, duration: 45})
		row("openArmor", scenario{habits: []string{"openArmor"}})
		row("noFaerie", scenario{habits: []string{"openArmor", "-9907"}})
		row("noRip", scenario{habits: []string{"-9896"}})
		row("noRake", scenario{habits: []string{"-9904"}})
		row("noShift", scenario{habits: []string{"-1322605"}})
		row("noInnervate", scenario{habits: []string{"-29166"}, duration: 300})
		row("page 300", scenario{duration: 300})
		row("biteRank6", scenario{habits: []string{"22829>31018"}})
		row("tea", scenario{habits: []string{"tea"}, state: "full"})
		row("rune", scenario{habits: []string{"darkRune"}, state: "full"})
		for _, race := range []proto.Race{proto.Race_RaceNightElf, proto.Race_RaceHighOrderSkyborne, proto.Race_RaceWindshaperSkyborne} {
			row(strings.TrimPrefix(race.String(), "Race"), scenario{race: race})
			row(strings.TrimPrefix(race.String(), "Race")+" 300", scenario{race: race, state: "full", duration: 300})
		}
		row("beast", scenario{foe: proto.MobType_MobTypeBeast})
		row("elemental", scenario{foe: proto.MobType_MobTypeElemental, race: proto.Race_RaceHighOrderSkyborne})
	}
	if os.Getenv("RS_TALENTS") != "" {
		// One talent at a time on the page's raid, ranks taken away or added without a look at the tree.
		filename = "../../tests/cat_talents_refs.json"
		list = []scenario{{name: "page", state: "raid", duration: 180}}
		for i := range talents {
			list = append(list, scenario{name: talents[i].name, state: "raid", duration: 180, talent: &talents[i]})
		}
	}
	if s := os.Getenv("RS_WEAR"); s != "" {
		raw, err := os.ReadFile(s)
		if err != nil {
			panic(err)
		}
		list = nil
		for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
			name, one := parse(line)
			one.only = name
			list = append(list, one)
		}
		filename = "../../tests/cat_wear_refs.json"
	}
	filename = target(filename)
	only, tracing, wanted := os.Getenv("RS_ONLY"), os.Getenv("RS_TRACE") != "", os.Getenv("RS_CASE")
	var output []sample
	for _, b := range builds {
		if only != "" && !strings.Contains(","+only+",", ","+b.name+",") {
			continue
		}
		for _, s := range list {
			label := fmt.Sprintf("%s %s %.0f", s.name, s.state, s.duration)
			if wanted != "" && !strings.Contains(label, wanted) || s.only != "" && s.only != b.name {
				continue
			}
			if s.race == proto.Race_RaceUnknown {
				s.race = proto.Race_RaceTauren
			}
			p := player(b, s.race)
			if s.state == "full" {
				p.Consumables = prepared()
			}
			if s.change != nil {
				s.change(p)
			}
			if s.talent != nil {
				p.TalentsString = s.talent.turn(p.TalentsString)
			}
			rb, pb := &proto.RaidBuffs{}, &proto.PartyBuffs{}
			debuffs := &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true}
			if s.state != "solo" {
				rb, pb = company(p)
				debuffs.JudgementOfWisdom = true
			}
			foe := core.FreshDefaultTargetConfig()
			foe.Stats[27] = 3731
			foe.MobType = s.foe
			options := p.GetFeralCatDruid().Options
			for _, habit := range s.habits {
				switch habit {
				case "bleeding":
					options.AssumeBleedActive = true
				case "cannotShred":
					options.CannotShredTarget = true
				case "front":
					p.InFrontOfTarget = true
				case "bloodless":
					foe.BleedImmune = true
				case "ready":
					options.PrepullClearcasting = true
				case "faerie":
					debuffs.FaerieFire, debuffs.CurseOfRecklessness = true, false
				case "openArmor":
					debuffs.CurseOfRecklessness = false
				case "flametongue":
					rb.FlametongueTotem, rb.WindfuryTotem = true, false
				case "tea":
					p.Consumables.ConjuredId = 7676
				case "darkRune":
					p.Consumables.ConjuredId = 20520
				default:
					// "-9904": the lines that cast this spell are left out. "22829>31018": another rank of it.
					from, to, ranked := strings.Cut(strings.TrimPrefix(habit, "-"), ">")
					id, _ := strconv.Atoi(from)
					other, _ := strconv.Atoi(to)
					found := false
					for _, line := range p.Rotation.PriorityList {
						if cast := line.Action.GetCastSpell(); cast.GetSpellId().GetSpellId() == int32(id) {
							found = true
							if ranked {
								cast.SpellId = &proto.ActionID{RawId: &proto.ActionID_SpellId{SpellId: int32(other)}}
							} else {
								line.Hide = true
							}
						}
					}
					if !found {
						panic("no line casts " + habit)
					}
				}
			}
			raid := core.SinglePlayerRaidProto(p, pb, rb, debuffs)
			for _, count := range counts {
				enc := core.MakeSingleTargetEncounter(0)
				enc.Duration, enc.DurationVariation = s.duration, variation
				enc.Targets = nil
				for len(enc.Targets) < count {
					enc.Targets = append(enc.Targets, goproto.Clone(foe).(*proto.Target))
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
				if os.Getenv("RS_SHEETS") != "" {
					sim := core.NewSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1}}, simsignals.CreateSignals())
					paw := sim.Raid.Parties[0].Players[0].(druid.DruidAgent).GetDruid().GetCatWeapon()
					output = append(output, sample{Name: b.name, Talents: p.TalentsString, GearName: s.name, Race: strings.TrimPrefix(s.race.String(), "Race"), State: s.state, Gear: p.Equipment, Duration: s.duration, Targets: count,
						Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Paw: []float64{paw.BaseDamageMin, paw.BaseDamageMax}})
					continue
				}
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
				if r.Error != nil {
					panic(r.Error)
				}
				player := r.RaidMetrics.Parties[0].Players[0]
				row := sample{Name: b.name, Talents: p.TalentsString, GearName: s.name, Race: strings.TrimPrefix(s.race.String(), "Race"), State: s.state, Revision: strings.TrimSpace(string(hash)), Gear: p.Equipment, Habits: s.habits,
					N: n, Duration: s.duration, Targets: count, DPS: player.Dps.Avg, SD: player.Dps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
					Actions: map[string][7]float64{}, Resources: map[string][2]float64{}, Auras: map[string]float64{}}
				if !goproto.Equal(p.Consumables, &proto.ConsumesSpec{}) {
					row.Consumables = p.Consumables
				}
				collect(player, "", count, &row)
				fmt.Printf("%s %s x%d %.1f (%.1f)\n", b.name, label, count, row.DPS, row.SD)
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
