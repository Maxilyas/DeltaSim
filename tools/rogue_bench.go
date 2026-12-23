// Offline reference runner for the pieces of a Rogue: one change at a time on a reference outfit, in a raid, 180 s, with
// everything he drinks. Run from the WoWSims checkout with -tags=with_db, as tools/class_bench.go, or build it once
// (tools/setup_reference.sh). tools/rogue_wear.py writes the list and reads the answer.
//
//	RS_TRIALS=4000 RS_LIST=list.json RS_OUT=out.json rogue_bench
//
// The list: [{"Build":"combat","Wear":{"14":17075},"Enchant":{"14":803},"Stone":{"14":3824},"Mob":2,"Family":0}, ...],
// by slot of the reference. Nothing changed is the outfit itself.
//
// RS_ONE="hemo 14:19019 -15:803 +14:3824" plays one change (-15 is the enchant of slot 15, +14 the stone of slot 14; x:8956
// drinks something more, p:250951 another potion, b:18641 throws an explosive). With
// RS_TRACE=1 it prints a fight line by line instead, RS_SEED chooses it and the words of the command line filter it.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"runtime/debug"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/rogue"
)

const dir = "ui/specs/rogue/dps/"

// Three ways to play. The last one is a player's: Hemorrhage and Death Mark, two swords of his own.
type build struct {
	talents, gear string
	slice         bool // keeps Slice and Dice up
	mh, oh        int32
	wear          map[int][2]int32 // item and enchant
}

const instant, deadly = 8928, 8985

var builds = map[string]build{
	"combat":   {"00530320201-3200132202012321551", "sinister/sinister_preraid", true, deadly, instant, nil},
	"mutilate": {"00530311231251031-32030302020103-001", "muti/muti_preraid", true, instant, deadly, nil},
	"hemo": {"005302011-320003-005220231301221151", "hemo/hemo_preraid", false, deadly, instant, map[int][2]int32{
		int(proto.ItemSlot_ItemSlotMainHand): {13361, 1900}, int(proto.ItemSlot_ItemSlotOffHand): {12535, 803}}},
}

type change struct {
	Build                       string
	Wear, Enchant, Stone, Drink map[string]int32 `json:",omitempty"`
	Mob, Family                 int32            `json:",omitempty"`
}
type answer struct {
	change
	N        int
	Revision string
	DPS, SD  float64
	Stats    []float64            // strength, agility, attack power, hit, spell hit, crit, spell crit, expertise, armor penetration, flat damage, haste
	Actions  map[string][]float64 // DPS, casts, hits, crits, glances, misses, dodges, ticks
	Auras    map[string]float64   // seconds up
}

func key(id *proto.ActionID) string {
	k := strconv.Itoa(int(id.GetSpellId()))
	if k == "0" {
		// protobuf deliberately varies the spacing of String() between builds.
		return strings.Join(strings.Fields(id.String()), " ")
	}
	if id.Tag != 0 {
		k += "/" + strconv.Itoa(int(id.Tag))
	}
	return k
}

func collect(prefix string, x *proto.UnitMetrics, n, seconds float64, out map[string][]float64) {
	for _, a := range x.Actions {
		k := prefix + key(a.Id)
		for _, m := range a.Targets {
			// The enemy is the first unit. What an effect takes from its wearer is not damage.
			if m.UnitIndex != 0 && m.Damage != 0 {
				continue
			}
			row := []float64{m.Damage / seconds, float64(m.Casts), float64(m.Hits), float64(m.Crits), float64(m.Glances), float64(m.Misses), float64(m.Dodges), float64(m.Ticks + m.CritTicks)}
			some := false
			for i := range row {
				row[i] /= n
				some = some || row[i] != 0
			}
			if !some {
				continue
			}
			if out[k] == nil {
				out[k] = make([]float64, len(row))
			}
			for i, v := range row {
				out[k][i] += v
			}
		}
	}
	for _, pet := range x.Pets {
		collect(pet.Name+"/", pet, n, seconds, out)
	}
}

// The switches of the list are constants that its conditions read again at each look, most of the time of a fight. They are
// worked out once: what can never be true leaves the list, what always is leaves its condition. The decisions are the same,
// to the last digit (RS_WHOLE=1 keeps the list as it is).
func settle(r *proto.APLRotation) {
	known := map[string]*proto.APLValue{}
	fixed := func(v *proto.APLValue) (bool, bool) {
		if v == nil {
			return true, true
		}
		if v.GetConst() == nil {
			return false, false
		}
		return v.GetConst().Val == "true", v.GetConst().Val == "true" || v.GetConst().Val == "false"
	}
	constant := func(yes bool) *proto.APLValue {
		return &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: strconv.FormatBool(yes)}}}
	}
	var fold func(v *proto.APLValue) *proto.APLValue
	// An "and" without the parts that hold, or false at the first that never does; an "or" the other way round.
	join := func(parts []*proto.APLValue, neutral bool) ([]*proto.APLValue, *proto.APLValue) {
		var left []*proto.APLValue
		for _, part := range parts {
			part = fold(part)
			if yes, ok := fixed(part); !ok {
				left = append(left, part)
			} else if yes != neutral {
				return nil, constant(!neutral)
			}
		}
		if len(left) == 0 {
			return nil, constant(neutral)
		}
		return left, nil
	}
	fold = func(v *proto.APLValue) *proto.APLValue {
		switch x := v.GetValue().(type) {
		case *proto.APLValue_VariableRef:
			if value := known[x.VariableRef.Name]; value != nil {
				if _, ok := fixed(value); ok {
					return value
				}
			}
		case *proto.APLValue_And:
			parts, done := join(x.And.Vals, true)
			if done != nil {
				return done
			}
			return &proto.APLValue{Value: &proto.APLValue_And{And: &proto.APLValueAnd{Vals: parts}}}
		case *proto.APLValue_Or:
			parts, done := join(x.Or.Vals, false)
			if done != nil {
				return done
			}
			return &proto.APLValue{Value: &proto.APLValue_Or{Or: &proto.APLValueOr{Vals: parts}}}
		case *proto.APLValue_Not:
			inner := fold(x.Not.Val)
			if yes, ok := fixed(inner); ok {
				return constant(!yes)
			}
			return &proto.APLValue{Value: &proto.APLValue_Not{Not: &proto.APLValueNot{Val: inner}}}
		}
		return v
	}
	for _, v := range r.ValueVariables {
		v.Value = fold(v.Value)
		known[v.Name] = v.Value
	}
	list := func(items []*proto.APLListItem) []*proto.APLListItem {
		var left []*proto.APLListItem
		for _, item := range items {
			if item.Action.Condition != nil {
				item.Action.Condition = fold(item.Action.Condition)
				if yes, ok := fixed(item.Action.Condition); ok {
					if !yes {
						continue
					}
					item.Action.Condition = nil
				}
			}
			left = append(left, item)
		}
		return left
	}
	r.PriorityList = list(r.PriorityList)
	for _, group := range r.Groups {
		group.Actions = list(group.Actions)
	}
}

func request(c change, trials int, seed int64, debug bool) (*proto.RaidSimRequest, *proto.ComputeStatsRequest) {
	b, ok := builds[c.Build]
	if !ok {
		panic("unknown build " + c.Build)
	}
	rotation := core.GetAplRotation(dir+"apls", "default").Rotation
	for _, v := range rotation.ValueVariables {
		switch v.Name {
		case "Use Slice and Dice":
			v.Value.GetConst().Val = strconv.FormatBool(b.slice)
		case "Use Backstab":
			v.Value.GetConst().Val = "false"
		}
	}
	if os.Getenv("RS_WHOLE") == "" {
		settle(rotation)
	}
	gear := core.GetGearSet(dir+"gear_sets", b.gear).GearSet
	for slot, x := range b.wear {
		gear.Items[slot] = &proto.ItemSpec{Id: x[0], Enchant: x[1]}
	}
	slot := func(s string) int {
		v, err := strconv.Atoi(s)
		if err != nil || v < 0 || v >= len(gear.Items) {
			panic("slot " + s)
		}
		return v
	}
	for s, id := range c.Wear {
		gear.Items[slot(s)].Id = id
		if id == 0 {
			gear.Items[slot(s)] = &proto.ItemSpec{}
		}
	}
	for s, id := range c.Enchant {
		gear.Items[slot(s)].Enchant = id
	}
	// What the reference drinks for a raid (tools/reference_test.go).
	drinks := &proto.ConsumesSpec{MhWeaponImbueId: b.mh, OhWeaponImbueId: b.oh, FlaskId: 274275, ElixirIds: []int32{13452, 250335, 247755},
		ExtraIds: []int32{12460, 12451, 8412, 12217}, FoodId: 250072, OffensivePotId: 250943, ConjuredId: 7676, MhImbueId: 18262, OhImbueId: 18262}
	for s, id := range c.Stone {
		*map[int]*int32{int(proto.ItemSlot_ItemSlotMainHand): &drinks.MhImbueId, int(proto.ItemSlot_ItemSlotOffHand): &drinks.OhImbueId}[slot(s)] = id
	}
	for kind, id := range c.Drink {
		switch kind {
		case "x":
			drinks.ExtraIds = append(drinks.ExtraIds, id)
		case "p":
			drinks.OffensivePotId = id
		case "b":
			drinks.ExplosiveId = id
		}
	}
	p := &proto.Player{Name: c.Build, Race: proto.Race_RaceHuman, Class: proto.Class_ClassRogue, Equipment: gear, Rotation: rotation, TalentsString: b.talents, Consumables: drinks,
		Buffs: &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}, ReactionTimeMs: 10, DistanceFromTarget: 5,
		Spec: &proto.Player_Rogue{Rogue: &proto.Rogue{Options: &proto.Rogue_Options{ClassOptions: &proto.RogueOptions{}}}}}
	if c.Drink["b"] != 0 {
		p.Profession1 = proto.Profession_Engineering
	}
	raid := core.SinglePlayerRaidProto(p, &proto.PartyBuffs{}, &proto.RaidBuffs{MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, BattleShout: 1, LeaderOfThePack: true, GraceOfAirTotem: 1, PowerWordFortitude: true},
		&proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true})
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration = 180
	enc.Targets[0].Stats[27] = 3731
	enc.Targets[0].MobType = proto.MobType(c.Mob)
	enc.Targets[0].CreatureFamily = proto.CreatureFamily(c.Family)
	return &proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(trials), RandomSeed: seed, Debug: debug}},
		&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}
}

func main() {
	debug.SetGCPercent(800)
	common.RegisterAllEffects()
	rogue.RegisterRogue()
	trials, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if trials < 1 {
		trials = 1000
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	var list []change
	if one := strings.Fields(os.Getenv("RS_ONE")); len(one) > 0 {
		c := change{Build: one[0], Wear: map[string]int32{}, Enchant: map[string]int32{}, Stone: map[string]int32{}, Drink: map[string]int32{}}
		for _, w := range one[1:] {
			s, v, _ := strings.Cut(w, ":")
			id, err := strconv.Atoi(v)
			if err != nil {
				panic(err)
			}
			switch s[0] {
			case '-':
				c.Enchant[s[1:]] = int32(id)
			case '+':
				c.Stone[s[1:]] = int32(id)
			case 'x', 'p', 'b':
				c.Drink[s] = int32(id)
			default:
				c.Wear[s] = int32(id)
			}
		}
		list = []change{c}
	} else if raw, err := os.ReadFile(os.Getenv("RS_LIST")); err != nil {
		panic(err)
	} else if err = json.Unmarshal(raw, &list); err != nil {
		panic(err)
	}
	if os.Getenv("RS_TRACE") != "" {
		seed, _ := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64)
		ask, _ := request(list[0], 1, max(seed, 1), true)
		r := core.RunRaidSim(ask)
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
		return
	}
	var output []answer
	for i, c := range list {
		ask, sheet := request(c, trials, 12345, false)
		s := core.ComputeStats(sheet).RaidStats.Parties[0].Players[0].FinalStats
		r := core.RunRaidSim(ask)
		if r.Error != nil {
			panic(r.Error)
		}
		player := r.RaidMetrics.Parties[0].Players[0]
		x := answer{change: c, N: trials, Revision: strings.TrimSpace(string(hash)), DPS: player.Dps.Avg, SD: player.Dps.Stdev, Actions: map[string][]float64{}, Auras: map[string]float64{},
			Stats: []float64{s.Stats[0], s.Stats[1], s.Stats[14], s.PseudoStats[12], s.PseudoStats[13], s.PseudoStats[14], s.PseudoStats[15], s.PseudoStats[27], s.Stats[20], s.Stats[37], 1 + s.PseudoStats[20]/100}}
		collect("", player, float64(trials), 180, x.Actions)
		for _, a := range player.Auras {
			if a.UptimeSecondsAvg > 0 {
				x.Auras[key(a.Id)] += a.UptimeSecondsAvg
			}
		}
		output = append(output, x)
		fmt.Printf("%d/%d %s %v %v %v %.1f\n", i+1, len(list), c.Build, c.Wear, c.Enchant, c.Stone, x.DPS)
	}
	// One change a line.
	var text strings.Builder
	for i, x := range output {
		raw, err := json.Marshal(x)
		if err != nil {
			panic(err)
		}
		text.WriteString(map[bool]string{true: "[\n", false: ",\n"}[i == 0])
		text.Write(raw)
	}
	if err = os.WriteFile(os.Getenv("RS_OUT"), []byte(text.String()+"\n]\n"), 0644); err != nil {
		panic(err)
	}
}
