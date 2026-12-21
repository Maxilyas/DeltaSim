package rogue

import (
	"encoding/json"
	"fmt"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/buffs"
	"github.com/wowsims/forever/sim/core/proto"
	"os"
	"strconv"
	"strings"
	"testing"
)

type rsBuild struct {
	Name, Talents, File   string
	Backstab, Slice, Flip bool
}
type rsOutput struct {
	Name          string
	N             int
	Dps, SD       float64
	Stats, Pseudo []float64
	Sets          []string
	Actions       map[string][2]float64
	Targets       int
}

func TestRogueSimReference(t *testing.T) {
	var builds []rsBuild
	data, err := os.ReadFile("../../../../tests/builds.json")
	if err != nil {
		t.Fatal(err)
	}
	if err = json.Unmarshal(data, &builds); err != nil {
		t.Fatal(err)
	}
	eranikus := os.Getenv("RS_RAID") == "_eranikus"
	if eranikus {
		builds = []rsBuild{builds[2], builds[2]}
		builds[0].Name = "Eranikus"
		builds[1].Name = "Eranikus (Troll)"
	}
	// C3 uses the same pre-raid gear and slot enchants for every variant.
	c3 := os.Getenv("RS_RAID") == "_c3"
	variants := []struct {
		id     int32
		slot   proto.ItemSlot
		family proto.CreatureFamily
	}{
		{273840, proto.ItemSlot_ItemSlotTrinket1, 0},
		{273840, proto.ItemSlot_ItemSlotTrinket1, 14},
		{280032, proto.ItemSlot_ItemSlotTrinket1, 0},
		{280032, proto.ItemSlot_ItemSlotTrinket1, 17},
		{274760, proto.ItemSlot_ItemSlotTrinket1, 0},
		{10760, proto.ItemSlot_ItemSlotHands, 0},
		{10760, proto.ItemSlot_ItemSlotHands, 7},
		{274159, proto.ItemSlot_ItemSlotHands, 0},
		{7682, proto.ItemSlot_ItemSlotMainHand, 0},
		{7682, proto.ItemSlot_ItemSlotOffHand, 0},
		{9419, proto.ItemSlot_ItemSlotMainHand, 0},
		{274647, proto.ItemSlot_ItemSlotMainHand, 0},
		{19950, proto.ItemSlot_ItemSlotTrinket1, 0},
		{22678, proto.ItemSlot_ItemSlotTrinket1, 0},
	}
	if c3 {
		base := builds[2]
		builds = nil
		for _, v := range variants {
			base.Name = fmt.Sprintf("%d/%d/%d", v.id, v.slot, v.family)
			builds = append(builds, base)
		}
	}
	planner := os.Getenv("RS_RAID") == "_planner"
	if planner {
		base := builds[2]
		builds = nil
		for _, name := range []string{"Raid", "Donjon", "Trash", "Burst", "Fiery Weapon", "Felstriker", "Slayer's Crest", "Earthstrike", "Renataki", "Darkmantle + Devilsaur", "Deathbringer + Felstriker", "Thunderfury"} {
			base.Name = name
			builds = append(builds, base)
		}
	}
	captures := os.Getenv("RS_RAID") == "_captures"
	if captures {
		base := builds[2]
		builds = nil
		for _, name := range []string{"Wyrmhide", "Imperial Red", "Wyrmhide (Dragonkin)", "Imperial Red (Dragonkin)", "Wanderer's Cloak of Power"} {
			base.Name = name
			builds = append(builds, base)
		}
	}
	sets := os.Getenv("RS_RAID") == "_sets"
	if sets {
		base := builds[2]
		builds = nil
		for _, name := range []string{"1 Devilsaur / 3 Darkmantle", "2 Devilsaur / 3 Darkmantle", "2 Devilsaur / 4 Darkmantle", "2 Devilsaur / 5 Darkmantle", "2 Devilsaur / 6 Darkmantle", "1 Devilsaur / 4 Darkmantle"} {
			base.Name = name
			builds = append(builds, base)
		}
	}
	// Every pre-raid build against one, two and four identical targets.
	multi := os.Getenv("RS_RAID") == "_multi"
	var counts []int
	if multi {
		all := builds
		builds = nil
		for j := 0; j < len(all); j += 2 {
			for _, k := range []int{1, 2, 4} {
				builds = append(builds, all[j])
				counts = append(counts, k)
			}
		}
	}
	// Replay both slot choices offered for the same bag or group-loot link.
	if os.Getenv("RS_RAID") == "_loot" {
		base := builds[2]
		builds = []rsBuild{base}
		for _, name := range []string{"Deathbringer MH", "Deathbringer OH", "Deathbringer MH (Crusader)", "Deathbringer OH (Crusader)", "Band of Fallen Ambition 1", "Band of Fallen Ambition 2"} {
			variant := base
			variant.Name = name
			builds = append(builds, variant)
		}
	}
	n, _ := strconv.Atoi(os.Getenv("RS_N"))
	if n < 1 {
		n = 1000
	}
	out := []rsOutput{}
	path := "../../ui/specs/rogue/dps/"
	fmt.Println("Windfury AP", buffs.WindfuryTotemPriority())
	for j, b := range builds {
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
		if planner {
			switch j {
			case 4:
				gear.Items[proto.ItemSlot_ItemSlotMainHand].Enchant = 803
			case 5:
				gear.Items[proto.ItemSlot_ItemSlotOffHand].Id = 12590
			case 6, 7, 8:
				gear.Items[proto.ItemSlot_ItemSlotTrinket2].Id = []int32{23041, 21180, 19954}[j-6]
			case 9:
				gear.Items[proto.ItemSlot_ItemSlotHands].Id = 226828
				gear.Items[proto.ItemSlot_ItemSlotLegs].Id = 226827
			case 10:
				gear.Items[proto.ItemSlot_ItemSlotMainHand].Id = 17068
				gear.Items[proto.ItemSlot_ItemSlotOffHand].Id = 12590
			case 11:
				gear.Items[proto.ItemSlot_ItemSlotMainHand].Id = 19019
			}
		}
		if captures {
			gear.Items[proto.ItemSlot_ItemSlotShoulder] = &proto.ItemSpec{Id: 12082}
			if j == 1 || j == 3 {
				gear.Items[proto.ItemSlot_ItemSlotShoulder].Id = 8250
			}
			gear.Items[proto.ItemSlot_ItemSlotBack] = &proto.ItemSpec{Id: 8259, Enchant: 849}
			if j == 4 {
				gear.Items[proto.ItemSlot_ItemSlotBack] = &proto.ItemSpec{Id: 10108, Enchant: 849, RandomSuffix: 12733}
			}
		}
		if sets {
			if j == 0 || j == 1 || j == 5 {
				gear.Items[proto.ItemSlot_ItemSlotWrist] = &proto.ItemSpec{}
			}
			if j == 0 {
				gear.Items[proto.ItemSlot_ItemSlotHands] = &proto.ItemSpec{}
			}
			if j == 3 || j == 4 {
				gear.Items[proto.ItemSlot_ItemSlotChest].Id = 226825
			}
			if j == 4 {
				gear.Items[proto.ItemSlot_ItemSlotWaist].Id = 226832
			}
			if j == 5 {
				gear.Items[proto.ItemSlot_ItemSlotHands].Id = 226828
			}
		}
		if c3 {
			v := variants[j]
			gear.Items[v.slot].Id = v.id
		}
		if eranikus {
			gear.Items[proto.ItemSlot_ItemSlotTrinket1] = &proto.ItemSpec{Id: 10455}
		}
		if os.Getenv("RS_RAID") == "_loot" && j > 0 {
			if j < 5 {
				weapon := gear.Items[int(proto.ItemSlot_ItemSlotMainHand)+(j-1)%2]
				weapon.Id, weapon.Enchant = 17068, 0
				if j > 2 {
					weapon.Enchant = 1900
				}
			} else {
				gear.Items[int(proto.ItemSlot_ItemSlotFinger1)+j-5].Id = 280212
			}
		}
		c := &proto.ConsumesSpec{MhWeaponImbueId: 8928, OhWeaponImbueId: 8985}
		if b.Flip {
			c.MhWeaponImbueId, c.OhWeaponImbueId = c.OhWeaponImbueId, c.MhWeaponImbueId
		}
		rb := &proto.RaidBuffs{}
		ib := &proto.IndividualBuffs{}
		if os.Getenv("RS_RAID") != "" {
			rb = &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true}
			ib = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
			c.FlaskId = 274275
			c.ElixirIds = []int32{13452, 250335, 247755}
			c.ExtraIds = []int32{12460, 12451, 8412, 12217}
			c.FoodId = 250072
			c.OffensivePotId = 250943
			c.ConjuredId = 7676
			c.MhImbueId = 18262
			c.OhImbueId = 18262
		}
		p := core.WithSpec(&proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: rot, TalentsString: b.Talents, Consumables: c, Buffs: ib, ReactionTimeMs: 10, DistanceFromTarget: 5}, DefaultOptions)
		raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, rb, &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
		enc := core.MakeSingleTargetEncounter(5)
		if c3 {
			enc.DurationVariation = 0
			enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
			enc.Targets[0].CreatureFamily = variants[j].family
		}
		if eranikus {
			enc.DurationVariation = 0
			enc.Targets[0].MobType = proto.MobType_MobTypeHumanoid
			if j == 1 {
				enc.Targets[0].CreatureFamily = proto.CreatureFamily_CreatureFamilyTroll
			}
		}
		if captures {
			enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
			if j == 2 || j == 3 {
				enc.Targets[0].MobType = proto.MobType_MobTypeDragonkin
			}
		}
		enc.Duration = 180
		if planner && j >= 1 && j <= 3 {
			enc.Duration = []float64{45, 15, 30}[j-1]
			enc.DurationVariation = 0
			enc.Targets[0].Level = []int32{62, 60, 63}[j-1]
		}
		enc.Targets[0].Stats[27] = 3731
		targets := 1
		if multi {
			targets = counts[j]
			for len(enc.Targets) < targets {
				enc.Targets = append(enc.Targets, enc.Targets[0])
			}
		}
		stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
		if r.Error != nil {
			t.Fatal(r.Error)
		}
		player := r.RaidMetrics.Parties[0].Players[0]
		row := rsOutput{b.Name, n, player.Dps.Avg, player.Dps.Stdev, stats.FinalStats.Stats, stats.FinalStats.PseudoStats, stats.Sets, map[string][2]float64{}, targets}
		for _, a := range player.Actions {
			for _, m := range a.Targets {
				id := strconv.Itoa(int(a.Id.GetSpellId()))
				if id == "0" {
					// protobuf deliberately varies the spacing of String() between builds.
					id = strings.Join(strings.Fields(a.Id.String()), " ")
				}
				// For C3 keep the damage to the wearer separate from enemy DPS (Thorncurse).
				if c3 && m.UnitIndex == player.UnitIndex && m.Damage > 0 {
					id = "self_" + id
				}
				totals := row.Actions[id]
				totals[0] += float64(m.Casts) / float64(n)
				totals[1] += m.Damage / float64(n) / enc.Duration
				row.Actions[id] = totals
			}
		}
		if captures {
			// ComputeStats keeps target-specific AP separate from the permanent stats.
			for _, bonus := range stats.MobTypeBonuses {
				if bonus.MobType == enc.Targets[0].MobType {
					if st := bonus.GetUnitStats().GetStats(); len(st) > 14 {
						row.Stats[14] += st[14]
					}
				}
			}
		}
		if sets {
			for _, m := range player.Resources {
				if m.Id.GetSpellId() == 27788 {
					row.Actions["energy_27788"] = [2]float64{float64(m.Events) / float64(n), m.Gain / float64(n)}
				}
			}
			fmt.Println(row.Sets, row.Actions["energy_27788"])
		}
		fmt.Println(b.Name, targets, row.Dps)
		out = append(out, row)
	}
	data, err = json.MarshalIndent(out, "", " ")
	if err != nil {
		t.Fatal(err)
	}
	if err = os.WriteFile("../../../../tests/reference"+os.Getenv("RS_RAID")+".json", data, 0644); err != nil {
		t.Fatal(err)
	}
}
