// Offline reference runner for the three tanks: Protection Warrior, Protection Paladin, Bear Druid. Run from the WoWSims checkout
// with -tags=with_db, as tools/warrior_bench.go: go run -tags=with_db <this file>, or build it once (tools/setup_reference.sh).
//
//	RS_TRIALS=5000 tank_bench warrior                    -> tests/warrior_tank_refs.json
//	RS_TRIALS=5000 RS_VARIATION=5 tank_bench warrior     -> tests/warrior_tank_varied_refs.json
//	RS_TRIALS=5000 RS_TARGETS=2,3,4 tank_bench   warrior -> tests/warrior_tank_multi_refs.json
//	RS_TRIALS=5000 RS_WAYS=1 tank_bench warrior          -> tests/warrior_tank_ways_refs.json, one talent, one habit, one race at a time
//	RS_TRIALS=5000 RS_OWN=1 tank_bench bear              -> tests/druid_tank_own_refs.json, nobody else makes the boss bleed: his page says that
//	                                                        somebody does, which hides when he does it himself
//	RS_TRIALS=5000 RS_WEAR=<file> tank_bench warrior     -> tests/warrior_tank_wear_refs.json, one change of gear a line
//
// "paladin" and "bear" in the place of "warrior". RS_ONLY=balanced keeps one build, RS_CASE="raid 180" the cases that hold these
// words, and RS_OUT writes elsewhere. A short fight is mostly luck: 45 seconds are played four times as often.
// RS_TRACE=1 prints one fight instead, line by line: RS_ONLY=balanced RS_CASE="page raid 180"
// RS_TRACE=1 tank_bench warrior Revenge 11601. RS_SEED picks it, or another luck for a whole table: what a gap keeps from one to the
// next is a cause, the rest is luck. RS_HEALED=1 gives the tank the healer of the reference's page, who is what makes a death or a
// burst mean something (TMI). By default he is healed whole twice a second, and what waits for a low life (Last Stand, Shield Wall,
// the racials of the Dwarf and the Orc) never goes: whether it goes would only depend on that healer.
//
// A line of RS_WEAR is a build and its changes, by slot of the reference: "balanced 12:21670", "threat 14:19019,-14:803" (an enchant),
// "balanced 15:0" (nothing there), "balanced mob:2 0:1234", "balanced mh:12404" (another stone).
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/feralbear"
	"github.com/wowsims/forever/sim/encounters"
	paladintank "github.com/wowsims/forever/sim/paladin/protection"
	"github.com/wowsims/forever/sim/siml"
	warriortank "github.com/wowsims/forever/sim/warrior/protection"
	goproto "google.golang.org/protobuf/proto"
)

type build struct {
	name, talents, pre, bis string
	// What changes over the first of his outfits, for a page that has a single one, then over the other one.
	dress, best func(*proto.Player)
}

// A tank of the reference: his builds (presets.ts), what his page gives him and what it puts on the boss (spec.ts).
type tank struct {
	class   string
	dir     string
	apl     string
	race    proto.Race
	builds  []build
	player  func() *proto.Player
	company func(p *proto.Player) (*proto.RaidBuffs, *proto.PartyBuffs)
	debuffs *proto.Debuffs
	talents []talent
	cases   []scenario
	ways    []scenario
	// What his list presses when his life is low.
	last []int32
}

type hits struct {
	Swings, Miss, Dodge, Parry, Block, Crit, Crush float64 // blows of the boss a fight, by what became of them
	Damage                                         float64 // a second
}

type sample struct {
	Name, Talents, GearName, Race, State, Revision string
	Gear                                           *proto.EquipmentSpec
	Consumables                                    *proto.ConsumesSpec `json:",omitempty"`
	Habits                                         []string            `json:",omitempty"`
	Foe                                            int32               `json:",omitempty"`
	N                                              int
	Duration                                       float64
	Targets                                        int
	DPS, SD                                        float64 // the three measures of a fight, each with its spread from one to the next
	TPS, TSD                                       float64
	DTPS, RSD                                      float64
	Own                                            float64 // of the damage taken, what he does to himself (a sapper charge), a second
	Life                                           float64 // his health
	TMI, Death                                     float64 `json:",omitempty"`
	Stats, Pseudo                                  []float64
	Sets                                           []string
	Blows                                          hits
	Actions                                        map[string][8]float64 // casts, DPS, TPS, hits, critical hits, misses, dodges and parries, ticks
	Resources                                      map[string][2]float64 // events and what they brought, by kind and source
	Auras                                          map[string]float64    // seconds up, "boss/" for those of the boss
}

type scenario struct {
	name, state string // solo, raid (that of the reference's page) or full (what its page drinks as well)
	duration    float64
	race        proto.Race
	bis         bool
	change      func(p *proto.Player)
	habits      []string
	talent      *talent // turned over: no rank where the build has some, every rank where it has none
	foe         proto.MobType
	only        string
}

// Where a talent sits in the string of a build, and how many ranks it has.
type talent struct {
	name        string
	tree, index int
	ranks       byte
}

func (t *talent) turn(code string) string {
	trees := append(strings.Split(code, "-"), "", "")[:3] // an empty tree at the end is not written
	ranks := []byte(trees[t.tree])
	for len(ranks) <= t.index {
		ranks = append(ranks, '0')
	}
	if ranks[t.index] == '0' {
		ranks[t.index] = t.ranks
	} else {
		ranks[t.index] = '0'
	}
	trees[t.tree] = string(ranks)
	return strings.Join(trees, "-")
}

// The enchant of the head, whose slot is 0.
const headEnchant = -100

// Several pieces at once: slot, item, slot, item... An enchant under the slot with a minus, nothing for the item 0.
func wear(pairs ...int32) func(*proto.Player) {
	return func(p *proto.Player) {
		gear := p.Equipment.Items
		for i := 0; i < len(pairs); i += 2 {
			slot, id := pairs[i], pairs[i+1]
			switch {
			case slot == headEnchant:
				gear[0].Enchant = id
			case slot < 0:
				gear[-slot].Enchant = id
			case id == 0:
				gear[slot] = &proto.ItemSpec{}
			default:
				gear[slot].Id, gear[slot].RandomSuffix = id, 0
			}
		}
	}
}

// The first set of consumables of each page, whatever the outfit, without the sapper charge: the addon keeps one explosive.
var warriorFood = &proto.ConsumesSpec{FlaskId: 274275, FoodId: 20452, ConjuredId: 9421, ExplosiveId: 260814, MhImbueId: 12643,
	ExtraIds: []int32{17048, 12451, 12460, 5206, 8410, 12217}, ElixirIds: []int32{13452, 9088, 250335, 13445}, OffensivePotId: 250943}

func warriorTalents() (out []talent) {
	for _, t := range []struct {
		name        string
		tree, index int
		ranks       byte
	}{
		{"improvedHeroicStrike", 0, 0, '3'}, {"deflection", 0, 1, '5'}, {"improvedTacticalMastery", 0, 4, '3'}, {"angerManagement", 0, 6, '1'},
		{"improvedRend", 0, 2, '3'}, {"boomingVoice", 1, 0, '5'}, {"cruelty", 1, 1, '5'}, {"unbridledWrath", 1, 3, '5'}, {"enrage", 1, 7, '5'}, {"flurry", 1, 16, '3'},
		{"improvedBloodrage", 2, 0, '2'}, {"shieldSpecialization", 2, 1, '5'}, {"anticipation", 2, 3, '5'}, {"improvedRevenge", 2, 4, '3'}, {"improvedThunderClap", 2, 5, '3'},
		{"masterOfDefense", 2, 7, '2'}, {"defiance", 2, 9, '3'}, {"improvedSunderArmor", 2, 10, '3'}, {"focusedRage", 2, 15, '3'}, {"bastion", 2, 16, '5'}, {"shieldSlam", 2, 17, '1'},
	} {
		out = append(out, talent(t))
	}
	return
}

func paladinTalents() (out []talent) {
	for _, t := range []struct {
		name        string
		tree, index int
		ranks       byte
	}{
		{"divineStrength", 0, 1, '5'}, {"improvedSeals", 0, 4, '5'}, {"purifyingPower", 0, 5, '2'}, {"holyConduit", 0, 8, '2'}, {"divinePrecision", 0, 9, '2'},
		{"consecratedGround", 0, 12, '2'}, {"holyShock", 0, 13, '1'},
		{"divineIntellect", 1, 0, '5'}, {"redoubt", 1, 1, '5'}, {"precision", 1, 2, '3'}, {"sacredDuty", 1, 4, '2'}, {"templarsBulwark", 1, 5, '1'}, {"shieldSpecialization", 1, 7, '2'},
		{"toughness", 1, 8, '5'}, {"swiftJudgement", 1, 9, '1'}, {"improvedRighteousFury", 1, 10, '3'}, {"anticipation", 1, 11, '5'}, {"holyShield", 1, 13, '1'},
		{"reckoning", 1, 14, '5'}, {"ironCreed", 1, 15, '3'}, {"shieldsworn", 1, 16, '1'},
		{"deflection", 2, 0, '5'}, {"benediction", 2, 1, '5'}, {"improvedJudgement", 2, 2, '2'}, {"conviction", 2, 3, '3'}, {"sanctifiedJudgement", 2, 4, '3'},
		{"vindication", 2, 5, '3'}, {"eyeForAnEye", 2, 9, '2'}, {"sacredArbiter", 2, 10, '1'}, {"vengeance", 2, 14, '3'},
	} {
		out = append(out, talent(t))
	}
	return
}

// What can change what a bear deals, threatens or takes (druid.proto gives the order).
func druidTalents() (out []talent) {
	for _, t := range []struct {
		name        string
		tree, index int
		ranks       byte
	}{
		{"genesis", 0, 1, '5'}, {"naturesMajesty", 0, 4, '2'}, {"naturesReach", 0, 5, '2'}, {"ferocity", 1, 0, '5'}, {"furor", 1, 1, '5'}, {"feralInstinct", 1, 3, '3'},
		{"thickHide", 1, 5, '3'}, {"savageFury", 1, 7, '2'}, {"feralCharge", 1, 8, '1'}, {"sharpenedClaws", 1, 9, '2'}, {"predatoryStrikes", 1, 10, '3'},
		{"lacerate", 1, 11, '1'}, {"bloodFrenzy", 1, 13, '2'}, {"leaderOfThePack", 1, 14, '1'}, {"naturalInstinct", 1, 15, '2'}, {"rendAndTear", 1, 16, '5'},
		{"naturalReaction", 1, 17, '5'}, {"primalBite", 1, 18, '1'}, {"heartOfTheWild", 2, 1, '5'}, {"naturalist", 2, 2, '5'}, {"subtlety", 2, 5, '3'},
	} {
		out = append(out, talent(t))
	}
	return
}

func siml_(path string) *proto.IndividualSimSettings {
	f, err := siml.ReadFile(path)
	if err != nil {
		panic(err)
	}
	return f.Settings
}

func tanks(who string) *tank {
	page := []scenario{}
	for _, state := range []string{"solo", "raid", "full"} {
		for _, seconds := range []float64{180, 45, 300} {
			page = append(page, scenario{name: "page", state: state, duration: seconds})
		}
	}
	page = append(page, scenario{name: "page", state: "raid", duration: 180, bis: true}, scenario{name: "page", state: "full", duration: 180, bis: true})
	raid := func(name string, change func(*proto.Player)) scenario {
		return scenario{name: name, state: "raid", duration: 180, change: change}
	}
	habit := func(name string, words ...string) scenario {
		return scenario{name: name, state: "raid", duration: 180, habits: words}
	}
	peoples := func(list ...proto.Race) (out []scenario) {
		for _, race := range list {
			out = append(out, scenario{name: strings.TrimPrefix(race.String(), "Race"), state: "raid", duration: 180, race: race})
		}
		return
	}
	switch who {
	case "warrior":
		warriortank.RegisterProtectionWarrior()
		dir := "ui/specs/warrior/protection"
		x := &tank{class: who, dir: dir, apl: "default", race: proto.Race_RaceOrc, last: []int32{871, 12975, 20594, 1299026},
			builds: []build{
				{"balanced", "04-05050005-050530120301021351", "prebis_balanced", "bis_balanced", nil, nil},
				{"threat", "103-0505000500-050032120331021351", "prebis_offensive", "bis_offensive", nil, nil},
			},
			player: func() *proto.Player {
				return &proto.Player{Class: proto.Class_ClassWarrior, Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Blacksmithing,
					Spec: &proto.Player_ProtectionWarrior{ProtectionWarrior: &proto.ProtectionWarrior{Options: &proto.ProtectionWarrior_Options{ClassOptions: &proto.WarriorOptions{
						QueueDelay: 250, UseBattleShout: true, DefaultStance: proto.WarriorStance_WarriorStanceDefensive, StanceSnapshot: true}}}}}
			},
			company: func(p *proto.Player) (*proto.RaidBuffs, *proto.PartyBuffs) {
				p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1}
				p.Consumables = warriorFood
				return &proto.RaidBuffs{PowerWordFortitude: true, MarkOfTheWild: true, StrengthOfEarthTotem: 1, WindfuryTotem: true, GraceOfAirTotem: 1, LeaderOfThePack: true, ShadowProtection: true}, &proto.PartyBuffs{}
			},
			debuffs: &proto.Debuffs{CurseOfRecklessness: true, FaerieFire: true, ExposeArmor: true, InsectSwarm: true, CurseOfWeakness: true, Vindication: true},
			talents: warriorTalents(),
		}
		// One slot changes at a time. The enchant stays on a replacement.
		x.cases = append(page, raid("no_shield", wear(15, 0)), raid("no_weapon_enchant", wear(-14, 0)))
		x.ways = append(append(x.ways, habit("page"), habit("noThunder", "-11581"), habit("noDemo", "-11556"), habit("noRend", "-11574"),
			habit("noSunder", "-11597"), habit("openArmor", "openArmor"), habit("weak", "weak")),
			peoples(proto.Race_RaceHuman, proto.Race_RaceDwarf, proto.Race_RaceNightElf, proto.Race_RaceGnome, proto.Race_RaceTauren, proto.Race_RaceTroll, proto.Race_RaceUndead, proto.Race_RaceHighOrderSkyborne)...)
		return x
	case "paladin":
		paladintank.RegisterProtectionPaladin()
		dir := "ui/specs/paladin/protection"
		set := siml_(dir + "/defaults.siml")
		// What a Judgement of Light gives back, and the threat of it, only depends on who else heals him.
		set.Debuffs.JudgementOfLight = false
		// The Judgement of the Crusader is his own: on the one he fights, from the pull on. Nobody else brings it, to the others neither.
		set.Debuffs.JudgementOfTheCrusader = proto.TristateEffect_TristateEffectMissing
		set.Player.Consumables.ExtraIds = []int32{12460} // no sapper charge: the addon keeps one explosive
		x := &tank{class: who, dir: dir, apl: "default", race: proto.Race_RaceHuman,
			// Its page has a single tree and a single outfit before the raids. The second build is ours: Holy Shock and Consecrated Ground in
			// the place of the last talents of Protection and of Retribution, a sword and trinkets that strike again.
			builds: []build{{"balanced", set.Player.TalentsString, "default", "balanced_bis", nil, nil},
				{"threat", "05015210222021-053021023033015", "default", "offensive_prebis", wear(3, 272411, 11, 19325, 12, 11815, 13, 22321, 14, 17705, -14, 1900, 15, 12602, -15, 1704), nil}},
			player: func() *proto.Player {
				p := goproto.Clone(set.Player).(*proto.Player)
				p.Consumables, p.Buffs = nil, nil
				return p
			},
			company: func(p *proto.Player) (*proto.RaidBuffs, *proto.PartyBuffs) {
				p.Buffs, p.Consumables = set.Player.Buffs, set.Player.Consumables
				return set.RaidBuffs, set.PartyBuffs
			},
			debuffs: set.Debuffs, talents: paladinTalents(), last: []int32{20594},
		}
		x.cases = append(page, raid("no_shield", wear(15, 0)), raid("no_libram", wear(16, 0)))
		x.ways = append(append(x.ways, habit("page"), habit("noGround", "-20924"), habit("noCrusader", "-20308"), habit("righteous", "righteous"), habit("noWisdom", "noWisdom")),
			peoples(proto.Race_RaceDwarf, proto.Race_RaceUndead)...)
		return x
	case "bear":
		feralbear.RegisterFeralBearDruid()
		dir := "ui/specs/druid/feralbear"
		x := &tank{class: "druid", dir: dir, apl: "adaptive", race: proto.Race_RaceTauren,
			// Its page has a single outfit for each tree, before the raids. The second ones are ours: the raid's set for tanks with armor and
			// avoidance, then its set for damage with what strikes again.
			builds: []build{
				{"bear", "-50230332123110125511-055", "bear", "bear", nil,
					wear(0, 280986, 1, 21506, 2, 280987, 4, 280988, 6, 280991, 8, 280989, 9, 280990, 10, 18879, 11, 21601, 12, 19406, 13, 13965, 14, 943)},
				{"hybrid", "050012-50230302123110125011-055", "hybrid", "hybrid", nil,
					wear(0, 280992, 1, 19377, 2, 280993, 4, 280994, 5, 21602, 6, 280997, 8, 280995, 9, 280996, 10, 19384, 11, 21205, 12, 11815, 13, 19406, 14, 17073, -14, 1900)},
			},
			player: func() *proto.Player {
				return &proto.Player{Class: proto.Class_ClassDruid, Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Blacksmithing, DistanceFromTarget: 25,
					Spec: &proto.Player_FeralBearDruid{FeralBearDruid: &proto.FeralBearDruid{Options: &proto.FeralBearDruid_Options{ClassOptions: &proto.DruidOptions{}, AssumeBleedActive: true}}}}
			},
			company: func(p *proto.Player) (*proto.RaidBuffs, *proto.PartyBuffs) {
				p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfMight: 1, Thorns: true}
				p.Consumables = &proto.ConsumesSpec{FlaskId: 274275, FoodId: 250068, ConjuredId: 9421, ExtraIds: []int32{10646, 12460, 8411, 12451, 21151},
					ElixirIds: []int32{9088, 250329, 13452, 3826}, DefensivePotId: 13455, OffensivePotId: 13442}
				return &proto.RaidBuffs{ArcaneIntellect: true, PrayerOfSpirit: true, MarkOfTheWild: true, PowerWordFortitude: true, ShadowProtection: true, FireResistanceAura: true,
						StrengthOfEarthTotem: 1, GraceOfAirTotem: 1, WindfuryTotem: true, BattleShout: 1},
					&proto.PartyBuffs{DevotionAura: true, ManaSpringTotem: proto.TristateEffect_TristateEffectRegular, RetributionAura: true}
			},
			debuffs: &proto.Debuffs{JudgementOfWisdom: true, ExposeArmor: true, SunderArmor: true, Vindication: true}, last: []int32{22812, 22842}, talents: druidTalents(),
		}
		x.cases = append(page, raid("no_idol", wear(16, 0)), raid("no_weapon_enchant", wear(-14, 0)))
		x.ways = append(append(x.ways, habit("page"), habit("noFire", "-9907"),
			habit("noEnrage", "-5229"), habit("openArmor", "openArmor"), habit("weak", "weak"), habit("noRoar", "weak", "-9898")),
			peoples(proto.Race_RaceNightElf, proto.Race_RaceHighOrderSkyborne, proto.Race_RaceWindshaperSkyborne)...)
		return x
	}
	panic("warrior, paladin or bear")
}

// The lines of his list that cast a spell go out of it.
func hide(p *proto.Player, id int32) {
	found := false
	for _, line := range p.Rotation.PriorityList {
		if line.Action.GetCastSpell().GetSpellId().GetSpellId() == id {
			found, line.Hide = true, true
		}
	}
	for _, line := range p.Rotation.PrepullActions {
		if line.Action.GetCastSpell().GetSpellId().GetSpellId() == id {
			found, line.Hide = true, true
		}
	}
	if !found {
		panic("no line casts " + strconv.Itoa(int(id)))
	}
}

// A line stays and never goes. Out of the list, the spell would be one of the cooldowns that its last line presses as soon as they
// are ready: Last Stand on the pull, and the racial of the Orc, which costs him a global cooldown. A list without that line gets one.
func never(p *proto.Player, id int32) {
	found := false
	no := &proto.APLValue{Value: &proto.APLValue_Const{Const: &proto.APLValueConst{Val: "false"}}}
	for _, line := range p.Rotation.PriorityList {
		if line.Action.GetCastSpell().GetSpellId().GetSpellId() == id {
			found, line.Action.Condition = true, no
		}
	}
	if !found {
		cast := &proto.APLActionCastSpell{SpellId: &proto.ActionID{RawId: &proto.ActionID_SpellId{SpellId: id}}}
		p.Rotation.PriorityList = append(p.Rotation.PriorityList, &proto.APLListItem{Action: &proto.APLAction{Condition: no, Action: &proto.APLAction_CastSpell{CastSpell: cast}}})
	}
}

// The list of a bear keeps a line aside for each trinket that he may wear, to enable with it, and some of them wait for a low life. Those of
// the other tanks press all that they wear as soon as it is ready (autocast_other_cooldowns): so does he here, a piece that his list ignores too.
// The last group comes after his explosive, whose blow on himself would empty a bubble.
func enable(p *proto.Player) {
	last := p.Rotation.Groups[len(p.Rotation.Groups)-1]
	for _, one := range p.Equipment.Items {
		found := one.Id == 0
		for _, group := range p.Rotation.Groups {
			for _, line := range group.Actions {
				id := line.Action.GetCastSpell().GetSpellId()
				if one.Id != 0 && (id.GetItemId() == one.Id || id.GetSpellId() == 29602 && one.Id == 23570) {
					line.Hide, line.Action.Condition = group != last, nil
					found = found || group == last
				}
			}
		}
		if !found && one.Id != 9449 { // the Manual Crowd Pummeler has its line in the list itself
			cast := &proto.APLActionCastSpell{SpellId: &proto.ActionID{RawId: &proto.ActionID_ItemId{ItemId: one.Id}}}
			last.Actions = append(last.Actions, &proto.APLListItem{Action: &proto.APLAction{Action: &proto.APLAction_CastSpell{CastSpell: cast}}})
		}
	}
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

func collect(x *proto.UnitMetrics, prefix string, me int32, r *sample) {
	n := float64(r.N)
	for _, a := range x.Actions {
		k := prefix + key(a.Id)
		v := r.Actions[k]
		for _, m := range a.Targets {
			// What hurts its own caster is no damage dealt.
			if m.UnitIndex == me {
				r.Own += m.Damage / r.Duration / n
				continue
			}
			for i, one := range []float64{float64(m.Casts), m.Damage / r.Duration, m.Threat / r.Duration, float64(m.Hits + m.Glances + m.Blocks), float64(m.Crits + m.BlockedCrits), float64(m.Misses), float64(m.Dodges + m.Parries), float64(m.Ticks + m.CritTicks)} {
				v[i] += one / n
			}
		}
		if v != [8]float64{} {
			r.Actions[k] = v
		}
	}
	for _, a := range x.Resources {
		k := strings.TrimPrefix(a.Type.String(), "ResourceType") + " " + key(a.Id)
		v := r.Resources[k]
		v[0] += float64(a.Events) / n
		v[1] += a.ActualGain / n
		r.Resources[k] = v
	}
	for _, a := range x.Auras {
		if a.UptimeSecondsAvg > 0 {
			r.Auras[prefix+key(a.Id)] += a.UptimeSecondsAvg
		}
	}
	for _, pet := range x.Pets {
		collect(pet, pet.Name+"/", me, r)
	}
}

func target(usual string) string {
	if out := os.Getenv("RS_OUT"); out != "" {
		return out
	}
	return usual
}

// A line of RS_WEAR.
func parse(line string) (string, scenario) {
	name, rest, _ := strings.Cut(strings.TrimSpace(line), " ")
	s := scenario{name: rest, state: "raid", duration: 180}
	var pairs []int32
	stone := int32(0)
	for _, word := range strings.FieldsFunc(rest, func(r rune) bool { return r == ',' || r == ' ' }) {
		left, right, _ := strings.Cut(word, ":")
		n, err := strconv.Atoi(right)
		switch left {
		case "mh":
			stone = int32(n)
		case "mob":
			s.foe = proto.MobType(n)
		case "bis":
			s.bis, err = true, nil
		default:
			slot, wrong := strconv.Atoi(left)
			if wrong != nil {
				err = wrong
			} else if left == "-0" {
				slot = headEnchant
			}
			pairs = append(pairs, int32(slot), int32(n))
		}
		if err != nil {
			panic(line)
		}
	}
	dress := wear(pairs...)
	s.change = func(p *proto.Player) {
		dress(p)
		if stone != 0 {
			p.Consumables = &proto.ConsumesSpec{MhImbueId: stone}
		}
	}
	return name, s
}

func main() {
	common.RegisterAllEffects()
	_ = encounters.AddDefaultPresetEncounter // its init puts the bosses there
	if len(os.Args) < 2 {
		panic("warrior, paladin or bear")
	}
	x := tanks(os.Args[1])
	n, _ := strconv.Atoi(os.Getenv("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	list, filename := x.cases, "../../tests/"+x.class+"_tank_refs.json"
	variation, _ := strconv.ParseFloat(os.Getenv("RS_VARIATION"), 64)
	if variation > 0 {
		filename = strings.Replace(filename, "_refs", "_varied_refs", 1)
	}
	counts := []int{1}
	if s := os.Getenv("RS_TARGETS"); s != "" {
		counts = nil
		for _, v := range strings.Split(s, ",") {
			k, err := strconv.Atoi(strings.TrimSpace(v))
			if err != nil || k < 1 || k > 20 {
				panic("RS_TARGETS")
			}
			counts = append(counts, k)
		}
		list = []scenario{{name: "page", state: "raid", duration: 180}}
		filename = strings.Replace(filename, "_refs", "_multi_refs", 1)
	}
	if os.Getenv("RS_WAYS") != "" {
		list = x.ways
		for i := range x.talents {
			list = append(list, scenario{name: x.talents[i].name, state: "raid", duration: 180, talent: &x.talents[i]})
		}
		filename = strings.Replace(filename, "_refs", "_ways_refs", 1)
	}
	if os.Getenv("RS_OWN") != "" {
		counts, list = []int{1, 2, 3, 4}, nil
		for _, d := range []float64{15, 45, 180} {
			list = append(list, scenario{name: "page", state: "solo", duration: d, habits: []string{"noBleed"}})
		}
		list = append(list, scenario{name: "page", state: "raid", duration: 180, habits: []string{"noBleed"}})
		filename = strings.Replace(filename, "_refs", "_own_refs", 1)
	}
	if s := os.Getenv("RS_WEAR"); s != "" {
		raw, err := os.ReadFile(s)
		if err != nil {
			panic(err)
		}
		list = nil
		for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
			name, one := parse(line)
			one.only = name
			list = append(list, one)
		}
		filename = strings.Replace(filename, "_refs", "_wear_refs", 1)
	}
	filename = target(filename)
	healed := os.Getenv("RS_HEALED") != ""
	boss := core.GetPresetTargetWithPath("Default/Raid Target").TunedConfig()
	var healer *proto.HealingModel
	for _, one := range core.PresetEncounters {
		if one.Path == "Default/Raid Target" {
			healer = one.HealingModel
		}
	}
	only, tracing, wanted := os.Getenv("RS_ONLY"), os.Getenv("RS_TRACE") != "", os.Getenv("RS_CASE")
	var output []sample
	for _, b := range x.builds {
		if only != "" && !strings.Contains(","+only+",", ","+b.name+",") {
			continue
		}
		for _, s := range list {
			tier := b.pre
			if s.bis {
				tier = b.bis
			}
			label := fmt.Sprintf("%s %s %.0f", s.name, s.state, s.duration)
			if s.bis {
				label += " bis"
			}
			if wanted != "" && !strings.Contains(label, wanted) || s.only != "" && s.only != b.name {
				continue
			}
			if s.race == proto.Race_RaceUnknown {
				s.race = x.race
			}
			p := x.player()
			p.Name, p.Race, p.TalentsString, p.InFrontOfTarget, p.ReactionTimeMs, p.ReactionTimeMaxMs = b.name, s.race, b.talents, true, 150, 350
			p.Equipment = core.GetGearSet(x.dir+"/gear_sets", tier).GearSet
			p.Rotation = core.GetAplRotation(x.dir+"/apls", x.apl).Rotation
			rb, pb, debuffs := &proto.RaidBuffs{}, &proto.PartyBuffs{}, &proto.Debuffs{}
			if s.state != "solo" {
				rb, pb = x.company(p)
				debuffs = goproto.Clone(x.debuffs).(*proto.Debuffs)
			} else {
				p.Buffs = &proto.IndividualBuffs{}
			}
			if s.state != "full" {
				p.Consumables = &proto.ConsumesSpec{}
			}
			p.HealingModel = &proto.HealingModel{Hps: 1e6, CadenceSeconds: .5, Presimmed: true}
			if healed {
				p.HealingModel = healer
			} else {
				if s.state != "solo" {
					p.HealingModel.InspirationUptime = healer.InspirationUptime
				}
				// Two blows between two heals can take a third of his life, and he is not dying.
				for _, id := range x.last {
					never(p, id)
				}
			}
			if b.dress != nil && !s.bis {
				b.dress(p)
			}
			if b.best != nil && s.bis {
				b.best(p)
			}
			if s.change != nil {
				s.change(p)
			}
			if s.talent != nil {
				p.TalentsString = s.talent.turn(p.TalentsString)
			}
			if x.class == "druid" {
				enable(p)
			}
			foe := goproto.Clone(boss).(*proto.Target)
			foe.MobType = s.foe
			for _, habit := range s.habits {
				switch habit {
				case "openArmor":
					debuffs.ExposeArmor = false
				case "weak":
					debuffs.CurseOfWeakness, debuffs.Vindication, debuffs.InsectSwarm = false, false, false
				case "noBleed":
					p.GetFeralBearDruid().Options.AssumeBleedActive = false
				case "noWisdom":
					debuffs.JudgementOfWisdom = false
				case "righteous": // his page has the line of this seal, put aside
					for _, line := range p.Rotation.PriorityList {
						switch line.Action.GetCastSpell().GetSpellId().GetSpellId() {
						case 20423:
							line.Hide = true
						case 20293:
							line.Hide = false
						}
					}
				default:
					id, _ := strconv.Atoi(strings.TrimPrefix(habit, "-"))
					hide(p, int32(id))
				}
			}
			raid := core.SinglePlayerRaidProto(p, pb, rb, debuffs)
			raid.Tanks = []*proto.UnitReference{{Type: proto.UnitReference_Player, Index: 0}}
			for _, count := range counts {
				enc := core.MakeSingleTargetEncounter(0)
				enc.Duration, enc.DurationVariation, enc.Targets = s.duration, variation, nil
				for len(enc.Targets) < count {
					enc.Targets = append(enc.Targets, goproto.Clone(foe).(*proto.Target))
				}
				seed, _ := strconv.ParseInt(os.Getenv("RS_SEED"), 10, 64)
				if tracing {
					r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: max(seed, 1), Debug: true}})
					if r.Error != nil {
						panic(r.Error)
					}
					fmt.Println("==", b.name, label, count, "targets")
					for _, line := range strings.Split(r.Logs, "\n") {
						keep := len(os.Args) == 2
						for _, w := range os.Args[2:] {
							keep = keep || strings.Contains(line, w)
						}
						if keep {
							fmt.Println(line)
						}
					}
					continue
				}
				stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
				if seed == 0 {
					seed = 12345
				}
				n := n
				if s.duration < 180 {
					n = int(float64(n) * 180 / s.duration)
				}
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: seed}})
				if r.Error != nil {
					panic(r.Error)
				}
				me := r.RaidMetrics.Parties[0].Players[0]
				row := sample{Name: b.name, Talents: p.TalentsString, GearName: s.name, Race: strings.TrimPrefix(s.race.String(), "Race"), State: s.state, Revision: strings.TrimSpace(string(hash)), Gear: p.Equipment, Habits: s.habits, Foe: int32(s.foe),
					N: n, Duration: s.duration, Targets: count, DPS: me.Dps.Avg, SD: me.Dps.Stdev, TPS: me.Threat.Avg, TSD: me.Threat.Stdev, DTPS: me.Dtps.Avg, RSD: me.Dtps.Stdev,
					Life: stats.FinalStats.Stats[proto.Stat_StatHealth], Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
					Actions: map[string][8]float64{}, Resources: map[string][2]float64{}, Auras: map[string]float64{}}
				if s.bis {
					row.GearName += " bis"
				}
				if healed {
					row.TMI, row.Death = me.Tmi.Avg, me.ChanceOfDeath
				}
				if !goproto.Equal(p.Consumables, &proto.ConsumesSpec{}) {
					row.Consumables = p.Consumables
				}
				collect(me, "", me.UnitIndex, &row)
				for i, foe := range r.EncounterMetrics.Targets {
					if i == 0 {
						for _, a := range foe.Auras {
							if a.UptimeSecondsAvg > 0 {
								row.Auras["boss/"+key(a.Id)] += a.UptimeSecondsAvg
							}
						}
					}
					for _, a := range foe.Actions {
						for _, m := range a.Targets {
							k := float64(n)
							row.Blows.Swings += float64(m.Hits+m.Crits+m.Misses+m.Dodges+m.Parries+m.Blocks+m.Crushes) / k
							row.Blows.Miss += float64(m.Misses) / k
							row.Blows.Dodge += float64(m.Dodges) / k
							row.Blows.Parry += float64(m.Parries) / k
							row.Blows.Block += float64(m.Blocks) / k
							row.Blows.Crit += float64(m.Crits) / k
							row.Blows.Crush += float64(m.Crushes) / k
							row.Blows.Damage += m.Damage / k / s.duration
						}
					}
				}
				fmt.Printf("%s %s x%d dps %.1f (%.1f) tps %.1f (%.1f) dtps %.1f (%.1f) life %.0f own %.1f tmi %.1f death %.3f\n", b.name, label, count, row.DPS, row.SD, row.TPS, row.TSD, row.DTPS, row.RSD, row.Life, row.Own, row.TMI, row.Death)
				output = append(output, row)
			}
		}
	}
	if tracing {
		return
	}
	// One case a line: a change of one case is one line of the history.
	var text strings.Builder
	for i, x := range output {
		raw, err := json.Marshal(x)
		if err != nil {
			panic(err)
		}
		text.WriteString(map[bool]string{true: "[\n", false: ",\n"}[i == 0])
		text.Write(raw)
	}
	if err = os.WriteFile(filename, []byte(text.String()+"\n]\n"), 0644); err != nil {
		panic(err)
	}
}
