// WoWSims Forever asked for a tank below level 60 who stands there and is struck (tools/below60/tank.py builds it in a copy of the
// reference that accepts another level). He is healed whole twice a second and presses nothing: his armor, his dodges, his shield and
// his life are all that is read.
package main

import (
	"encoding/json"
	"os"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/feralbear"
	paladintank "github.com/wowsims/forever/sim/paladin/protection"
	warriortank "github.com/wowsims/forever/sim/warrior/protection"
)

type ask struct {
	Class, Race, Talents string
	Gear                 [][2]int32 // slot of the reference, item
	Foe                  int32      // the level of the creature
	Blow                 float64    // what it strikes for on average, every two seconds
	Fury                 int32      // the rank of Righteous Fury, 0 when he has none yet
	N                    int
	Seed                 int64
}

func play(a ask) map[string]any {
	p := &proto.Player{Name: a.Class, Race: proto.Race(proto.Race_value["Race"+a.Race]), TalentsString: a.Talents, InFrontOfTarget: true, ReactionTimeMs: 150, ReactionTimeMaxMs: 350,
		Buffs: &proto.IndividualBuffs{}, Consumables: &proto.ConsumesSpec{}, Equipment: &proto.EquipmentSpec{}, HealingModel: &proto.HealingModel{Hps: 1e6, CadenceSeconds: .5, Presimmed: true}}
	switch a.Class {
	case "WARRIOR":
		p.Class = proto.Class_ClassWarrior
		p.Spec = &proto.Player_ProtectionWarrior{ProtectionWarrior: &proto.ProtectionWarrior{Options: &proto.ProtectionWarrior_Options{ClassOptions: &proto.WarriorOptions{
			DefaultStance: proto.WarriorStance_WarriorStanceDefensive}}}}
	case "PALADIN":
		p.Class = proto.Class_ClassPaladin
		p.Spec = &proto.Player_ProtectionPaladin{ProtectionPaladin: &proto.ProtectionPaladin{Options: &proto.ProtectionPaladin_Options{ClassOptions: &proto.PaladinOptions{}}}}
	case "DRUID":
		p.Class = proto.Class_ClassDruid
		p.Spec = &proto.Player_FeralBearDruid{FeralBearDruid: &proto.FeralBearDruid{Options: &proto.FeralBearDruid_Options{ClassOptions: &proto.DruidOptions{}}}}
	}
	for i := 0; i < 17; i++ {
		p.Equipment.Items = append(p.Equipment.Items, &proto.ItemSpec{})
	}
	for _, one := range a.Gear {
		p.Equipment.Items[one[0]].Id = one[1]
	}
	p.Rotation = &proto.APLRotation{Type: proto.APLRotation_TypeAPL}
	if a.Fury > 0 {
		p.Rotation.PrepullActions = []*proto.APLPrepullAction{{DoAtValue: &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: "-5s"}}},
			Action: &proto.APLAction{Action: &proto.APLAction_CastSpell{CastSpell: &proto.APLActionCastSpell{SpellId: &proto.ActionID{RawId: &proto.ActionID_SpellId{SpellId: a.Fury}}}}}}}
	}
	foe := core.FreshDefaultTargetConfig()
	foe.Level, foe.Stats[proto.Stat_StatAttackPower] = a.Foe, 0
	foe.SwingSpeed, foe.DamageSpread, foe.MinBaseDamage = 2, .5, .8*a.Blow // a fifth on each side
	e := core.MakeSingleTargetEncounter(0)
	e.Duration, e.DurationVariation, e.Targets = 600, 0, []*proto.Target{foe}
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{}, &proto.Debuffs{})
	raid.Tanks = []*proto.UnitReference{{Type: proto.UnitReference_Player, Index: 0}}
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: e})
	if stats.ErrorResult != "" {
		return map[string]any{"error": stats.ErrorResult}
	}
	final := stats.RaidStats.Parties[0].Players[0].FinalStats
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: e, SimOptions: &proto.SimOptions{Iterations: int32(a.N), RandomSeed: a.Seed}})
	if r.Error != nil {
		return map[string]any{"error": r.Error.Message}
	}
	var blows [7]float64 // struck, missed, dodged, parried, blocked, critical, crushing
	for _, one := range r.EncounterMetrics.Targets[0].Actions {
		for _, m := range one.Targets {
			for i, v := range []int32{m.Hits, m.Misses, m.Dodges, m.Parries, m.Blocks + m.BlockedCrits, m.Crits, m.Crushes} {
				blows[i] += float64(v)
			}
		}
	}
	n := 0.
	for _, v := range blows {
		n += v
	}
	for i := range blows {
		blows[i] = 100 * blows[i] / n
	}
	me := r.RaidMetrics.Parties[0].Players[0]
	return map[string]any{"n": n, "taken": me.Dtps.Avg * 600 * float64(a.N) / n, "blows": blows, "life": final.Stats[proto.Stat_StatHealth], "armor": final.Stats[proto.Stat_StatArmor],
		"agility": final.Stats[proto.Stat_StatAgility], "strength": final.Stats[proto.Stat_StatStrength], "stamina": final.Stats[proto.Stat_StatStamina]}
}

func main() {
	common.RegisterAllEffects()
	warriortank.RegisterProtectionWarrior()
	paladintank.RegisterProtectionPaladin()
	feralbear.RegisterFeralBearDruid()
	text, err := os.ReadFile(os.Args[1])
	if err != nil {
		panic(err)
	}
	var asks []ask
	if err := json.Unmarshal(text, &asks); err != nil {
		panic(err)
	}
	var out []map[string]any
	for _, a := range asks {
		out = append(out, play(a))
	}
	text, _ = json.Marshal(out)
	if err := os.WriteFile(os.Args[2], text, 0o644); err != nil {
		panic(err)
	}
}
