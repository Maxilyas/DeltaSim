// WoWSims Forever asked for a Rogue below level 60: two weapons, a few pieces, the plain rotation of fight.lua.
// tools/below60/reference.py builds it in a copy of the reference that accepts another level, and gives it its list.
//
//	RS_LEVEL=40 RS_STR=55 RS_AGI=84 RS_AP=60 RS_CRITAGI=0.0556 below list.json
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/rogue"
)

type ask struct {
	Items             []int32 // in the order of the slots of the reference
	Talents, Rotation string
	Poison            int32 // the item, on both hands
	Level             int32 // of the target
	Armor             float64
	Duration          float64
	Variation         float64
	Front             bool
	N                 int32
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}
func main() {
	common.RegisterAllEffects()
	rogue.RegisterRogue()
	raw, err := os.ReadFile(os.Args[1])
	must(err)
	var list []ask
	must(json.Unmarshal(raw, &list))
	var out []map[string]any
	for _, a := range list {
		gear := &proto.EquipmentSpec{}
		for _, id := range a.Items {
			gear.Items = append(gear.Items, &proto.ItemSpec{Id: id})
		}
		p := &proto.Player{Name: "Rogue", Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: core.APLRotationFromJsonString(a.Rotation), TalentsString: a.Talents,
			Consumables: &proto.ConsumesSpec{MhWeaponImbueId: a.Poison, OhWeaponImbueId: a.Poison}, Buffs: &proto.IndividualBuffs{}, ReactionTimeMs: 10, DistanceFromTarget: 5, InFrontOfTarget: a.Front,
			Spec: &proto.Player_Rogue{Rogue: &proto.Rogue{Options: &proto.Rogue_Options{ClassOptions: &proto.RogueOptions{}}}}}
		raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{}, &proto.Debuffs{})
		enc := core.MakeSingleTargetEncounter(a.Variation)
		enc.Duration = a.Duration
		enc.Targets[0].Level = a.Level
		enc.Targets[0].Stats[proto.Stat_StatArmor] = a.Armor
		enc.Targets[0].MobType = proto.MobType_MobTypeUnknown
		s := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0].FinalStats
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: a.N, RandomSeed: 7}})
		if r.Error != nil {
			panic(r.Error.Message)
		}
		player := r.RaidMetrics.Parties[0].Players[0]
		by := map[string]float64{}
		for _, x := range player.Actions {
			key := strings.Join(strings.Fields(x.Id.String()), " ")
			if x.Id.GetSpellId() > 0 {
				key = fmt.Sprint(x.Id.GetSpellId())
			}
			for _, m := range x.Targets {
				if m.UnitIndex == 0 && m.Damage != 0 {
					by[key] += m.Damage / float64(a.N) / a.Duration
				}
			}
		}
		// Attack power, hit, spell hit, critical strikes, those of spells, expertise, armor ignored, speed.
		stats := []float64{s.Stats[proto.Stat_StatStrength], s.Stats[proto.Stat_StatAgility], s.Stats[proto.Stat_StatAttackPower], s.PseudoStats[proto.PseudoStat_PseudoStatMeleeHitPercent],
			s.PseudoStats[proto.PseudoStat_PseudoStatSpellHitPercent], s.PseudoStats[proto.PseudoStat_PseudoStatMeleeCritPercent], s.PseudoStats[proto.PseudoStat_PseudoStatSpellCritPercent],
			s.PseudoStats[proto.PseudoStat_PseudoStatExpertisePercent], s.Stats[proto.Stat_StatArmorPenetration], 1 + s.PseudoStats[proto.PseudoStat_PseudoStatMeleeHastePercent]/100}
		out = append(out, map[string]any{"dps": player.Dps.Avg, "sd": player.Dps.Stdev, "by": by, "stats": stats})
	}
	raw, err = json.Marshal(out)
	must(err)
	fmt.Println(string(raw))
}
