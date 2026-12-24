// Reference numbers of the area bonuses ("biomes"), for tests/biomes.py. Run from the WoWSims checkout
// with -tags=with_db: RS_TRIALS=2000 go run -tags=with_db ../../tools/area_bench.go
// The sheet of ComputeStats leaves area stats out (sim/core/character.go registerAreaStatsAura). Each row
// is the sheet outside the areas, plus what they change on the character once the fight has started.
package main

import (
	"encoding/json"
	"fmt"
	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/core/simsignals"
	"github.com/wowsims/forever/sim/hunter"
	"github.com/wowsims/forever/sim/paladin/retribution"
	"github.com/wowsims/forever/sim/rogue"
	"github.com/wowsims/forever/sim/siml"
	googleProto "google.golang.org/protobuf/proto"
	"os"
	"os/exec"
	"slices"
	"strconv"
	"strings"
)

type row struct {
	Class, Name   string
	Gear          map[int]int32 // Position in the equipment list (ItemSlot) to the item put there.
	Areas         []int32
	Zone, Flask   int32
	N             int     `json:",omitempty"`
	DPS, SD       float64 `json:",omitempty"`
	Stats, Pseudo []float64
	Actions       map[string][2]float64 `json:",omitempty"`
}
type build struct {
	class, name string
	player      *proto.Player
	raid        *proto.RaidBuffs
}

// The project's tests folder. RS_TESTS replaces it when .ref/forever is a link to a shared copy.
var root = "../../tests/"

func rogueBuild() build {
	var builds []struct{ Talents, File string }
	data, err := os.ReadFile(root + "builds.json")
	if err != nil {
		panic(err)
	}
	if err = json.Unmarshal(data, &builds); err != nil {
		panic(err)
	}
	b := builds[2] // Combat, sinister strike, pre-raid: the third profile of tests/reference_raid.json.
	path := "ui/specs/rogue/dps/"
	rot := core.GetAplRotation(path+"apls", "default").Rotation
	for _, v := range rot.ValueVariables {
		switch v.Name {
		case "Use Slice and Dice":
			v.Value.GetConst().Val = "true"
		case "Use Backstab":
			v.Value.GetConst().Val = "false"
		}
	}
	p := &proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Rotation: rot, TalentsString: b.Talents,
		Equipment: core.GetGearSet(path+"gear_sets", b.File).GearSet, ReactionTimeMs: 10, DistanceFromTarget: 5,
		Buffs: &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1},
		Consumables: &proto.ConsumesSpec{MhWeaponImbueId: 8985, OhWeaponImbueId: 8928, FlaskId: 274275, ElixirIds: []int32{13452, 250335, 247755},
			ExtraIds: []int32{12460, 12451, 8412, 12217}, FoodId: 250072, OffensivePotId: 250943, ConjuredId: 7676, MhImbueId: 18262, OhImbueId: 18262}}
	p = core.WithSpec(p, &proto.Player_Rogue{Rogue: &proto.Rogue{Options: &proto.Rogue_Options{ClassOptions: &proto.RogueOptions{}}}})
	return build{"ROGUE", "combat", p, &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true}}
}

// The buffed pre-raid case of tools/class_bench.go.
func manaBuild(class, name, dir, apl, pre string, id proto.Class) build {
	f, err := siml.ReadFile(dir + "/builds/" + name + ".siml")
	if err != nil {
		panic(err)
	}
	p := f.Settings.Player
	// The file of a Paladin's build wears the outfit of the raid.
	if pre != "" {
		p.Equipment = core.GetGearSet(dir+"/gear_sets", pre).GearSet
	}
	p.Name = name
	p.Race = proto.Race_RaceHuman
	p.Class = id
	p.Consumables = &proto.ConsumesSpec{}
	p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
	p.Rotation = core.GetAplRotation(dir+"/apls", apl).Rotation
	return build{class, name, p, &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true, ArcaneIntellect: true}}
}

// The character once the fight has started.
func started(raid *proto.Raid, enc *proto.Encounter) ([]float64, []float64) {
	sim := core.NewSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: 1}}, simsignals.CreateSignals())
	sim.Reset()
	c := sim.Raid.Parties[0].Players[0].GetCharacter()
	return c.GetStats().ToProtoArray(), c.GetPseudoStatsProto()
}

func run(b build, gear map[int]int32, areas []int32, zone, flask int32, n int) row {
	p := googleProto.Clone(b.player).(*proto.Player)
	for slot, id := range gear {
		enchant := p.Equipment.Items[slot].GetEnchant()
		if slot >= 10 && slot <= 13 {
			enchant = 0
		}
		p.Equipment.Items[slot] = &proto.ItemSpec{Id: id, Enchant: enchant}
	}
	if flask != 0 {
		p.Consumables.FlaskId = flask
	}
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, b.raid, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration = 180
	enc.Targets[0].Stats[27] = 3731
	enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
	enc.ZoneId = zone
	r := row{Class: b.class, Name: b.name, Gear: gear, Areas: areas, Zone: zone, Flask: flask}
	sheet := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0].FinalStats
	r.Stats, r.Pseudo = sheet.Stats, sheet.PseudoStats
	if len(areas) > 0 {
		outStats, outPseudo := started(raid, enc)
		for _, a := range areas {
			enc.AreaTypes = append(enc.AreaTypes, proto.AreaType(a))
		}
		inStats, inPseudo := started(raid, enc)
		for i := range r.Stats {
			r.Stats[i] += inStats[i] - outStats[i]
		}
		for i := range r.Pseudo {
			r.Pseudo[i] += inPseudo[i] - outPseudo[i]
		}
	}
	if n > 0 {
		out := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
		if out.Error != nil {
			panic(out.Error)
		}
		player := out.RaidMetrics.Parties[0].Players[0]
		r.N, r.DPS, r.SD, r.Actions = n, player.Dps.Avg, player.Dps.Stdev, map[string][2]float64{}
		for _, a := range player.Actions {
			for _, m := range a.Targets {
				if m.Damage <= 0 {
					continue
				}
				key := strconv.Itoa(int(a.Id.GetSpellId()))
				if key == "0" {
					key = strings.Join(strings.Fields(a.Id.String()), " ")
				}
				v := r.Actions[key]
				r.Actions[key] = [2]float64{v[0] + float64(m.Casts)/float64(n), v[1] + m.Damage/float64(n)/enc.Duration}
			}
		}
		fmt.Printf("%s %s %v areas %v zone %d flask %d: %.1f\n", b.class, b.name, gear, areas, zone, flask, r.DPS)
	}
	return r
}

func main() {
	hunter.RegisterHunter()
	retribution.RegisterRetributionPaladin()
	rogue.RegisterRogue()
	common.RegisterAllEffects()
	if folder := os.Getenv("RS_TESTS"); folder != "" {
		root = folder + "/"
	}
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	hunters, paladins := "ui/specs/hunter/dps", "ui/specs/paladin/retribution"
	builds := []build{rogueBuild(),
		manaBuild("HUNTER", "sv_melee", hunters, "melee", "", proto.Class_ClassHunter),
		manaBuild("HUNTER", "mm", hunters, "turret", "", proto.Class_ClassHunter),
		manaBuild("PALADIN", "unsealed_wrath", paladins, "default", "default", proto.Class_ClassPaladin),
		manaBuild("PALADIN", "holy_shock", paladins, "holy_shock", "holy_shock", proto.Class_ClassPaladin)}
	slot := map[proto.ItemType]int{1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 8, 10: 9, 11: 10, 12: 12, 13: 14}
	stats, fights := []row{}, []row{}
	// Every item of the database that states area stats, outside and inside each of its areas.
	ids := []int32{}
	data, err := os.ReadFile("assets/database/db.json")
	if err != nil {
		panic(err)
	}
	var db struct {
		Items []struct {
			Id             int32
			Type           proto.ItemType
			ScalingOptions map[string]struct{ AreaStats []struct{ AreaType int32 } }
		}
	}
	if err = json.Unmarshal(data, &db); err != nil {
		panic(err)
	}
	for i, b := range builds {
		if i == 2 || i == 4 {
			continue
		}
		for _, item := range db.Items {
			for _, area := range item.ScalingOptions["0"].AreaStats {
				gear := map[int]int32{slot[item.Type]: item.Id}
				stats = append(stats, run(b, gear, nil, 0, 0, 0), run(b, gear, []int32{area.AreaType}, 0, 0, 0))
				if !slices.Contains(ids, item.Id) {
					ids = append(ids, item.Id)
				}
			}
		}
		// Several areas at once, one of them twice; the three pieces of Eskhandar by night; the four flasks.
		mixed := map[int]int32{1: 279863, 10: 278433, 12: 19120, 13: 12930}
		stats = append(stats, run(b, mixed, nil, 0, 0, 0), run(b, mixed, []int32{1, 7, 1, 2}, 0, 0, 0), run(b, mixed, []int32{1, 5, 7, 10}, 0, 0, 0))
		eskhandar := map[int]int32{1: 18205, 3: 18204, 14: 18203}
		stats = append(stats, run(b, eskhandar, []int32{11}, 0, 0, 0), run(b, eskhandar, []int32{12}, 0, 0, 0))
		for flask := int32(274273); flask <= 274276; flask++ {
			for _, zone := range []int32{0, 616, 16871, 17185, 2159} {
				stats = append(stats, run(b, nil, nil, zone, flask, 0))
			}
		}
	}
	fmt.Println(len(ids), "items with area stats,", len(stats), "sheets")
	defias := map[int]int32{0: 287019, 2: 276741, 4: 287020, 8: 276746, 9: 287021}
	type fight struct {
		builds []int
		gear   map[int]int32
		areas  []int32
	}
	for _, f := range []fight{
		{[]int{0, 1, 2, 3}, map[int]int32{12: 19120}, []int32{1}},
		{[]int{0, 1, 2, 3}, map[int]int32{12: 249470}, []int32{9}},
		{[]int{0, 1, 2, 3}, map[int]int32{12: 270226}, []int32{1}},
		{[]int{0, 2, 4}, map[int]int32{12: 274760}, []int32{3}},
		{[]int{0, 1}, map[int]int32{14: 278224}, []int32{3}},
		{[]int{0, 1}, defias, []int32{5}},
		{[]int{0, 1}, map[int]int32{9: 278930}, []int32{13}},
		{[]int{0, 1, 3}, map[int]int32{10: 278433}, []int32{7}},
		{[]int{1, 2}, map[int]int32{8: 278611}, []int32{3}},
		{[]int{3, 4}, map[int]int32{2: 278915}, []int32{2}},
		{[]int{4}, map[int]int32{12: 270225}, []int32{1}},
		{[]int{4}, map[int]int32{5: 278545}, []int32{11}},
	} {
		for _, i := range f.builds {
			fights = append(fights, run(builds[i], f.gear, nil, 0, 0, n), run(builds[i], f.gear, f.areas, 0, 0, n))
		}
	}
	// One line per case keeps the file readable and small.
	lines := func(rows []row) string {
		out := make([]string, len(rows))
		for i, r := range rows {
			raw, err := json.Marshal(r)
			if err != nil {
				panic(err)
			}
			out[i] = string(raw)
		}
		return strings.Join(out, ",\n")
	}
	raw := fmt.Sprintf("{\"Revision\":%q,\n\"Stats\":[\n%s\n],\n\"Fights\":[\n%s\n]}\n", strings.TrimSpace(string(hash)), lines(stats), lines(fights))
	if err = os.WriteFile(root+"area_refs.json", []byte(raw), 0644); err != nil {
		panic(err)
	}
}
