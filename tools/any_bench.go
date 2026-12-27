// Any character in the reference: the text that DeltaSim writes for the pages of wowsims.com (X.fight, Exchange.lua), played with
// the list of priorities of the page of his class. Run from the WoWSims checkout with -tags=with_db (tools/setup_reference.sh).
//
//	RS_TRIALS=1000 RS_LIST=list.json RS_OUT=out.json ../bin/any_bench
//
// The list: [{"Token":"HUNTER","Style":"mm","Text":"{...}"}, ...]. A word of the text that the reference does not know stops
// everything. "List", the path of an .apl file without its two last words, plays another list of priorities than the one of the
// page. tests/any_check.py writes the list and reads the answer. RS_TRACE=7 prints fight 7 of the first of them line by line
// instead, the lines that hold one of the words of the command line. RS_WHEN=200 says how often each spell goes off, twenty seconds
// after twenty seconds, on the average of so many fights.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/balance"
	"github.com/wowsims/forever/sim/druid/feralcat"
	"github.com/wowsims/forever/sim/hunter"
	"github.com/wowsims/forever/sim/mage"
	"github.com/wowsims/forever/sim/paladin/retribution"
	"github.com/wowsims/forever/sim/priest"
	"github.com/wowsims/forever/sim/rogue"
	"github.com/wowsims/forever/sim/shaman/elemental"
	"github.com/wowsims/forever/sim/shaman/enhancement"
	"github.com/wowsims/forever/sim/siml"
	"github.com/wowsims/forever/sim/warlock"
	"github.com/wowsims/forever/sim/warrior/dps"
	"google.golang.org/protobuf/encoding/protojson"
	"google.golang.org/protobuf/reflect/protoreflect"
)

type character struct{ Token, Style, Text, List string }
type answer struct {
	DPS, SD       float64
	Stats, Pseudo []float64
	Actions       map[string][6]float64 // casts, DPS, blows that land and critical strikes, ticks and theirs
	Mana          map[string][2]float64 // what each source gave, or cost: times and points
	Error         string
}

// The list of the page: a file of its own, a page that is one file, or the file of a build.
func apl(dir, name string) *proto.APLRotation { return core.GetAplRotation(dir+"/apls", name).Rotation }
func page(file string) *proto.APLRotation {
	f, err := siml.ReadFile(file)
	if err != nil {
		panic(err)
	}
	return f.Settings.Player.Rotation
}
func build(name string) *proto.APLRotation {
	raw, err := os.ReadFile("../../tools/kept/" + name + ".build.json")
	if err != nil {
		raw, err = os.ReadFile("ui/specs/warlock/dps/builds/" + name + ".build.json")
	}
	var file struct{ Player json.RawMessage }
	own := &proto.Player{}
	if err == nil {
		err = json.Unmarshal(raw, &file)
	}
	if err == nil {
		err = protojson.UnmarshalOptions{DiscardUnknown: true}.Unmarshal(file.Player, own)
	}
	if err != nil {
		panic(err)
	}
	return own.Rotation
}

// A piece of a list that no page holds.
func value(text string) *proto.APLValue {
	out := &proto.APLValue{}
	if err := protojson.Unmarshal([]byte(text), out); err != nil {
		panic(err)
	}
	return out
}
func action(text string) *proto.APLAction {
	out := &proto.APLAction{}
	if err := protojson.Unmarshal([]byte(text), out); err != nil {
		panic(err)
	}
	return out
}

// Three lists of the Warlock never name Siphon Life, that nobody takes with these talents. Who has it casts it right after Corruption
// while thirty seconds remain, on each enemy, as in WarlockCombat.lua.
func siphon(r *proto.APLRotation) {
	copied := func(one *proto.APLAction) *proto.APLAction {
		raw, _ := protojson.Marshal(one)
		return action(regexp.MustCompile(`("spellId":\s*)11672\b`).ReplaceAllString(string(raw), "${1}18881"))
	}
	for _, g := range r.Groups {
		if !strings.HasSuffix(g.Name, "Target DoT Logic") {
			continue
		}
		own, end := []*proto.APLListItem{}, len(g.Actions)
		for i, one := range g.Actions {
			if one.Action.GetCastSpell().GetSpellId().GetSpellId() == 11672 {
				own = append(own, &proto.APLListItem{Action: copied(one.Action)})
				if g.Name == "Single Target DoT Logic" {
					end = i + 1
				} else {
					// The turn to the next enemy follows its spell, and the last line goes back to the first enemy once all is there.
					own = append(own, &proto.APLListItem{Action: copied(g.Actions[i+1].Action)})
					end = len(g.Actions) - 1
					all := g.Actions[end].Action.Condition.GetAnd()
					for _, v := range all.Vals {
						if strings.Contains(protojson.Format(v), "11672") {
							all.Vals = append(all.Vals, copied(&proto.APLAction{Condition: v}).Condition)
							break
						}
					}
				}
			}
		}
		g.Actions = slices.Insert(g.Actions, end, own...)
	}
}
func rotation(c character) *proto.APLRotation {
	if c.List != "" {
		return core.GetAplRotation(filepath.Dir(c.List), filepath.Base(c.List)).Rotation
	}
	list, siphons := strings.CutSuffix(c.Style, "_siphon")
	list, strikes := strings.CutSuffix(list, "_strike")
	name := func(names map[string]string) string {
		if v, ok := names[list]; ok {
			return v
		}
		panic("no list for " + c.Token + " " + c.Style)
	}
	switch c.Token {
	case "ROGUE":
		// "slice" and "backstab" are the two switches of the page.
		r := apl("ui/specs/rogue/dps", "default")
		for _, v := range r.ValueVariables {
			switch v.Name {
			case "Use Slice and Dice":
				v.Value.GetConst().Val = strconv.FormatBool(strings.Contains(c.Style, "slice"))
			case "Use Backstab":
				v.Value.GetConst().Val = strconv.FormatBool(strings.Contains(c.Style, "backstab"))
			}
		}
		return r
	case "HUNTER":
		return apl("ui/specs/hunter/dps", name(map[string]string{"mm": "turret", "bm": "turret_hawk", "sv": "turret", "sv_melee": "melee", "sv_weave": "default"}))
	case "PALADIN":
		return apl("ui/specs/paladin/retribution", name(map[string]string{"unsealed_wrath": "default", "holy_shock": "holy_shock"}))
	case "WARRIOR":
		return apl("ui/specs/warrior/dps", name(map[string]string{"fury": "fury", "fury_2h": "fury_2h", "arms": "arms"}))
	case "MAGE":
		r := apl("ui/specs/mage/dps", name(map[string]string{"arcane": "arcane", "arcane_bolt": "arcane", "arcaneFire": "arcaneFireFill", "frostfire": "ffb", "fire": "deepFire", "frost": "frost", "frostMana": "frost"}))
		if list == "arcane_bolt" {
			// The list of the page ends with Arcane Blast: who does not have it casts Frostbolt instead, as in MageCombat.lua.
			r.PriorityList = append(r.PriorityList, &proto.APLListItem{Action: action(`{"castSpell":{"spellId":{"spellId":10181}}}`)})
		}
		if strikes {
			// These lists strike a single enemy, whatever their number. From three on, Flamestrike goes first when it lands on a
			// ground that burns no more, as in MageCombat.lua. The next spell is chosen before the one on its way has landed: that one counts too.
			r.PriorityList = slices.Insert(r.PriorityList, 0, &proto.APLListItem{Action: action(`{"castSpell":{"spellId":{"spellId":10216}},"condition":{"and":{"vals":[
				{"not":{"val":{"spellIsCasting":{"spellId":{"spellId":10216}}}}},
				{"cmp":{"op":"OpLe","lhs":{"dotRemainingTime":{"spellId":{"spellId":10216}}},"rhs":{"spellCastTime":{"spellId":{"spellId":10216}}}}}]}}}`)})
		}
		return r
	case "PRIEST":
		if c.Style == "smite" {
			return page("../../tools/kept/smite.siml")
		}
		return page("ui/specs/priest/dps/defaults.siml")
	case "WARLOCK":
		r := build(name(map[string]string{"wrack": "aff_wrack", "ruin": "sm_ruin", "demoFire": "demo_fire_brand", "demoShadow": "demo_shadow_brand", "destruction": "destro", "wrack_bolt": "aff_wrack"}))
		if list == "wrack_bolt" {
			// The list of Affliction fills its time with Wrack: who does not have it casts Shadow Bolt instead, as in WarlockCombat.lua.
			r.PriorityList = slices.Insert(r.PriorityList, len(r.PriorityList)-1, &proto.APLListItem{Action: action(`{"castSpell":{"spellId":{"spellId":11661}}}`)})
		}
		if siphons {
			siphon(r)
		}
		return r
	case "SHAMAN":
		if c.Style == "enhancement" {
			return page("ui/specs/shaman/enhancement/defaults.siml")
		}
		r := page("ui/specs/shaman/elemental/defaults.siml")
		if c.Style == "elemental_chain" {
			// The line of Chain Lightning names Lightning Mastery. Without this talent the reference drops the half of the
			// condition that it cannot read, and never casts the spell on a single target. Here he casts it as long as his mana
			// pays for Lightning Bolts until the end, as in ShamanCombat.lua.
			for _, item := range r.PriorityList {
				if item.Action.GetCastSpell().GetSpellId().GetSpellId() == 10605 {
					item.Action.Condition = value(`{"or":{"vals":[{"cmp":{"op":"OpGt","lhs":{"numberTargets":{}},"rhs":{"const":{"val":"1"}}}},
						{"cmp":{"op":"OpGe","lhs":{"currentMana":{}},"rhs":{"math":{"op":"OpMul","rhs":{"spellCurrentCost":{"spellId":{"spellId":15208}}},
						"lhs":{"math":{"op":"OpDiv","lhs":{"remainingTime":{}},"rhs":{"spellCastTime":{"spellId":{"spellId":15208}}}}}}}}}]}}`)
				}
			}
		}
		return r
	case "DRUID":
		if c.Style == "cat" {
			return apl("ui/specs/druid/feralcat", "adaptive")
		}
		return page("ui/specs/druid/balance/defaults.siml")
	}
	panic("no such class: " + c.Token)
}

// The lists of the page are written for its talents. A condition on an aura that the character does not have is dropped there: Cone of
// Cold "at five Winter's Chill" then leaves on every cooldown, Arcane Missiles "under Missile Barrage" all the time. Here such an aura
// is not active, and a spell that he does not know is not ready, as in our lists.
var unknown = regexp.MustCompile(`(No aura found|does not know spell).*\{SpellID: (\d+)`)
var never = map[protoreflect.Name]string{"aura_is_active": "false", "aura_is_inactive": "true", "aura_num_stacks": "0", "aura_remaining_time": "0",
	"aura_is_active_on_any_target": "false", "aura_is_active_on_all_targets": "false", "dot_is_active": "false", "dot_remaining_time": "0",
	"spell_is_ready": "false", "spell_time_to_ready": "9999s", "spell_is_casting": "false", "spell_can_cast": "false"}

func misses(s *proto.APLStats) (auras, spells map[int32]bool) {
	auras, spells = map[int32]bool{}, map[int32]bool{}
	for _, m := range unknown.FindAllStringSubmatch(protojson.Format(s), -1) {
		id, _ := strconv.Atoi(m[2])
		if m[1] == "No aura found" {
			auras[int32(id)] = true
		} else {
			spells[int32(id)] = true
		}
	}
	return
}
func without(m protoreflect.Message, auras, spells map[int32]bool) {
	if v, ok := m.Interface().(*proto.APLValue); ok {
		if f := m.WhichOneof(m.Descriptor().Oneofs().ByName("value")); f != nil && never[f.Name()] != "" {
			id := 0
			held := spells
			inner := m.Get(f).Message()
			for _, word := range []protoreflect.Name{"aura_id", "spell_id"} {
				if q := inner.Descriptor().Fields().ByName(word); q != nil && inner.Has(q) {
					id = int(inner.Get(q).Message().Interface().(*proto.ActionID).GetSpellId())
					if word == "aura_id" {
						held = auras
					}
				}
			}
			if held[int32(id)] {
				v.Value = &proto.APLValue_Const{Const: &proto.APLValueConst{Val: never[f.Name()]}}
				return
			}
		}
	}
	m.Range(func(f protoreflect.FieldDescriptor, v protoreflect.Value) bool {
		if f.Message() == nil || f.IsMap() {
			return true
		}
		if f.IsList() {
			for i := 0; i < v.List().Len(); i++ {
				without(v.List().Get(i).Message(), auras, spells)
			}
		} else {
			without(v.Message(), auras, spells)
		}
		return true
	})
}

// What our lists cast in place of a spell that a talent teaches: before the fight, and where the mana for it is counted.
func instead(c character, r *proto.APLRotation, spells map[int32]bool) {
	replace := func(m protoreflect.ProtoMessage, old, new int32) {
		raw, _ := protojson.Marshal(m)
		named := regexp.MustCompile(fmt.Sprintf(`"spellId":\s*%d\b`, old))
		if err := protojson.Unmarshal(named.ReplaceAll(raw, []byte(fmt.Sprintf(`"spellId":%d`, new))), m); err != nil {
			panic(err)
		}
	}
	first := map[string][2]int32{"arcane": {1326082, 10181}, "arcane_bolt": {1326082, 10181}, "arcaneFire": {1326082, 10207}, "fire": {18809, 10151}, "frostfire": {18809, 10151},
		"destruction": {1293813, 11661}}[strings.TrimSuffix(strings.TrimSuffix(c.Style, "_siphon"), "_strike")]
	if !spells[first[0]] {
		return
	}
	for _, one := range r.PrepullActions {
		replace(one, first[0], first[1])
	}
	for _, one := range r.PriorityList {
		if one.Action.GetGroupReference() != nil || c.Token == "WARLOCK" {
			replace(one, first[0], first[1])
		}
	}
	for _, one := range r.Groups {
		if c.Token == "WARLOCK" {
			replace(one, first[0], first[1])
		}
	}
}
func collect(x *proto.UnitMetrics, prefix string, foes int, n, seconds float64, out map[string][6]float64) {
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		}
		for _, m := range a.Targets {
			if m.Damage <= 0 || int(m.UnitIndex) >= foes {
				continue
			}
			v := out[prefix+key]
			v[0] += float64(m.Casts) / n
			v[1] += m.Damage / n / seconds
			// What lands, the critical strikes among it, then the same for the damage over time.
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			v[2] += float64(m.Hits+m.ResistedHits+m.PiercedHits+m.Glances+crits) / n
			v[3] += float64(crits) / n
			v[4] += float64(m.Ticks+m.ResistedTicks+m.PiercedTicks+ticks) / n
			v[5] += float64(ticks) / n
			out[prefix+key] = v
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+"/", foes, n, seconds, out)
	}
}

// How often each spell goes off in each twenty seconds of a fight, on the average of so many.
func when(raid *proto.Raid, enc *proto.Encounter, fights int) {
	line := regexp.MustCompile(`^\[(-?[\d.]+)\]\s+\[DeltaSim \(#1\)\]\s+Completed cast \{(\w+): (\d+)`)
	bins := int(enc.Duration/20) + 1
	seen := map[string][]float64{}
	for seed := 1; seed <= fights; seed++ {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: int64(seed), Debug: true}})
		for _, text := range strings.Split(r.Logs, "\n") {
			if m := line.FindStringSubmatch(text); m != nil {
				at, _ := strconv.ParseFloat(m[1], 64)
				key := m[2] + " " + m[3]
				if seen[key] == nil {
					seen[key] = make([]float64, bins)
				}
				seen[key][min(bins-1, int(max(0, at)/20))] += 1 / float64(fights)
			}
		}
	}
	for key, counts := range seen {
		fmt.Printf("%-16s", key)
		for _, v := range counts {
			fmt.Printf(" %5.2f", v)
		}
		fmt.Println()
	}
}
func play(c character, n int) (out answer) {
	defer func() {
		if r := recover(); r != nil {
			out = answer{Error: fmt.Sprint(r)}
		}
	}()
	s := &proto.IndividualSimSettings{}
	if err := (protojson.UnmarshalOptions{}).Unmarshal([]byte(c.Text), s); err != nil {
		return answer{Error: err.Error()}
	}
	p := s.Player
	p.Rotation = rotation(c)
	if c.Token == "ROGUE" {
		// His engine is held against fights with this reaction (tools/reference_test.go). A player's costs him half a percent at most.
		p.ReactionTimeMs, p.ReactionTimeMaxMs = 10, 0
	}
	// The blows of a boss, his size and what else a page keeps to itself.
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if stats.ErrorResult != "" {
		return answer{Error: stats.ErrorResult}
	}
	final := stats.RaidStats.Parties[0].Players[0].FinalStats
	if c.List == "" && (c.Token == "MAGE" || c.Token == "WARLOCK") {
		auras, spells := misses(stats.RaidStats.Parties[0].Players[0].RotationStats)
		instead(c, p.Rotation, spells)
		list := p.Rotation.PriorityList[:0]
		for _, one := range p.Rotation.PriorityList {
			// Nothing to wait for before his long cooldowns, and no Improved Scorch to keep: these two follow the talent.
			scorch := one.Action.GetCastSpell().GetSpellId().GetSpellId() == 10207 && one.Action.Condition != nil && auras[22959]
			if one.Action.GetAutocastOtherCooldowns() == nil {
				without(one.ProtoReflect(), auras, spells)
			}
			if !scorch {
				list = append(list, one)
			}
		}
		p.Rotation.PriorityList = list
		for _, one := range p.Rotation.Groups {
			without(one.ProtoReflect(), auras, spells)
		}
	}
	if fights, _ := strconv.Atoi(os.Getenv("RS_WHEN")); fights > 0 {
		when(raid, s.Encounter, fights)
		return out
	}
	if seed, _ := strconv.ParseInt(os.Getenv("RS_TRACE"), 10, 64); seed > 0 {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: seed, Debug: true}})
		for _, line := range strings.Split(r.Logs, "\n") {
			keep := len(os.Args) < 2
			for _, word := range os.Args[1:] {
				keep = keep || strings.Contains(line, word)
			}
			if keep {
				fmt.Println(line)
			}
		}
		return out
	}
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: luck()}})
	if r.Error != nil {
		return answer{Error: r.Error.Message}
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	out = answer{DPS: r.RaidMetrics.Dps.Avg, SD: r.RaidMetrics.Dps.Stdev, Stats: final.Stats, Pseudo: final.PseudoStats, Actions: map[string][6]float64{}, Mana: map[string][2]float64{}}
	collect(x, "", len(s.Encounter.Targets), float64(n), s.Encounter.Duration, out.Actions)
	for _, q := range x.Resources {
		if q.Type != proto.ResourceType_ResourceTypeMana {
			continue
		}
		key := strings.Join(strings.Fields(q.Id.String()), " ")
		v := out.Mana[key]
		v[0] += float64(q.Events) / float64(n)
		v[1] += q.ActualGain / float64(n)
		out.Mana[key] = v
	}
	return out
}

// Every case starts from one seed, so an average over many cases keeps its luck. RS_SEED=999 draws another one.
func luck() int64 {
	if seed, err := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64); err == nil {
		return seed
	}
	return 12345
}
func main() {
	rogue.RegisterRogue()
	hunter.RegisterHunter()
	retribution.RegisterRetributionPaladin()
	dps.RegisterDpsWarrior()
	mage.RegisterMage()
	priest.RegisterPriest()
	warlock.RegisterWarlock()
	elemental.RegisterElementalShaman()
	enhancement.RegisterEnhancementShaman()
	balance.RegisterBalanceDruid()
	feralcat.RegisterFeralCatDruid()
	common.RegisterAllEffects()
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 200
	}
	raw, err := os.ReadFile(os.Getenv("RS_LIST"))
	var list []character
	if err == nil {
		err = json.Unmarshal(raw, &list)
	}
	if err != nil {
		panic(err)
	}
	out := make([]answer, len(list))
	for i, c := range list {
		out[i] = play(c, n)
		if os.Getenv("RS_TRACE") != "" || os.Getenv("RS_WHEN") != "" {
			return
		}
	}
	text, err := json.Marshal(out)
	if err == nil {
		err = os.WriteFile(os.Getenv("RS_OUT"), text, 0644)
	}
	if err != nil {
		panic(err)
	}
}
