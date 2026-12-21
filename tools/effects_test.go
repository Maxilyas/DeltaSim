package rogue

import (
	"encoding/json"
	"fmt"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"google.golang.org/protobuf/reflect/protoreflect"
	"os"
	"testing"
)

// Use stat-free items in the reference engine to isolate the permanent bonuses of each set.
func TestDeltaSimEffects(t *testing.T) {
	var sets []int32
	data, err := os.ReadFile("../../setids.json")
	if err != nil {
		t.Fatal(err)
	}
	if err = json.Unmarshal(data, &sets); err != nil {
		t.Fatal(err)
	}
	stats := func(gear *proto.EquipmentSpec, rb *proto.RaidBuffs, pb *proto.PartyBuffs, ib *proto.IndividualBuffs) *proto.UnitStats {
		p := core.WithSpec(&proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: &proto.APLRotation{}, Buffs: ib}, DefaultOptions)
		raid := core.SinglePlayerRaidProto(p, pb, rb, &proto.Debuffs{})
		return core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: core.MakeSingleTargetEncounter(0)}).RaidStats.Parties[0].Players[0].FinalStats
	}
	out := map[string]*proto.UnitStats{}
	empty := func(gear *proto.EquipmentSpec) *proto.UnitStats {
		return stats(gear, &proto.RaidBuffs{}, &proto.PartyBuffs{}, &proto.IndividualBuffs{})
	}
	out["base"] = empty(&proto.EquipmentSpec{})
	for _, set := range core.ItemSets() {
		keep := false
		for _, id := range sets {
			if set.ID == id {
				keep = true
			}
		}
		if !keep {
			continue
		}
		gear := &proto.EquipmentSpec{}
		for i := 1; i <= 8; i++ {
			id := 9000000 + set.ID*10 + int32(i)
			core.AddToDatabase(&proto.SimDatabase{Items: []*proto.SimItem{{Id: id, Name: set.Name, SetId: set.ID, SetName: set.Name, Type: proto.ItemType(i), ScalingOptions: map[int32]*proto.ScalingItemProperties{0: {}}}}})
			gear.Items = append(gear.Items, &proto.ItemSpec{Id: id})
			if set.Bonuses[int32(i)] != nil {
				out[fmt.Sprintf("%d_%d", set.ID, i)] = empty(gear)
			}
		}
	}
	for j := 0; j < 3; j++ {
		for i := 0; ; i++ {
			rb, pb, ib := &proto.RaidBuffs{}, &proto.PartyBuffs{}, &proto.IndividualBuffs{}
			msg := []protoreflect.Message{rb.ProtoReflect(), pb.ProtoReflect(), ib.ProtoReflect()}[j]
			fields := msg.Descriptor().Fields()
			if i >= fields.Len() {
				break
			}
			f := fields.Get(i)
			switch f.Kind() {
			case protoreflect.BoolKind:
				msg.Set(f, protoreflect.ValueOfBool(true))
			case protoreflect.Int32Kind:
				msg.Set(f, protoreflect.ValueOfInt32(1))
			case protoreflect.EnumKind:
				msg.Set(f, protoreflect.ValueOfEnum(1))
			default:
				continue
			}
			out[f.JSONName()] = stats(&proto.EquipmentSpec{}, rb, pb, ib)
			switch f.JSONName() {
			case "battleShout", "strengthOfEarthTotem", "graceOfAirTotem", "greaterBlessingOfMight":
				msg.Set(f, protoreflect.ValueOfInt32(2))
				out[f.JSONName()+"2"] = stats(&proto.EquipmentSpec{}, rb, pb, ib)
			}
		}
	}
	data, err = json.Marshal(out)
	if err != nil {
		t.Fatal(err)
	}
	if err = os.WriteFile("../../effects.json", data, 0644); err != nil {
		t.Fatal(err)
	}
}

