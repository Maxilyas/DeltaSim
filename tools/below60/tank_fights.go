// WoWSims Forever asked for what a tank below level 60 deals, in front of a creature that strikes him (tools/below60/tank.py builds it in
// a copy of the reference that accepts another level). He plays the list of his own page with the ranks of his level, without the lines
// that Hidden names, and he is healed whole twice a second.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"regexp"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/feralbear"
	paladintank "github.com/wowsims/forever/sim/paladin/protection"
	warriortank "github.com/wowsims/forever/sim/warrior/protection"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Class, Race, Talents string
	Gear                 [][3]int32 // slot of the reference, item, suffix
	List                 string     // his page and his list
	Ids                  map[string]int
	Hidden               []string   // a line of the list that holds one of these words goes
	Never                []int32    // what waits for a low life
	Always               []string   // the variables of the list whose question is dropped, for want of the spell that they ask about
	Before               [][2]string // spell, when
	Rage                 float64
	Bloodrage            string // how often it is ready as the fight starts
	Foe, Mob, Count      int32
	Armor, Blow          float64
	Seconds, Spread      float64
	N                    int
	Seed                 int64
	Trace                []string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

var spell = regexp.MustCompile(`"spellId":\s*(\d+)`)

func cast(id int32, condition *proto.APLValue) *proto.APLAction {
	return &proto.APLAction{Condition: condition, Action: &proto.APLAction_CastSpell{CastSpell: &proto.APLActionCastSpell{SpellId: &proto.ActionID{RawId: &proto.ActionID_SpellId{SpellId: id}}}}}
}
func rotation(a ask) *proto.APLRotation {
	dir, name, _ := strings.Cut(a.List, ":")
	raw, err := protojson.Marshal(core.GetAplRotation(dir, name).Rotation)
	must(err)
	text := strings.ReplaceAll(string(raw), " ", "")
	text = spell.ReplaceAllStringFunc(text, func(s string) string {
		if to, ok := a.Ids[spell.FindStringSubmatch(s)[1]]; ok {
			return `"spellId":` + strconv.Itoa(to)
		}
		return s
	})
	out := &proto.APLRotation{}
	must(protojson.Unmarshal([]byte(text), out))
	kept := []*proto.APLListItem{}
	for _, item := range out.PriorityList {
		raw, err := protojson.Marshal(item)
		must(err)
		line, gone := strings.ReplaceAll(string(raw), " ", ""), item.Hide
		for _, word := range a.Hidden {
			gone = gone || strings.Contains(line, word)
		}
		if !gone {
			kept = append(kept, item)
		}
	}
	no := &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: "false"}}}
	for _, id := range a.Never {
		found, lines := false, kept
		for _, group := range out.Groups {
			lines = append(lines[:len(lines):len(lines)], group.Actions...)
		}
		for _, item := range lines {
			if item.Action.GetCastSpell().GetSpellId().GetSpellId() == id {
				found, item.Action.Condition = true, no
			}
		}
		if !found {
			kept = append(kept, &proto.APLListItem{Action: cast(id, no)})
		}
	}
	for _, v := range out.ValueVariables {
		for _, name := range a.Always {
			if strings.ReplaceAll(v.Name, " ", "") == name {
				v.Value = &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: "true"}}}
			}
		}
	}
	out.PriorityList, out.PrepullActions = kept, nil
	for _, one := range a.Before {
		id, _ := strconv.Atoi(one[0])
		out.PrepullActions = append(out.PrepullActions, &proto.APLPrepullAction{Action: cast(int32(id), nil), DoAtValue: &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: one[1]}}}})
	}
	return out
}
func player(a ask) *proto.Player {
	p := &proto.Player{Name: a.Class, Race: proto.Race(proto.Race_value["Race"+a.Race]), TalentsString: a.Talents, InFrontOfTarget: true, ReactionTimeMs: 150, ReactionTimeMaxMs: 350, DistanceFromTarget: 5,
		Buffs: &proto.IndividualBuffs{}, Consumables: &proto.ConsumesSpec{}, Equipment: &proto.EquipmentSpec{}, HealingModel: &proto.HealingModel{Hps: 1e6, CadenceSeconds: .5, Presimmed: true}, Rotation: rotation(a)}
	switch a.Class {
	case "WARRIOR":
		p.Class = proto.Class_ClassWarrior
		p.Spec = &proto.Player_ProtectionWarrior{ProtectionWarrior: &proto.ProtectionWarrior{Options: &proto.ProtectionWarrior_Options{ClassOptions: &proto.WarriorOptions{
			QueueDelay: 250, UseBattleShout: true, StartingRage: a.Rage, DefaultStance: proto.WarriorStance_WarriorStanceDefensive, StanceSnapshot: true}}}}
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
		p.Equipment.Items[one[0]].Id, p.Equipment.Items[one[0]].RandomSuffix = one[1], one[2]
	}
	return p
}
func collect(x *proto.UnitMetrics, foes int, n, seconds float64, out map[string][]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		}
		for _, m := range a.Targets {
			if int(m.UnitIndex) >= foes && m.Damage > 0 {
				continue
			}
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits + m.BlockedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			row := []float64{m.Damage / seconds, float64(m.Casts), float64(m.Hits + m.ResistedHits + m.PiercedHits + m.Glances + m.Blocks), float64(crits), float64(m.Misses), float64(m.Dodges + m.Parries), float64(m.Ticks + m.ResistedTicks + m.PiercedTicks + ticks)}
			if out[key] == nil {
				out[key] = make([]float64, len(row))
			}
			for i, v := range row {
				out[key][i] += v / n
			}
		}
	}
	for _, pet := range x.Pets {
		collect(pet, foes, n, seconds, out)
	}
}
func play(a ask) (out map[string]any) {
	defer func() {
		if r := recover(); r != nil {
			out = map[string]any{"error": fmt.Sprint(r)}
		}
	}()
	os.Setenv("RS_BLOODRAGE", a.Bloodrage)
	p := player(a)
	e := core.MakeSingleTargetEncounter(0)
	e.Duration, e.DurationVariation, e.Targets = a.Seconds, a.Spread, nil
	for range max(1, a.Count) {
		foe := core.FreshDefaultTargetConfig()
		foe.Level, foe.MobType, foe.Stats[proto.Stat_StatAttackPower], foe.Stats[proto.Stat_StatArmor] = a.Foe, proto.MobType(a.Mob), 0, a.Armor
		foe.SwingSpeed, foe.DamageSpread, foe.MinBaseDamage = 2, .5, .8*a.Blow // a fifth on each side
		e.Targets = append(e.Targets, foe)
	}
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{}, &proto.Debuffs{})
	raid.Tanks = []*proto.UnitReference{{Type: proto.UnitReference_Player, Index: 0}}
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: e})
	if stats.ErrorResult != "" {
		return map[string]any{"error": stats.ErrorResult}
	}
	f := stats.RaidStats.Parties[0].Players[0].FinalStats
	if len(a.Trace) > 0 {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: e, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: a.Seed, Debug: true}})
		for _, line := range strings.Split(r.Logs, "\n") {
			for _, word := range a.Trace {
				if strings.Contains(line, word) {
					fmt.Println(line)
					break
				}
			}
		}
		return nil
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: e, SimOptions: &proto.SimOptions{Iterations: int32(a.N), RandomSeed: a.Seed}})
	if r.Error != nil {
		return map[string]any{"error": r.Error.Message}
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	actions := map[string][]float64{}
	collect(x, len(e.Targets), float64(a.N), e.Duration, actions)
	return map[string]any{"dps": x.Dps.Avg, "sd": x.Dps.Stdev, "by": actions,
		"stats": []float64{f.Stats[proto.Stat_StatStrength], f.Stats[proto.Stat_StatAgility], f.Stats[proto.Stat_StatStamina], f.Stats[proto.Stat_StatAttackPower], f.Stats[proto.Stat_StatSpellDamage], f.Stats[proto.Stat_StatHealth],
			f.Stats[proto.Stat_StatMana], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeHitPercent], f.PseudoStats[proto.PseudoStat_PseudoStatMeleeCritPercent]}}
}
func main() {
	common.RegisterAllEffects()
	warriortank.RegisterProtectionWarrior()
	paladintank.RegisterProtectionPaladin()
	feralbear.RegisterFeralBearDruid()
	raw, err := os.ReadFile(os.Args[1])
	must(err)
	var list []ask
	must(json.Unmarshal(raw, &list))
	out := make([]map[string]any, len(list))
	for i, a := range list {
		out[i] = play(a)
	}
	raw, err = json.Marshal(out)
	must(err)
	if len(os.Args) > 2 {
		must(os.WriteFile(os.Args[2], raw, 0644))
	}
}
