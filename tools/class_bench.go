// Offline reference runner for the two mana classes. Run from the WoWSims checkout with -tags=with_db.
package main

import (
	"encoding/json"
	"fmt"
	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/hunter"
	"github.com/wowsims/forever/sim/paladin/retribution"
	"github.com/wowsims/forever/sim/siml"
	"os"
	"os/exec"
	"strconv"
	"strings"
)

type sample struct {
	Name, Talents, GearName, Pet string
	Revision                     string
	Gear                         *proto.EquipmentSpec
	N                            int
	Duration                     float64
	Buffed                       bool
	DPS, SD                      float64
	Stats, Pseudo                []float64
	Sets                         []string
	Actions                      map[string][2]float64
	Targets                      int
}

// Adds up what each action deals to the first foes units, which are the targets: a shield breaker also hurts its wearer.
func collect(x *proto.UnitMetrics, prefix string, foes int, r *sample) {
	for _, a := range x.Actions {
		for _, m := range a.Targets {
			key := strconv.Itoa(int(a.Id.GetSpellId()))
			if key == "0" {
				// protobuf deliberately varies the spacing of String() between builds.
				key = strings.Join(strings.Fields(a.Id.String()), " ")
			}
			if m.Damage <= 0 || int(m.UnitIndex) >= foes {
				continue
			}
			v := r.Actions[prefix+key]
			v[0] += float64(m.Casts) / float64(r.N)
			v[1] += m.Damage / float64(r.N) / r.Duration
			r.Actions[prefix+key] = v
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+"/", foes, r)
	}
}
func main() {
	hunter.RegisterHunter()
	retribution.RegisterRetributionPaladin()
	common.RegisterAllEffects()
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	var output []sample
	pets := os.Getenv("RS_PETS") != ""
	filename := "../../tests/combat_refs.json"
	if pets {
		filename = "../../tests/pet_refs.json"
	}
	// RS_TARGETS="2,3,4,8" replays the buffed pre-raid case against several identical targets.
	counts := []int{1}
	multi := os.Getenv("RS_TARGETS") != ""
	if multi {
		counts = nil
		for _, v := range strings.Split(os.Getenv("RS_TARGETS"), ",") {
			k, err := strconv.Atoi(strings.TrimSpace(v))
			if err != nil || k < 1 || k > 20 {
				panic("RS_TARGETS")
			}
			counts = append(counts, k)
		}
		filename = "../../tests/multi_refs.json"
	}
	// RS_VARIATION=5 draws each fight's length within that many seconds of the nominal one. A fixed
	// length makes mana-starved rotations hinge on a few points of mana; the spread averages that out.
	variation, _ := strconv.ParseFloat(os.Getenv("RS_VARIATION"), 64)
	if variation > 0 {
		filename = "../../tests/varied_refs.json"
	}
	// RS_READY=1 replays the two buffed cases with the whole preparation that the addon gives for a raid
	// (ManaProfiles.lua): flask, food, elixirs, mana potion, explosive, and a stone or an oil on the weapons.
	ready := os.Getenv("RS_READY") != ""
	if ready {
		filename = "../../tests/ready_refs.json"
	}
	if out := os.Getenv("RS_OUT"); out != "" {
		filename = out
	}
	// RS_ONLY=unsealed_wrath keeps one build. RS_WEAR="14:12790;12:17111" replays its buffed pre-raid case with other
	// pieces, one case for each semicolon: 14:12790 an item by slot of the reference, -14:803 the enchant of slot 14, +14:3824
	// a stone or an oil. It needs RS_OUT.
	// RS_TRACE=7 prints fight 7 of the first of these cases line by line instead: the lines that hold one of the words of the
	// command line, all of them without a word.
	only := os.Getenv("RS_ONLY")
	wears := []string{""}
	if w := os.Getenv("RS_WEAR"); w != "" {
		if os.Getenv("RS_OUT") == "" {
			panic("RS_WEAR needs RS_OUT")
		}
		wears = strings.Split(w, ";")
	}
	// pre: the outfit from before the raids. The file of a Paladin's build has worn the one of the raid since 23 December 2026.
	for _, b := range []struct{ name, pre, gear, apl string }{
		{"mm", "", "bis_turret", "turret"}, {"bm", "", "bis_turret", "turret_hawk"}, {"sv", "", "bis_turret", "turret"},
		{"sv_melee", "", "bis_melee", "melee"}, {"sv_weave", "", "bis_weave", "default"},
		{"unsealed_wrath", "default", "p1_unsealed_wrath", "default"}, {"holy_shock", "holy_shock", "p1_holy_shock", "holy_shock"},
	} {
		dir := "ui/specs/hunter/dps"
		if only != "" && only != b.name {
			continue
		}
		pal := b.name == "unsealed_wrath" || b.name == "holy_shock"
		if pal {
			dir = "ui/specs/paladin/retribution"
		}
		cases := 7
		if pets {
			if b.name != "bm" {
				continue
			}
			cases = len(proto.HunterOptions_PetType_name)
		}
		for test := 0; test < cases; test++ {
			if pets && test == 0 {
				continue
			}
			if multi && test != 1 || ready && test != 1 && test != 2 || os.Getenv("RS_WEAR") != "" && test != 1 {
				continue
			}
			for turn := 0; turn < len(counts)*len(wears); turn++ {
				count, wear := counts[turn%len(counts)], wears[turn/len(counts)]
				f, err := siml.ReadFile(dir + "/builds/" + b.name + ".siml")
				if err != nil {
					panic(err)
				}
				p := f.Settings.Player
				p.Name = b.name
				p.Race = proto.Race_RaceHuman
				p.Consumables = &proto.ConsumesSpec{}
				if ready && pal {
					p.Consumables = &proto.ConsumesSpec{FlaskId: 13512, FoodId: 13933, ResourcePotId: 13444, MhImbueId: 18262,
						ElixirIds: []int32{21546, 13452, 13454, 250341}, ExtraIds: []int32{8410, 12460, 12451, 12217, 10646}}
				} else if ready {
					p.Consumables = &proto.ConsumesSpec{FlaskId: 274274, FoodId: 250072, ResourcePotId: 13444, MhImbueId: 20747,
						ElixirIds: []int32{13452, 9206, 250341}, ExtraIds: []int32{8412, 12460, 12217, 10646}}
					if b.name == "sv_melee" || b.name == "sv_weave" {
						p.Consumables.MhImbueId = 12404
					}
					if b.name == "sv_melee" {
						p.Consumables.OhImbueId = 12404
					}
				}
				p.Buffs = &proto.IndividualBuffs{}
				p.Rotation = core.GetAplRotation(dir+"/apls", b.apl).Rotation
				pet := ""
				if pal {
					p.Class = proto.Class_ClassPaladin
				} else {
					p.Class = proto.Class_ClassHunter
					if pets {
						p.GetHunter().GetOptions().GetClassOptions().PetType = proto.HunterOptions_PetType(test)
					}
					pet = p.GetHunter().GetOptions().GetClassOptions().GetPetType().String()
				}
				scenario := test
				if pets {
					scenario = 1
				}
				gear := "pre"
				if b.pre != "" {
					p.Equipment = core.GetGearSet(dir+"/gear_sets", b.pre).GearSet
				}
				if scenario == 2 {
					p.Equipment = core.GetGearSet(dir+"/gear_sets", b.gear).GearSet
					gear = "bis"
				}
				// Hold the rotation fixed and change one slot. Keep the existing enchant on a replacement.
				switch scenario {
				case 4:
					gear = "weapon"
					if pal {
						p.Equipment.Items[14].Id = 278217
					} else if b.name == "sv_melee" {
						p.Equipment.Items[14].Id = 17068
					} else {
						p.Equipment.Items[16].Id = 278219
					}
				case 5:
					gear = "no_trinket"
					p.Equipment.Items[12] = &proto.ItemSpec{}
				case 6:
					gear = "no_chest"
					p.Equipment.Items[4] = &proto.ItemSpec{}
				}
				if wear != "" {
					gear = "wear " + wear
				}
				for _, w := range strings.FieldsFunc(wear, func(r rune) bool { return r == ',' }) {
					place, piece, _ := strings.Cut(w, ":")
					slot, err := strconv.Atoi(strings.TrimLeft(place, "+-"))
					id, err2 := strconv.Atoi(piece)
					if err != nil || err2 != nil {
						panic("RS_WEAR")
					}
					switch place[0] {
					case '-':
						p.Equipment.Items[slot].Enchant = int32(id)
					case '+':
						if slot == 14 {
							p.Consumables.MhImbueId = int32(id)
						} else {
							p.Consumables.OhImbueId = int32(id)
						}
					default:
						if id == 0 {
							p.Equipment.Items[slot] = &proto.ItemSpec{}
						}
						p.Equipment.Items[slot].Id = int32(id)
					}
				}
				rb := &proto.RaidBuffs{}
				if test > 0 {
					rb = &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true, ArcaneIntellect: true}
					p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
				}
				raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
				enc := core.MakeSingleTargetEncounter(0)
				enc.Duration = 180
				enc.DurationVariation = variation
				if scenario == 3 {
					enc.Duration = 45
				}
				enc.Targets[0].Stats[27] = 3731
				enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
				for len(enc.Targets) < count {
					enc.Targets = append(enc.Targets, enc.Targets[0])
				}
				if seed, _ := strconv.ParseInt(os.Getenv("RS_TRACE"), 10, 64); seed > 0 {
					show(raid, enc, seed)
					return
				}
				stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
				if r.Error != nil {
					panic(r.Error)
				}
				player := r.RaidMetrics.Parties[0].Players[0]
				row := sample{b.name, p.TalentsString, gear, pet, strings.TrimSpace(string(hash)), p.Equipment, n, enc.Duration, test > 0, player.Dps.Avg, player.Dps.Stdev, stats.FinalStats.Stats, stats.FinalStats.PseudoStats, stats.Sets, map[string][2]float64{}, count}
				collect(player, "", len(enc.Targets), &row)
				fmt.Printf("%s %d x%d %.1f\n", b.name, test, count, row.DPS)
				output = append(output, row)
			}
		}
	}
	raw, err := json.MarshalIndent(output, "", " ")
	if err != nil {
		panic(err)
	}
	if err = os.WriteFile(filename, raw, 0644); err != nil {
		panic(err)
	}
}

// One fight line by line.
func show(raid *proto.Raid, enc *proto.Encounter, seed int64) {
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: seed, Debug: true}})
	if r.Error != nil {
		panic(r.Error)
	}
	for _, line := range strings.Split(r.Logs, "\n") {
		keep := len(os.Args) == 1
		for _, w := range os.Args[1:] {
			keep = keep || strings.Contains(line, w)
		}
		if keep {
			fmt.Println(line)
		}
	}
}
