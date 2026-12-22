package rogue

// Every pair of poisons for one player's talents, with two pairs of weapons: tests/poison_refs.json, read by
// tests/ready.py. Copied into sim/rogue of the WoWSims checkout by tools/setup_reference.sh. RS_ONLY=0 or 1 keeps one pair
// of weapons, RS_OUT writes elsewhere.
import (
	"encoding/json"
	"os"
	"strconv"
	"testing"

	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
)

type poisonRow struct {
	Main, Off, MH, OH int32
	N                 int
	DPS, SD           float64
	Instant, Deadly   [2]float64 // throws in a fight, damage per second
}

func TestDeltaSimPoisons(t *testing.T) {
	n, _ := strconv.Atoi(os.Getenv("RS_N"))
	if n < 1 {
		n = 4000
	}
	const talents = "005302011-320003-005220231301221151"
	out := []poisonRow{}
	path := "../../ui/specs/rogue/dps/"
	for w, weapons := range [][2]int32{{13361, 12535}, {12940, 12939}} {
		if only := os.Getenv("RS_ONLY"); only != "" && only != strconv.Itoa(w) {
			continue
		}
		for _, q := range [][2]int32{{8928, 8985}, {8985, 8985}, {8985, 8928}, {8928, 8928}, {8928, 20844}, {20844, 20844}, {20844, 8928}} {
			rot := core.GetAplRotation(path+"apls", "default").Rotation
			for _, v := range rot.ValueVariables {
				if v.Name == "Use Slice and Dice" || v.Name == "Use Backstab" {
					v.Value.GetConst().Val = "false"
				}
			}
			gear := core.GetGearSet(path+"gear_sets", "hemo/hemo_preraid").GearSet
			gear.Items[proto.ItemSlot_ItemSlotMainHand] = &proto.ItemSpec{Id: weapons[0], Enchant: 1900}
			gear.Items[proto.ItemSlot_ItemSlotOffHand] = &proto.ItemSpec{Id: weapons[1], Enchant: 803}
			c := &proto.ConsumesSpec{MhWeaponImbueId: q[0], OhWeaponImbueId: q[1], FlaskId: 274275, ElixirIds: []int32{13452, 250335, 247755},
				ExtraIds: []int32{12460, 12451, 8412, 12217}, FoodId: 250072, OffensivePotId: 250943, ConjuredId: 7676, MhImbueId: 18262, OhImbueId: 18262}
			rb := &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true}
			ib := &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
			p := core.WithSpec(&proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: rot, TalentsString: talents, Consumables: c, Buffs: ib,
				ReactionTimeMs: 10, DistanceFromTarget: 5}, DefaultOptions)
			raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
			enc := core.MakeSingleTargetEncounter(5)
			enc.Duration = 180
			enc.Targets[0].Stats[27] = 3731
			r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
			if r.Error != nil {
				t.Fatal(r.Error)
			}
			player := r.RaidMetrics.Parties[0].Players[0]
			row := poisonRow{Main: weapons[0], Off: weapons[1], MH: q[0], OH: q[1], N: n, DPS: player.Dps.Avg, SD: player.Dps.Stdev}
			for _, a := range player.Actions {
				kind := map[int32]*[2]float64{11337: &row.Instant, 11354: &row.Deadly, 25349: &row.Deadly}[a.Id.GetSpellId()]
				for _, m := range a.Targets {
					if kind != nil && m.Damage > 0 {
						kind[0] += float64(m.Casts) / float64(n)
						kind[1] += m.Damage / float64(n) / enc.Duration
					}
				}
			}
			out = append(out, row)
		}
	}
	data, err := json.MarshalIndent(out, "", " ")
	if err != nil {
		t.Fatal(err)
	}
	file := os.Getenv("RS_OUT")
	if file == "" {
		file = "../../../../tests/poison_refs.json"
	}
	if err = os.WriteFile(file, data, 0644); err != nil {
		t.Fatal(err)
	}
}
