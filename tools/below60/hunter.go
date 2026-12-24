// WoWSims Forever asked for a Hunter below level 60 (tools/below60/hunter.py builds it in a copy of the reference that accepts
// another level, and gives it its list).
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
	"github.com/wowsims/forever/sim/hunter"
	"google.golang.org/protobuf/encoding/protojson"
)

type ask struct {
	Text, Apl string            // the text of X.fight (Exchange.lua), the list of priorities
	Ids       map[string]int    // the rank of this level for each spell that the list names
	Vars      map[string]string // the switches of the list
	Held      bool              // the creature looks at the pet
	Front     bool              // or at the Hunter
	Growls    bool              // the pet pays for Growl
	Spares    bool              // nothing is cast in the second half of the fight
	Long      bool              // what comes back in two minutes or more
	Ammo      float64           // damage a second
	Quiver    float64           // haste, in per cent
	Lack      [3]int            // the points of skill that each hand and the bow lack
	N         int
	Seed      int64
	Trace     []string
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

var spell = regexp.MustCompile(`"spellId":\s*(\d+)(,\s*"rank":\s*\d+)?`)

const half = `{"cmp":{"op":"OpLt","lhs":{"currentTimePercent":{}},"rhs":{"const":{"val":"50%"}}}}`

func rotation(a ask) *proto.APLRotation {
	r := core.GetAplRotation("ui/specs/hunter/dps/apls", a.Apl).Rotation
	raw, err := protojson.Marshal(r)
	must(err)
	text := spell.ReplaceAllStringFunc(string(raw), func(s string) string {
		if to, ok := a.Ids[spell.FindStringSubmatch(s)[1]]; ok {
			return `"spellId":` + strconv.Itoa(to)
		}
		return s
	})
	if os.Getenv("RS_DUMP") != "" {
		fmt.Println(text)
	}
	out := &proto.APLRotation{}
	must(protojson.Unmarshal([]byte(text), out))
	for _, v := range out.ValueVariables {
		if to, ok := a.Vars[v.Name]; ok {
			v.Value.GetConst().Val = to
		}
	}
	early := &proto.APLValue{}
	must(protojson.Unmarshal([]byte(half), early))
	var list []*proto.APLListItem
	for _, item := range out.PriorityList {
		if item.Action.GetAutocastOtherCooldowns() != nil && !a.Long {
			continue
		}
		// Who has no Strider Kick never runs out for a sting: the list asks for its speed, and drops a question on a spell that nobody has.
		if a.Ids["1317257"] == 1 && item.Action.GetMove() != nil {
			continue
		}
		if a.Spares && item.Action.GetGroupReference() == nil {
			if item.Action.Condition == nil {
				item.Action.Condition = early
			} else {
				item.Action.Condition = &proto.APLValue{Value: &proto.APLValue_And{And: &proto.APLValueAnd{Vals: []*proto.APLValue{early, item.Action.Condition}}}}
			}
		}
		list = append(list, item)
	}
	out.PriorityList = list
	return out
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
			crits := m.Crits + m.ResistedCrits + m.PiercedCrits + m.BlockedCrits
			ticks := m.CritTicks + m.ResistedCritTicks + m.PiercedCritTicks
			v[2] += float64(m.Hits+m.ResistedHits+m.PiercedHits+m.Glances+m.Blocks+crits) / n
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
func play(a ask) (out map[string]any) {
	defer func() {
		if r := recover(); r != nil {
			out = map[string]any{"error": fmt.Sprint(r)}
		}
	}()
	s := &proto.IndividualSimSettings{}
	must((protojson.UnmarshalOptions{}).Unmarshal([]byte(a.Text), s))
	p := s.Player
	p.Rotation = rotation(a)
	p.InFrontOfTarget = a.Front
	hunter.Held, hunter.Growls, hunter.AmmoDPS, hunter.QuiverHaste = a.Held, a.Growls, a.Ammo, a.Quiver
	options := p.GetHunter().Options.ClassOptions
	if options.PetType == proto.HunterOptions_Cat {
		options.PetAttackSpeed = proto.HunterOptions_FasterAttackII
	}
	for skill := range proto.WeaponSkill_name {
		lack := a.Lack[0]
		if skill > 10 {
			lack = a.Lack[2]
		}
		if skill > 0 && lack > 0 {
			p.WeaponSkills = append(p.WeaponSkills, &proto.WeaponSkillValue{Skill: proto.WeaponSkill(skill), Value: core.CharacterLevel*5 - int32(lack)})
		}
	}
	for i, t := range s.Encounter.Targets {
		whole := core.FreshDefaultTargetConfig()
		whole.Level, whole.MobType, whole.CreatureFamily = t.Level, t.MobType, t.CreatureFamily
		whole.Stats[proto.Stat_StatArmor] = t.Stats[proto.Stat_StatArmor]
		whole.Stats[proto.Stat_StatBlockValue] = 1
		s.Encounter.Targets[i] = whole
	}
	raid := core.SinglePlayerRaidProto(p, s.PartyBuffs, s.RaidBuffs, s.Debuffs)
	stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: s.Encounter})
	if stats.ErrorResult != "" {
		return map[string]any{"error": stats.ErrorResult}
	}
	final := stats.RaidStats.Parties[0].Players[0].FinalStats
	if len(a.Trace) > 0 {
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: a.Seed, Debug: true}})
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
	r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: s.Encounter, SimOptions: &proto.SimOptions{Iterations: int32(a.N), RandomSeed: a.Seed}})
	if r.Error != nil {
		return map[string]any{"error": r.Error.Message}
	}
	x := r.RaidMetrics.Parties[0].Players[0]
	actions, mana := map[string][6]float64{}, map[string][2]float64{}
	n := float64(a.N)
	collect(x, "", len(s.Encounter.Targets), n, s.Encounter.Duration, actions)
	for _, q := range x.Resources {
		if q.Type != proto.ResourceType_ResourceTypeMana {
			continue
		}
		key := strings.Join(strings.Fields(q.Id.String()), " ")
		v := mana[key]
		v[0] += float64(q.Events) / n
		v[1] += q.ActualGain / n
		mana[key] = v
	}
	return map[string]any{"dps": r.RaidMetrics.Dps.Avg, "sd": r.RaidMetrics.Dps.Stdev, "by": actions, "mana": mana, "stats": final.Stats, "pseudo": final.PseudoStats}
}
func main() {
	common.RegisterAllEffects()
	hunter.RegisterHunter()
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
	} else {
		fmt.Println(string(raw))
	}
}
