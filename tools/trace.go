// Prints the log lines of reference fights for one Hunter or Paladin build, to compare a rotation
// event by event with the Lua model. Run from the WoWSims checkout (see tools/setup_reference.sh):
//
//	../bin/trace <build> <apl> [words...]
//
// build: mm bm sv sv_melee sv_weave unsealed_wrath holy_shock. apl: turret turret_hawk melee default
// holy_shock. A line is kept when it contains one of the words; no word keeps every line.
// TRACE_SEED picks the fight (default 1). TRACE_SEEDS=24 prints, for that many fights, only the
// times of the "Casting" lines that match. TRACE_TARGETS, TRACE_DURATION and TRACE_SOLO=1 change
// the encounter; the default is the buffed pre-raid case of tools/class_bench.go.
// TRACE_GEARSET names a gear set of the spec instead (bis_turret, bis_melee, bis_weave, p1_unsealed_wrath).
// TRACE_PET names the Hunter's pet family as tests/pet_refs.json does (CoreHound, Bat, WindSerpent...).
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/hunter"
	"github.com/wowsims/forever/sim/paladin/retribution"
	"github.com/wowsims/forever/sim/siml"
)

func number(name string, fallback float64) float64 {
	if v, err := strconv.ParseFloat(os.Getenv(name), 64); err == nil {
		return v
	}
	return fallback
}

func main() {
	if len(os.Args) < 3 {
		fmt.Println("trace <build> <apl> [words...]")
		os.Exit(2)
	}
	hunter.RegisterHunter()
	retribution.RegisterRetributionPaladin()
	common.RegisterAllEffects()
	name, apl, words := os.Args[1], os.Args[2], os.Args[3:]
	dir := "ui/specs/hunter/dps"
	pal := name == "unsealed_wrath" || name == "holy_shock"
	if pal {
		dir = "ui/specs/paladin/retribution"
	}
	f, err := siml.ReadFile(dir + "/builds/" + name + ".siml")
	if err != nil {
		panic(err)
	}
	p := f.Settings.Player
	p.Name = name
	p.Race = proto.Race_RaceHuman
	p.Consumables = &proto.ConsumesSpec{}
	p.Buffs = &proto.IndividualBuffs{}
	p.Class = proto.Class_ClassHunter
	if pal {
		p.Class = proto.Class_ClassPaladin
	}
	p.Rotation = core.GetAplRotation(dir+"/apls", apl).Rotation
	// The file of a Paladin's build wears the outfit of the raid: the cases start from the one before it.
	if pal {
		p.Equipment = core.GetGearSet(dir+"/gear_sets", map[string]string{"unsealed_wrath": "default", "holy_shock": "holy_shock"}[name]).GearSet
	}
	if set := os.Getenv("TRACE_GEARSET"); set != "" {
		p.Equipment = core.GetGearSet(dir+"/gear_sets", set).GearSet
	}
	// TRACE_WEAR=12:22954,14:17705 puts other pieces on, by slot of the reference.
	for _, w := range strings.FieldsFunc(os.Getenv("TRACE_WEAR"), func(r rune) bool { return r == ',' }) {
		var slot int
		var id int32
		if n, err := fmt.Sscanf(w, "%d:%d", &slot, &id); n != 2 || err != nil {
			panic("TRACE_WEAR " + w)
		}
		p.Equipment.Items[slot].Id = id
	}
	if pet := os.Getenv("TRACE_PET"); pet != "" && !pal {
		family, ok := proto.HunterOptions_PetType_value[pet]
		if !ok {
			panic("TRACE_PET: unknown family " + pet)
		}
		p.GetHunter().GetOptions().GetClassOptions().PetType = proto.HunterOptions_PetType(family)
	}
	rb := &proto.RaidBuffs{}
	if os.Getenv("TRACE_SOLO") == "" {
		rb = &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true, ArcaneIntellect: true}
		p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
	}
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration = number("TRACE_DURATION", 180)
	enc.Targets[0].Stats[27] = 3731
	enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
	for len(enc.Targets) < int(number("TRACE_TARGETS", 1)) {
		enc.Targets = append(enc.Targets, enc.Targets[0])
	}
	keep := func(line string) bool {
		for _, w := range words {
			if strings.Contains(line, w) {
				return true
			}
		}
		return len(words) == 0
	}
	fight := func(seed int64) []string {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: seed, Debug: true}})
		if r.Error != nil {
			panic(r.Error)
		}
		return strings.Split(r.Logs, "\n")
	}
	if seeds := int64(number("TRACE_SEEDS", 0)); seeds > 0 {
		for seed := int64(1); seed <= seeds; seed++ {
			out := ""
			for _, line := range fight(seed) {
				if keep(line) && strings.Contains(line, "Casting") {
					out += line[1:strings.Index(line, "]")] + " "
				}
			}
			fmt.Println(seed, out)
		}
		return
	}
	for _, line := range fight(int64(number("TRACE_SEED", 1))) {
		if keep(line) {
			fmt.Println(line)
		}
	}
}
