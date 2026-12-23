// Offline reference runner for the Shaman who strikes. Run from the WoWSims checkout with -tags=with_db, as
// tools/warrior_bench.go: go run -tags=with_db <this file>, or build it once (tools/setup_reference.sh).
//
//	RS_TRIALS=5000 enhancement_bench                        -> tests/enhancement_refs.json
//	RS_TRIALS=5000 RS_VARIATION=5 enhancement_bench         -> tests/enhancement_varied_refs.json
//	RS_TRIALS=5000 RS_TARGETS=1,2,3,4,5,8 enhancement_bench -> tests/enhancement_multi_refs.json
//	RS_TRIALS=5000 RS_KIND=gear enhancement_bench           -> tests/enhancement_gear_refs.json, one change of gear a case
//	RS_TRIALS=5000 RS_KIND=habits enhancement_bench         -> tests/enhancement_habits_refs.json, how he plays, who he is
//	RS_TRIALS=5000 RS_KIND=talents enhancement_bench        -> tests/enhancement_talents_refs.json, one talent a case
//	RS_KIND=sheets RS_IN=<file> enhancement_bench           -> tests/enhancement_sheets.json, the statistics of the settings
//	    listed in that file, without a fight. python tests/enhancement.py asks prints the list, and the file itself is one
//	RS_TRIALS=4000 RS_KIND=any RS_IN=<file> enhancement_bench -> tests/enhancement_any_refs.json, the same with whole fights.
//	    With RS_TRACE=1 RS_ONE=12, one fight of the thirteenth, line by line
//
// RS_WEAR="14:19019;12:21670,14:0;-14:803" plays the buffed pre-raid fight with these pieces instead, by slot of the
// reference, a minus for an enchant, one case for each group. RS_CASE="pre raid 180" keeps the cases whose label holds these
// words, RS_OUT writes elsewhere while a rule is being worked on. RS_TRACE=1 prints one fight instead, line by line:
// RS_CASE="pre solo 45" RS_TRACE=1 enhancement_bench Stormstrike 17364.
//
// His page (ui/specs/shaman/enhancement/defaults.siml) holds the talents, the list of priorities, the raid and the drinks.
// Its second set of weapons stays empty: a Manual Crowd Pummeler that he swaps for another weapon as the fight begins is
// not one outfit, and the addon compares one.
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
	"github.com/wowsims/forever/sim/shaman/enhancement"
	"github.com/wowsims/forever/sim/siml"
	"google.golang.org/protobuf/encoding/protojson"
	goproto "google.golang.org/protobuf/proto"
)

const dir = "ui/specs/shaman/enhancement"

type sample struct {
	GearName, State, Race, Talents string
	Imbue                          string   `json:",omitempty"`
	Habits                         []string `json:",omitempty"` // the words of the change, for tests/enhancement.py
	Gear                           *proto.EquipmentSpec
	Consumes                       *proto.ConsumesSpec `json:",omitempty"`
	N                              int
	Duration                       float64
	Targets                        int
	Mob                            int `json:",omitempty"`
	Level                          int `json:",omitempty"`
	DPS, SD                        float64
	Stats, Pseudo                  []float64
	Sets                           []string              `json:",omitempty"`
	Actions                        map[string][8]float64 // casts, DPS, hits, critical hits, misses, dodges, glancing blows, ticks of one fight
	Mana                           map[string][2]float64 // events and mana kept in one fight, by source. What is spent is negative
	Auras                          map[string]float64    // seconds up
	Revision                       string
}

// One case: the page with some words changed, some pieces, a state (solo, raid, full: the drinks of the page as well).
type scenario struct {
	name     string
	gear     string // pre or bis
	state    string
	duration float64
	race     proto.Race
	change   func([]*proto.ItemSpec)
	edits    []string // old text, new text, of defaults.siml
	habits   []string
	imbue    proto.ShamanImbue
	bare     bool // no imbue at all
	talent   *talent
	code     string // talents of his own, for the lightning that needs several enemies
	mob      proto.MobType
	level    int32
	targets  int
	buffs    func(*proto.RaidBuffs, *proto.IndividualBuffs, *proto.Debuffs, *proto.PartyBuffs)
	drinks   func(*proto.ConsumesSpec)
}

// Where a talent sits in the string of the page, and how many ranks it has.
type talent struct {
	name        string
	tree, index int
	ranks       byte
}

// Every talent that changes the damage or the mana of a Shaman whom nobody hits (shaman.proto gives the order).
var talents = []talent{
	{"convection", 0, 0, '5'}, {"concussion", 0, 1, '5'}, {"elementalDevastation", 0, 2, '3'}, {"reverberation", 0, 3, '5'}, {"elementalAlacrity", 0, 4, '3'},
	{"callOfFlame", 0, 5, '3'}, {"elementalFocus", 0, 6, '1'}, {"trialByFire", 0, 8, '2'}, {"callOfThunder", 0, 12, '1'}, {"lightningOverload", 0, 13, '3'},
	{"elementalFury", 0, 14, '5'}, {"lightningMastery", 0, 15, '1'},
	{"thunderingStrikes", 1, 1, '5'}, {"ancestralKnowledge", 1, 2, '5'}, {"mentalDexterity", 1, 4, '3'}, {"elementalWeapons", 1, 6, '3'}, {"shamanisticFocus", 1, 7, '1'},
	{"flurry", 1, 10, '5'}, {"stormstrike", 1, 11, '1'}, {"mentalQuickness", 1, 14, '2'}, {"improvedStormstrike", 1, 15, '2'},
	{"maelstromWeapon", 1, 16, '5'}, {"rageOfTheFarseer", 1, 17, '1'},
	{"tidalFocus", 2, 1, '5'}, {"mindfulness", 2, 2, '3'}, {"totemicFocus", 2, 4, '5'}, {"waterShield", 2, 8, '1'}, {"restorativeTotems", 2, 10, '5'}, {"manaTideTotem", 2, 11, '1'},
	{"naturesSwiftness", 2, 13, '1'},
}

// No rank where the page has some, every rank where it has none.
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

// Several pieces at once: slot, item, slot, item... A slot under zero takes an enchant, a piece 0 leaves the slot empty.
func wear(pairs ...int32) func([]*proto.ItemSpec) {
	return func(gear []*proto.ItemSpec) {
		for i := 0; i < len(pairs); i += 2 {
			switch slot, id := pairs[i], pairs[i+1]; {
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
func short(v float64) float64 { return math.Round(v*1e4) / 1e4 }

func collect(x *proto.UnitMetrics, r *sample) {
	n := float64(r.N)
	for _, a := range x.Actions {
		v := r.Actions[key(a.Id)]
		seen := false
		for _, m := range a.Targets {
			for i, q := range []float64{float64(m.Casts), m.Damage / r.Duration, float64(m.Hits), float64(m.Crits), float64(m.Misses), float64(m.Dodges), float64(m.Glances), float64(m.Ticks + m.CritTicks)} {
				v[i] += q / n
				seen = seen || q != 0
			}
		}
		if seen {
			r.Actions[key(a.Id)] = v
		}
	}
	for _, a := range x.Resources {
		if a.Type == proto.ResourceType_ResourceTypeMana {
			v := r.Mana[key(a.Id)]
			v[0] += float64(a.Events) / n
			v[1] += a.ActualGain / n
			r.Mana[key(a.Id)] = v
		}
	}
	for _, a := range x.Auras {
		if a.UptimeSecondsAvg > 0 {
			r.Auras[key(a.Id)] += a.UptimeSecondsAvg
		}
	}
}

// The page, with some of its words changed.
func page(edits []string) *proto.IndividualSimSettings {
	path := dir + "/defaults.siml"
	src, err := siml.ReadSource(path)
	if err != nil {
		panic(err)
	}
	text := string(src)
	for i := 0; i+1 < len(edits); i += 2 {
		if strings.Count(text, edits[i]) < 1 {
			panic("defaults.siml has no " + edits[i])
		}
		text = strings.ReplaceAll(text, edits[i], edits[i+1])
	}
	names, err := siml.DefaultNames()
	if err != nil {
		panic(err)
	}
	f, err := siml.Parse(path, []byte(text), names, siml.ReadSource)
	if err != nil {
		panic(err)
	}
	return f.Settings
}

// The statistics of characters listed in a file, one line of settings each (proto.IndividualSimSettings), written with them.
// With n, what they deal in n fights as well.
func sheets(filename string, n int) {
	raw, err := os.ReadFile(os.Getenv("RS_IN"))
	var list []json.RawMessage
	if err == nil {
		err = json.Unmarshal(raw, &list)
	}
	if err != nil {
		panic(err)
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	own := page(nil).GetPlayer()
	var lines []string
	for i, one := range list {
		// The file it writes is a list as well: a new revision computes the same characters again.
		var again struct{ Settings json.RawMessage }
		if json.Unmarshal(one, &again) == nil && again.Settings != nil {
			one = again.Settings
		}
		settings := &proto.IndividualSimSettings{}
		if err := protojson.Unmarshal(one, settings); err != nil {
			panic(err)
		}
		p := settings.GetPlayer()
		p.Name, p.Class, p.Rotation = "Shaman", proto.Class_ClassShaman, &proto.APLRotation{}
		enc := core.MakeSingleTargetEncounter(0)
		row := struct {
			Settings      json.RawMessage
			Stats, Pseudo []float64             `json:",omitempty"`
			DPS, SD       float64               `json:",omitempty"`
			N             int                   `json:",omitempty"`
			Revision      string                `json:",omitempty"`
			Actions       map[string][8]float64 `json:",omitempty"`
			Mana          map[string][2]float64 `json:",omitempty"`
		}{Settings: one}
		if n > 0 {
			// How long, how many, which creature: from the settings. The rest is the page's, as in the other cases.
			p.Rotation, p.DistanceFromTarget, p.ReactionTimeMs, p.ReactionTimeMaxMs = own.GetRotation(), own.GetDistanceFromTarget(), own.GetReactionTimeMs(), own.GetReactionTimeMaxMs()
			enc.Duration, enc.Targets = settings.GetEncounter().GetDuration(), nil
			for _, t := range settings.GetEncounter().GetTargets() {
				target := core.FreshDefaultTargetConfig()
				target.Level, target.MobType = t.GetLevel(), t.GetMobType()
				enc.Targets = append(enc.Targets, target)
			}
		}
		raid := core.SinglePlayerRaidProto(p, settings.GetPartyBuffs(), settings.GetRaidBuffs(), settings.GetDebuffs())
		stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0].FinalStats
		row.Stats, row.Pseudo = stats.Stats, stats.PseudoStats
		if os.Getenv("RS_TRACE") != "" {
			if one, _ := strconv.Atoi(os.Getenv("RS_ONE")); one == i {
				seed, _ := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64)
				fmt.Println(core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: max(seed, 1), Debug: true}}).Logs)
			}
			continue
		}
		if n > 0 {
			r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: int64(12345 + i)}})
			if r.Error != nil {
				panic(r.Error)
			}
			player := r.RaidMetrics.Parties[0].Players[0]
			did := sample{N: n, Duration: enc.Duration, Actions: map[string][8]float64{}, Mana: map[string][2]float64{}, Auras: map[string]float64{}}
			collect(player, &did)
			for _, pet := range player.Pets {
				collect(pet, &did)
			}
			for k, v := range did.Actions {
				for j := range v {
					v[j] = short(v[j])
				}
				did.Actions[k] = v
			}
			for k, v := range did.Mana {
				did.Mana[k] = [2]float64{short(v[0]), short(v[1])}
			}
			row.DPS, row.SD, row.N, row.Revision = player.Dps.Avg, player.Dps.Stdev, n, strings.TrimSpace(string(hash))
			// The stored file keeps the damage alone: the rest serves to find a cause.
			if os.Getenv("RS_OUT") != "" {
				row.Actions, row.Mana = did.Actions, did.Mana
			} else {
				row.Stats, row.Pseudo = nil, nil
			}
		}
		line, err := json.Marshal(row)
		if err != nil {
			panic(err)
		}
		lines = append(lines, string(line))
	}
	if os.Getenv("RS_TRACE") != "" {
		return
	}
	if err := os.WriteFile(filename, []byte("[\n"+strings.Join(lines, ",\n")+"\n]\n"), 0644); err != nil {
		panic(err)
	}
	fmt.Println(len(lines), "characters")
}

func options(imbue proto.ShamanImbue) *proto.Player_EnhancementShaman {
	return &proto.Player_EnhancementShaman{EnhancementShaman: &proto.EnhancementShaman{Options: &proto.EnhancementShaman_Options{ClassOptions: &proto.ShamanOptions{ImbueMh: imbue}}}}
}

const windfury = proto.ShamanImbue_WindfuryWeapon

// The usual cases: three states, three lengths, the two outfits of his page, his five peoples, a few pieces changed.
func usual() []scenario {
	var list []scenario
	for _, state := range []string{"solo", "raid", "full"} {
		for _, gear := range []string{"pre", "bis"} {
			for _, seconds := range []float64{45, 180, 300} {
				list = append(list, scenario{name: gear, gear: gear, state: state, duration: seconds})
			}
		}
	}
	row := func(s scenario) {
		s.gear, s.state, s.duration = "pre", "raid", 180
		list = append(list, s)
	}
	for _, race := range []proto.Race{proto.Race_RaceOrc, proto.Race_RaceTroll, proto.Race_RaceTauren, proto.Race_RaceWindshaperSkyborne} {
		row(scenario{name: "pre", race: race})
	}
	// One slot changes at a time. The enchant stays on a replacement.
	row(scenario{name: "weapon", change: wear(14, 278217)})
	row(scenario{name: "no_trinket", change: wear(13, 0)})
	row(scenario{name: "no_chest", change: wear(4, 0)})
	row(scenario{name: "no_ring", change: wear(10, 0)})
	row(scenario{name: "no_relic", change: wear(16, 0)})
	row(scenario{name: "no_enchant", change: wear(-14, 0)})
	return list
}

// Changes of gear, one at a time on the buffed pre-raid fight: weapons of other speeds and kinds, enchants, oils, sets. The
// pieces with an effect of their own are played one by one by tools/enhancement_wear.py.
func gears() []scenario {
	row := func(name string, pairs ...int32) scenario {
		return scenario{name: name, gear: "pre", state: "raid", duration: 180, change: wear(pairs...)}
	}
	oil := func(name string, id int32) scenario {
		s := row(name)
		s.drinks = func(c *proto.ConsumesSpec) { c.MhImbueId = id }
		return s
	}
	list := []scenario{
		row("pre"),
		// Two hands: slow, quicker, quick, then the mace that is used. The enchant stays.
		row("mace", 14, 18867), row("axe", 14, 21134), row("staff", 14, 278477), row("sulfuras", 14, 17182), row("crowd_pummeler", 14, 9449), row("nightfall", 14, 19169),
		// One hand beside a shield or a tome. The enchant of a weapon for two hands stays off.
		row("one_hand_shield", 14, 18866, -14, 1900, 15, 18826), row("dagger_tome", 14, 18838, -14, 2504, 15, 23468), row("flurry_axe_shield", 14, 871, -14, 1900, 15, 18826),
		row("ironfoe_shield", 14, 11684, -14, 803, 15, 21610), row("one_hand_alone", 14, 18828, -14, 0),
		row("crusader", -14, 1900), row("fiery", -14, 803), row("counterweight", -14, 34), row("agility", -14, 2646), row("impact", -14, 1896), row("grand_arcanist", -14, 7941), row("grand_sorcerer", -14, 7942),
		oil("shadow_oil", 3824), oil("frost_oil", 3829), oil("weightstone", 12643), oil("wizard_oil", 20750), oil("elemental_stone", 18262),
		row("hand_of_justice", 13, 11815), row("card_maelstrom", 13, 19289), row("ephemeral_power", 13, 18820), row("eye_of_moam", 13, 21473), row("jom_gabbar", 13, 23570), row("mindtap", 13, 18371), row("justice_and_card", 12, 11815, 13, 19289),
	}
	// Sets, with the pieces of the page elsewhere: Spiritcaller's Rage and Storm, Stormcaller, Earthshatterer, The Elements,
	// Wildheart, Beaststalker, Gladiator, Bloodmail, Necropile, then what a Shaman of the arenas wears.
	for _, q := range []struct {
		name  string
		items []int32
	}{
		{"set_2110_5", []int32{0, 280957, 2, 280956, 4, 280955, 6, 280952, 8, 280954}}, {"set_2110_4", []int32{0, 280957, 2, 280956, 4, 280955, 8, 280954}},
		{"set_2111_5", []int32{0, 280963, 2, 280962, 4, 280961, 6, 280958, 8, 280960}}, {"set_501", []int32{0, 21372, 2, 21376, 4, 21374, 8, 21375, 9, 21373}},
		{"set_527", []int32{0, 22466, 2, 22467, 4, 22464, 5, 22471, 6, 22469, 7, 22470, 8, 22465, 9, 22468}}, {"set_187", []int32{0, 16667, 2, 16669, 4, 16666, 5, 16671, 6, 16672, 7, 16673, 8, 16668, 9, 16670}},
		{"set_185", []int32{0, 16720, 2, 16718, 4, 16706, 5, 16714, 6, 16717, 7, 16716}}, {"set_186", []int32{0, 16677, 2, 16679, 4, 16674, 5, 16681, 6, 16676}},
		{"set_1", []int32{0, 11729, 2, 277117, 4, 11726, 6, 11730, 8, 11728}}, {"set_123", []int32{4, 14611, 6, 14615, 7, 14614}}, {"set_122", []int32{2, 14633, 4, 14626, 5, 14629}},
		{"set_538", []int32{0, 23259, 2, 23260, 4, 22876, 6, 22867, 8, 22887, 9, 22857}}, {"set_386", []int32{0, 272543, 2, 272545, 4, 272542, 6, 272539, 8, 272544, 9, 272538}},
	} {
		list = append(list, row(q.name, q.items...))
	}
	return list
}

// How he plays, who he is, what sits on his weapon, what the group and the target are, on the same fight. The words of the
// addon's options go with each case (tests/enhancement_check.py): "air=grace", "noFlame", "+battleShout", "!sunder".
func habits() []scenario {
	row := func(name string, s scenario, words ...string) scenario {
		s.name, s.gear, s.state, s.duration, s.habits = name, "pre", "raid", 180, words
		return s
	}
	const (
		wind   = "  cast windfury_totem if totem_remaining_time(air) <= 2s\n"
		earth  = "  cast strength_of_earth_totem if totem_remaining_time(earth) <= 2s\n"
		spring = "  cast mana_spring_totem if totem_remaining_time(water) <= 2s\n"
		magma  = "  cast magma_totem if totem_remaining_time(fire) <= 2s\n"
	)
	// No totem of the group: his own then count.
	alone := func(r *proto.RaidBuffs, _ *proto.IndividualBuffs, _ *proto.Debuffs, _ *proto.PartyBuffs) {
		r.WindfuryTotem, r.StrengthOfEarthTotem, r.GraceOfAirTotem = false, 0, 0
	}
	mine := []string{"-windfuryTotem", "-strengthOfEarthTotem", "-graceOfAirTotem"}
	with := func(words ...string) []string { return append(slices.Clone(mine), words...) }
	list := []scenario{
		row("pre", scenario{}),
		row("flametongue", scenario{imbue: proto.ShamanImbue_FlametongueWeapon}), row("frostbrand", scenario{imbue: proto.ShamanImbue_FrostbrandWeapon}),
		row("rockbiter", scenario{imbue: proto.ShamanImbue_RockbiterWeapon}), row("no_imbue", scenario{bare: true}),
		row("no_flame_shock", scenario{edits: []string{"  multidot(flame_shock, max_dots=1, max_overlap=0ms)\n", ""}}, "noFlame"),
		row("no_stormstrike", scenario{edits: []string{"  cast stormstrike\n", ""}}, "noStorm"),
		row("no_lightning_bolt", scenario{edits: []string{"num_stacks(include_reaction_time=true) == 5", "num_stacks(include_reaction_time=true) == 6"}}, "noBolt"),
		row("no_earth_shock", scenario{edits: []string{"  cast earth_shock\n", ""}}, "shock=none"),
		row("frost_shock", scenario{edits: []string{"cast earth_shock", "cast frost_shock"}}, "shock=frost"),
		row("no_fire_nova", scenario{edits: []string{"  cast fire_nova\n", ""}}, "noNova"),
		row("searing_totem", scenario{edits: []string{"cast magma_totem", "cast searing_totem"}}, "fire=searing"),
		row("no_fire_totem", scenario{edits: []string{magma, "", "  -1s cast magma_totem\n", ""}}, "fire=none"),
		row("no_mana_spring", scenario{edits: []string{spring, "", "  -3s cast mana_spring_totem\n", ""}}, "noSpring"),
		row("no_rage_of_the_farseer", scenario{edits: []string{"  autocast_other_cooldowns\n", "  cast item.blackhands_breadth\n"}}, "noRage"),
		row("own_totems", scenario{buffs: alone}, mine...),
		row("grace_of_air", scenario{buffs: alone, edits: []string{"cast windfury_totem", "cast grace_of_air_totem"}}, with("air=grace")...),
		row("no_air_totem", scenario{buffs: alone, edits: []string{wind, "", "  -4s cast windfury_totem\n", ""}}, with("air=none")...),
		row("no_earth_totem", scenario{buffs: alone, edits: []string{earth, "", "  -2s cast strength_of_earth_totem\n", ""}}, with("noEarth")...),
		row("book_strength", scenario{buffs: alone, edits: []string{"cast strength_of_earth_totem", "cast strength_of_earth_totem_rank5"}}, with("bookStrength")...),
		row("book_grace", scenario{buffs: alone, edits: []string{"cast windfury_totem", "cast grace_of_air_totem_rank3"}}, with("air=grace", "bookGrace")...),
		row("book_flame_shock", scenario{edits: []string{"multidot(flame_shock,", "multidot(flame_shock_rank6,"}}, "bookFlame"),
		row("no_judgement_of_wisdom", scenario{buffs: func(_ *proto.RaidBuffs, _ *proto.IndividualBuffs, d *proto.Debuffs, _ *proto.PartyBuffs) {
			d.JudgementOfWisdom = false
		}}, "-judgementOfWisdom"),
		row("no_curse_of_elements", scenario{buffs: func(_ *proto.RaidBuffs, _ *proto.IndividualBuffs, d *proto.Debuffs, _ *proto.PartyBuffs) {
			d.CurseOfElements = false
		}}, "!curseOfElements"),
		row("no_sunder", scenario{buffs: func(_ *proto.RaidBuffs, _ *proto.IndividualBuffs, d *proto.Debuffs, _ *proto.PartyBuffs) {
			d.SunderArmor = false
		}}, "!sunder"),
		row("level_60", scenario{level: 60}), row("level_62", scenario{level: 62}),
		row("beast", scenario{mob: proto.MobType_MobTypeBeast}), row("undead", scenario{mob: proto.MobType_MobTypeUndead}),
	}
	// Against one kind of creature: two relics, a trinket, a set, an axe, and the race that hurts Elementals more.
	for _, q := range []struct {
		name  string
		mob   proto.MobType
		race  proto.Race
		items []int32
	}{
		{"elders_beast", proto.MobType_MobTypeBeast, 0, []int32{16, 278963}}, {"undergrove_undead", proto.MobType_MobTypeUndead, 0, []int32{16, 278440}},
		{"champion_undead", proto.MobType_MobTypeUndead, 0, []int32{13, 23206}}, {"rotcleaver_undead", proto.MobType_MobTypeUndead, 0, []int32{14, 278217}},
		{"spiritcaller_elemental", proto.MobType_MobTypeElemental, 0, []int32{0, 280957, 2, 280956, 4, 280955, 8, 280954}},
		{"skyborne_elemental", proto.MobType_MobTypeElemental, proto.Race_RaceWindshaperSkyborne, nil},
	} {
		list = append(list, row(q.name, scenario{mob: q.mob, race: q.race, change: wear(q.items...)}))
	}
	return list
}

func main() {
	enhancement.RegisterEnhancementShaman()
	common.RegisterAllEffects()
	kind := os.Getenv("RS_KIND")
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	if kind == "sheets" || kind == "any" {
		filename := "../../tests/enhancement_sheets.json"
		if kind == "any" {
			filename = "../../tests/enhancement_any_refs.json"
		} else {
			n = 0
		}
		if out := os.Getenv("RS_OUT"); out != "" {
			filename = out
		}
		sheets(filename, n)
		return
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	var list []scenario
	filename := "../../tests/enhancement_refs.json"
	variation, _ := strconv.ParseFloat(os.Getenv("RS_VARIATION"), 64)
	if variation > 0 {
		filename = "../../tests/enhancement_varied_refs.json"
	}
	switch kind {
	case "":
		list = usual()
	case "gear":
		list = gears()
	case "habits":
		list = habits()
	case "talents":
		list = []scenario{{name: "pre", gear: "pre", state: "raid", duration: 180}}
		for i := range talents {
			list = append(list, scenario{name: talents[i].name, gear: "pre", state: "raid", duration: 180, talent: &talents[i]})
		}
	default:
		panic("RS_KIND")
	}
	if kind != "" {
		filename = "../../tests/enhancement_" + kind + "_refs.json"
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
		if kind == "" {
			list = []scenario{{name: "pre", gear: "pre", state: "raid", duration: 180}, {name: "bis", gear: "bis", state: "raid", duration: 180}, {name: "pre", gear: "pre", state: "solo", duration: 45},
				// Chain Lightning asks for three points of Elemental Alacrity: with every talent of the lightning, one by one more than he can have.
				{name: "lightning", gear: "pre", state: "raid", duration: 180, code: "0533331020001351-055030110051212151-01"}}
			filename = "../../tests/enhancement_multi_refs.json"
		}
	}
	if s := os.Getenv("RS_WEAR"); s != "" {
		list, filename = nil, ""
		for _, group := range strings.Split(s, ";") {
			var pairs []int32
			for _, v := range strings.FieldsFunc(group, func(r rune) bool { return r == ',' || r == ':' }) {
				k, err := strconv.Atoi(v)
				if err != nil {
					panic(err)
				}
				pairs = append(pairs, int32(k))
			}
			list = append(list, scenario{name: group, gear: "pre", state: "raid", duration: 180, change: wear(pairs...)})
		}
	}
	if out := os.Getenv("RS_OUT"); out != "" {
		filename = out
	}
	tracing, wanted := os.Getenv("RS_TRACE") != "", os.Getenv("RS_CASE")
	var output []sample
	for _, s := range list {
		if state := os.Getenv("RS_STATE"); state != "" {
			s.state = state
		}
		label := fmt.Sprintf("%s %s %.0f", s.name, s.state, s.duration)
		if !slices.ContainsFunc(strings.Split(wanted, ","), func(w string) bool { return strings.Contains(label+" ", w) }) {
			continue
		}
		settings := page(s.edits)
		own := settings.GetPlayer()
		if s.race == proto.Race_RaceUnknown {
			s.race = own.GetRace()
		}
		code := own.GetTalentsString()
		if s.talent != nil {
			code = s.talent.turn(code)
		}
		if s.code != "" {
			code = s.code
		}
		if v := os.Getenv("RS_TALENTS"); v != "" {
			code = v
		}
		gear := own.GetEquipment()
		if s.gear == "pre" {
			gear = core.GetGearSet(dir+"/gear_sets", "pre_raid").GearSet
		}
		gear = goproto.Clone(gear).(*proto.EquipmentSpec)
		if s.change != nil {
			s.change(gear.Items)
		}
		imbue := windfury
		if s.imbue != proto.ShamanImbue_NoImbue || s.bare {
			imbue = s.imbue
		}
		p := &proto.Player{
			Name: "Enhancement", Race: s.race, Class: proto.Class_ClassShaman, Equipment: gear, TalentsString: code, Consumables: &proto.ConsumesSpec{}, Buffs: &proto.IndividualBuffs{},
			Rotation: own.GetRotation(), Profession1: own.GetProfession1(), Profession2: own.GetProfession2(),
			// The settings of his page: he stands within reach and reacts in a tenth of a second.
			DistanceFromTarget: own.GetDistanceFromTarget(), ReactionTimeMs: own.GetReactionTimeMs(), ReactionTimeMaxMs: own.GetReactionTimeMaxMs(),
			Spec: options(imbue),
		}
		rb, pb := &proto.RaidBuffs{}, &proto.PartyBuffs{}
		// The same boss for every class, whatever the raid (tools/class_bench.go).
		debuffs := &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true}
		if s.state != "solo" {
			rb, pb, p.Buffs = settings.GetRaidBuffs(), settings.GetPartyBuffs(), own.GetBuffs()
			debuffs.JudgementOfWisdom = true
		}
		if s.state == "full" {
			// What his page drinks, eats, throws and puts on his weapon. One explosive: the addon keeps no sapper charge beside it.
			c := own.GetConsumables()
			p.Consumables = &proto.ConsumesSpec{FlaskId: c.FlaskId, FoodId: c.FoodId, ConjuredId: c.ConjuredId, ExplosiveId: c.ExplosiveId, MhImbueId: c.MhImbueId, ResourcePotId: c.ResourcePotId, ElixirIds: c.ElixirIds,
				ExtraIds: slices.DeleteFunc(slices.Clone(c.ExtraIds), func(id int32) bool { return id == 10646 })}
		}
		if s.drinks != nil {
			s.drinks(p.Consumables)
		}
		if s.buffs != nil {
			s.buffs(rb, p.Buffs, debuffs, pb)
		}
		raid := core.SinglePlayerRaidProto(p, pb, rb, debuffs)
		for _, count := range counts {
			if s.targets > 0 {
				count = s.targets
			}
			enc := core.MakeSingleTargetEncounter(0)
			enc.Duration, enc.DurationVariation = s.duration, variation
			// One of its own: the default target is shared, and what a case changes in it would stay for the next ones.
			enc.Targets[0] = core.FreshDefaultTargetConfig()
			enc.Targets[0].MobType = s.mob
			if s.level > 0 {
				enc.Targets[0].Level = s.level
			}
			for len(enc.Targets) < count {
				enc.Targets = append(enc.Targets, enc.Targets[0])
			}
			if tracing {
				seed, _ := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64)
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: max(seed, 1), Debug: true}})
				if r.Error != nil {
					panic(r.Error)
				}
				fmt.Println("==", label, count, "targets")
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
			row := sample{GearName: s.name, State: s.state, Race: strings.TrimPrefix(s.race.String(), "Race"), Talents: code, Habits: s.habits, Gear: gear, N: n, Duration: s.duration, Targets: count, Mob: int(s.mob), Level: int(s.level),
				DPS: player.Dps.Avg, SD: player.Dps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
				Actions: map[string][8]float64{}, Mana: map[string][2]float64{}, Auras: map[string]float64{}, Revision: strings.TrimSpace(string(hash))}
			if imbue != windfury {
				row.Imbue = imbue.String()
			}
			if s.state == "full" || s.drinks != nil {
				row.Consumes = p.Consumables
			}
			collect(player, &row)
			for _, pet := range player.Pets {
				collect(pet, &row)
			}
			for k, v := range row.Actions {
				for i := range v {
					v[i] = short(v[i])
				}
				row.Actions[k] = v
			}
			for k, v := range row.Mana {
				row.Mana[k] = [2]float64{short(v[0]), short(v[1])}
			}
			for k, v := range row.Auras {
				row.Auras[k] = short(v)
			}
			fmt.Printf("%s x%d %s %.1f (%.1f)\n", label, count, row.Race, row.DPS, row.SD)
			output = append(output, row)
		}
	}
	if tracing {
		return
	}
	if filename == "" {
		panic("RS_WEAR needs RS_OUT")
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
