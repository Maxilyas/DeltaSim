package rogue

import (
	"encoding/json"
	"fmt"
	"os"
	"strconv"
	"strings"
	"testing"

	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
)

// Prints the log of one raid-buffed reference fight for a build of tests/builds.json.
// RS_TRACE is the build's position (1 to 14), RS_TRACE_FILTER a comma-separated list of words a line
// must contain one of, RS_TRACE_TARGETS the number of targets and RS_TRACE_SEED the fight.
// Copied into sim/rogue by tools/setup_reference.sh; it skips itself unless RS_TRACE is set.
func TestRogueSimTrace(t *testing.T) {
	index, _ := strconv.Atoi(os.Getenv("RS_TRACE"))
	if index < 1 {
		t.Skip("RS_TRACE not set")
	}
	var builds []rsBuild
	data, err := os.ReadFile("../../../../tests/builds.json")
	if err != nil {
		t.Fatal(err)
	}
	if err = json.Unmarshal(data, &builds); err != nil {
		t.Fatal(err)
	}
	b := builds[index-1]
	path := "../../ui/specs/rogue/dps/"
	rot := core.GetAplRotation(path+"apls", "default").Rotation
	for _, v := range rot.ValueVariables {
		switch v.Name {
		case "Use Slice and Dice":
			v.Value.GetConst().Val = strconv.FormatBool(b.Slice)
		case "Use Backstab":
			v.Value.GetConst().Val = strconv.FormatBool(b.Backstab)
		}
	}
	gear := core.GetGearSet(path+"gear_sets", b.File).GearSet
	c := &proto.ConsumesSpec{MhWeaponImbueId: 8928, OhWeaponImbueId: 8985}
	if b.Flip {
		c.MhWeaponImbueId, c.OhWeaponImbueId = c.OhWeaponImbueId, c.MhWeaponImbueId
	}
	rb := &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true}
	ib := &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
	c.FlaskId = 274275
	c.ElixirIds = []int32{13452, 250335, 247755}
	c.ExtraIds = []int32{12460, 12451, 8412, 12217}
	c.FoodId = 250072
	c.OffensivePotId = 250943
	c.ConjuredId = 7676
	c.MhImbueId = 18262
	c.OhImbueId = 18262
	p := core.WithSpec(&proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: rot, TalentsString: b.Talents, Consumables: c, Buffs: ib, ReactionTimeMs: 10, DistanceFromTarget: 5}, DefaultOptions)
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration = 180
	enc.Targets[0].Stats[27] = 3731
	targets, _ := strconv.Atoi(os.Getenv("RS_TRACE_TARGETS"))
	for len(enc.Targets) < targets {
		enc.Targets = append(enc.Targets, enc.Targets[0])
	}
	seed, _ := strconv.ParseInt(os.Getenv("RS_TRACE_SEED"), 10, 64)
	if seed < 1 {
		seed = 1
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: seed, Debug: true}})
	if r.Error != nil {
		t.Fatal(r.Error)
	}
	var words []string
	if filter := os.Getenv("RS_TRACE_FILTER"); filter != "" {
		words = strings.Split(filter, ",")
	}
	fmt.Println(b.Name)
	for _, line := range strings.Split(r.Logs, "\n") {
		keep := len(words) == 0
		for _, w := range words {
			if strings.Contains(line, w) {
				keep = true
			}
		}
		if keep {
			fmt.Println(line)
		}
	}
}
