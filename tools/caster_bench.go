// Offline reference runner for the classes that cast. Run from the WoWSims checkout with -tags=with_db.
//
//	RS_TRIALS=1000 ../bin/caster_bench mage               every case of the class, tests/mage_refs.json
//	RS_TRIALS=1000 RS_VARIATION=5 ../bin/caster_bench mage the same with a length drawn within 5 s, tests/mage_varied_refs.json
//	RS_TRIALS=1000 RS_TARGETS=1,2,3,4,5,8 ../bin/caster_bench mage  several identical targets, tests/mage_multi_refs.json
//	RS_TRIALS=1000 RS_SWAPS="frost 12=18820;fire 14=944/7942" ../bin/caster_bench mage  the pre-raid outfit with other pieces,
//	    tests/mage_gear_refs.json. python tests/casters.py swaps MAGE prints those of the last file.
//	RS_EFFECTS=1 ../bin/caster_bench mage                  what buffs, sets and consumables add to the statistics, effects_mage.json
//	RS_ONLY=frost, RS_OUT=<file>                           one build, another file
//	../bin/caster_bench mage trace frost [words...]        one fight line by line, the lines that hold one of the words.
//	    TRACE_SEED picks the fight, TRACE_STATE (solo, raid, full), TRACE_GEAR (pre, bis or other pieces), TRACE_DURATION and TRACE_TARGETS its case.
//
// A new class adds its builds to `classes`: the talents, priority lists and gear sets of its own page of the reference.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"regexp"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/mage"
	goproto "google.golang.org/protobuf/proto"
	"google.golang.org/protobuf/reflect/protoreflect"
)

// One build of the reference: the constant of presets.ts that holds its talents, its list, its two outfits and the
// scroll its page puts on the weapon.
type build struct {
	name, talents, apl, pre, bis string
	scroll                       int32
}
type caster struct {
	dir      string
	class    proto.Class
	register func()
	spec     func(*proto.Player)
	builds   []build
	// The staff or the pair of weapons of the case "weapon", and the case that wears one piece more or less.
	weapon   int32
	consumes *proto.ConsumesSpec
	races    []proto.Race
}

var classes = map[string]caster{
	"mage": {
		dir: "ui/specs/mage/dps", class: proto.Class_ClassMage, register: mage.RegisterMage,
		spec: func(p *proto.Player) {
			p.Spec = &proto.Player_Mage{Mage: &proto.Mage{Options: &proto.Mage_Options{ClassOptions: &proto.MageOptions{DefaultMageArmor: proto.MageArmor_MageArmorMageArmor}}}}
		},
		builds: []build{
			{"arcane", "ArcaneTalents", "arcane", "preraid", "raidArcane", 277502},
			{"arcane_fire", "ArcaneFireTalents", "arcaneFireFill", "preraid", "raidArcane", 277502},
			{"ffb", "FFBTalents", "ffb", "preraidFire", "raidFire", 277500},
			{"fire", "FireTalents", "deepFire", "preraidFire", "raidFire", 277500},
			{"frost", "FrostIncinTalents", "frost", "preraidFrost", "raidFrost", 277501},
			{"frost_med", "FrostMedTalents", "frost", "preraidFrost", "raidFrost", 277501},
		},
		weapon: 278229,
		// DefaultConsumables of presets.ts. The scroll on the weapon follows the build.
		consumes: &proto.ConsumesSpec{FlaskId: 13512, FoodId: 13933, ElixirIds: []int32{13454, 250348, 250341, 250329}, MhImbueId: 20750, ResourcePotId: 13444},
		races:    []proto.Race{proto.Race_RaceGnome, proto.Race_RaceHighOrderSkyborne, proto.Race_RaceOrc, proto.Race_RaceUndead, proto.Race_RaceTroll},
	},
}

type sample struct {
	Name, Talents, GearName, Race string
	Revision                      string
	Gear                          *proto.EquipmentSpec
	N                             int
	Duration                      float64
	State                         string              // solo, raid, full: no buff, the buffs of the reference's page, its consumables as well
	Consumes                      *proto.ConsumesSpec `json:",omitempty"`
	DPS, SD                       float64
	Stats, Pseudo                 []float64
	Sets                          []string
	Actions                       map[string][7]float64 // casts, dps, hits, critical hits, misses, ticks, critical ticks of one fight
	Mana                          map[string]float64    // gained in one fight, by source
	Targets                       int
}

func average(x *proto.UnitMetrics, r *sample) {
	n := float64(r.N)
	for _, a := range x.Actions {
		key := strconv.Itoa(int(a.Id.GetSpellId()))
		if key == "0" {
			key = strings.Join(strings.Fields(a.Id.String()), " ")
		}
		if a.Id.GetTag() != 0 {
			key += "/" + strconv.Itoa(int(a.Id.GetTag()))
		}
		for _, m := range a.Targets {
			// Partial resists and Spell Piercing are counted inside these.
			if m.Casts == 0 && m.Damage == 0 && m.Hits+m.Crits+m.Ticks+m.CritTicks == 0 {
				continue
			}
			v := r.Actions[key]
			for i, x := range []float64{float64(m.Casts), m.Damage / r.Duration, float64(m.Hits), float64(m.Crits), float64(m.Misses), float64(m.Ticks), float64(m.CritTicks)} {
				v[i] += x / n
			}
			r.Actions[key] = v
		}
	}
	for _, a := range x.Resources {
		if a.Type == proto.ResourceType_ResourceTypeMana && a.ActualGain > 0 {
			key := strings.Join(strings.Fields(a.Id.String()), " ")
			r.Mana[key] += a.ActualGain / n
		}
	}
}

func setting(name string) string { return os.Getenv(name) }
func number(name string) float64 {
	v, _ := strconv.ParseFloat(setting(name), 64)
	return v
}
func talents(dir string) map[string]string {
	text, err := os.ReadFile(dir + "/presets.ts")
	if err != nil {
		panic(err)
	}
	out := map[string]string{}
	for _, m := range regexp.MustCompile(`(?s)export const (\w+) = PresetUtils\.makePresetTalents\(.*?talentsString: '([\d-]+)'`).FindAllStringSubmatch(string(text), -1) {
		out[m[1]] = m[2]
	}
	return out
}

// The settings of the reference's page: reaction, end of a channel, distance, professions.
func player(c caster, name string, race proto.Race) *proto.Player {
	p := &proto.Player{Name: name, Class: c.class, Race: race, Consumables: &proto.ConsumesSpec{}, Buffs: &proto.IndividualBuffs{},
		ReactionTimeMs: 150, ReactionTimeMaxMs: 350, ChannelClipDelayMs: 100, ChannelClipDelayMaxMs: 250, DistanceFromTarget: 20,
		Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Tailoring}
	c.spec(p)
	return p
}

func fight(p *proto.Player, state string, duration, variation float64, count int) (*proto.Raid, *proto.Encounter) {
	rb, pb := &proto.RaidBuffs{}, &proto.PartyBuffs{}
	// Curse of the Elements is on the target in every state, as for the other classes (tools/class_bench.go).
	debuffs := &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true}
	if state != "solo" {
		rb = &proto.RaidBuffs{PrayerOfSpirit: true, ArcaneIntellect: true, MarkOfTheWild: true, PowerWordFortitude: true, MoonkinAura: true}
		pb = &proto.PartyBuffs{ManaSpringTotem: proto.TristateEffect_TristateEffectImproved, ManaTideTotems: 1, DarkInspiration: 5}
		p.Buffs = &proto.IndividualBuffs{GreaterBlessingOfKings: true, GreaterBlessingOfWisdom: 1}
		debuffs.JudgementOfWisdom = true
	}
	raid := core.SinglePlayerRaidProto(p, pb, rb, debuffs)
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration, enc.DurationVariation = duration, variation
	for len(enc.Targets) < count {
		enc.Targets = append(enc.Targets, enc.Targets[0])
	}
	return raid, enc
}

func main() {
	name := "mage"
	if len(os.Args) > 1 {
		name = os.Args[1]
	}
	c, ok := classes[name]
	if !ok {
		panic("no such class: " + name)
	}
	c.register()
	common.RegisterAllEffects()
	if setting("RS_EFFECTS") != "" {
		effects(name, c)
		return
	}
	if len(os.Args) > 3 && os.Args[2] == "trace" {
		trace(c, os.Args[3], os.Args[4:])
		return
	}
	n := int(number("RS_TRIALS"))
	if n < 1 {
		n = 100
	}
	hash, err := exec.Command("git", "rev-parse", "HEAD").Output()
	if err != nil {
		panic(err)
	}
	filename, variation := "../../tests/"+name+"_refs.json", number("RS_VARIATION")
	if variation > 0 {
		filename = "../../tests/" + name + "_varied_refs.json"
	}
	counts, multi := []int{1}, setting("RS_TARGETS") != ""
	if multi {
		counts = nil
		for _, v := range strings.Split(setting("RS_TARGETS"), ",") {
			k, err := strconv.Atoi(strings.TrimSpace(v))
			if err != nil || k < 1 || k > 20 {
				panic("RS_TARGETS")
			}
			counts = append(counts, k)
		}
		filename = "../../tests/" + name + "_multi_refs.json"
	}
	if v := setting("RS_OUT"); v != "" {
		filename = v
	}
	codes := talents(c.dir)
	var output []sample
	type variant struct {
		gear, state string
		duration    float64
		race        proto.Race
	}
	human := proto.Race_RaceHuman
	cases := []variant{{"pre", "solo", 180, human}, {"pre", "raid", 180, human}, {"bis", "raid", 180, human}, {"pre", "raid", 45, human}, {"pre", "raid", 300, human},
		{"weapon", "raid", 180, human}, {"no_trinket", "raid", 180, human}, {"no_chest", "raid", 180, human}, {"no_ring", "raid", 180, human},
		{"pre", "full", 180, human}, {"bis", "full", 180, human}}
	if multi {
		cases = []variant{{"pre", "raid", 180, human}}
	}
	// RS_SWAPS="frost 12=19950,13=0;fire 14=22335/7942": the pre-raid gear of a build with other pieces, by the
	// index of the slot in the reference (0 head to 16 ranged), an enchant after the slash.
	swaps := map[string][]string{}
	for _, v := range strings.Split(setting("RS_SWAPS"), ";") {
		if build, gear, ok := strings.Cut(strings.TrimSpace(v), " "); ok {
			swaps[build] = append(swaps[build], gear)
		}
	}
	if len(swaps) > 0 && setting("RS_OUT") == "" {
		filename = "../../tests/" + name + "_gear_refs.json"
	}
	for i, b := range c.builds {
		if only := setting("RS_ONLY"); only != "" && only != b.name {
			continue
		}
		list := cases
		if !multi {
			// Each build meets one other race, whose cooldown joins its own.
			list = append(append([]variant{}, cases...), variant{"pre", "raid", 180, c.races[i%len(c.races)]})
		}
		if len(swaps) > 0 {
			list = []variant{{"pre", "raid", 180, human}}
			for _, gear := range swaps[b.name] {
				list = append(list, variant{gear, "raid", 180, human})
			}
			if len(list) == 1 {
				continue
			}
		}
		for _, v := range list {
			for _, count := range counts {
				p := player(c, b.name, v.race)
				p.TalentsString = codes[b.talents]
				p.Rotation = core.GetAplRotation(c.dir+"/apls", b.apl).Rotation
				outfit := b.pre
				if v.gear == "bis" {
					outfit = b.bis
				}
				p.Equipment = goproto.Clone(core.GetGearSet(c.dir+"/gear_sets", outfit).GearSet).(*proto.EquipmentSpec)
				// Hold the rotation fixed and change one slot. Keep the existing enchant on a replacement.
				items := p.Equipment.Items
				switch v.gear {
				case "weapon":
					items[14].Id, items[15] = c.weapon, &proto.ItemSpec{}
				case "no_trinket":
					items[12] = &proto.ItemSpec{}
				case "no_chest":
					items[4] = &proto.ItemSpec{}
				case "no_ring":
					items[10] = &proto.ItemSpec{}
				}
				change(items, v.gear)
				if v.state == "full" {
					p.Consumables = goproto.Clone(c.consumes).(*proto.ConsumesSpec)
					p.Consumables.MhWeaponImbueId = b.scroll
				}
				raid, enc := fight(p, v.state, v.duration, variation, count)
				stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
				if r.Error != nil {
					panic(r.Error)
				}
				one := r.RaidMetrics.Parties[0].Players[0]
				row := sample{Name: b.name, Talents: p.TalentsString, GearName: v.gear, Race: strings.TrimPrefix(v.race.String(), "Race"), Revision: strings.TrimSpace(string(hash)), Gear: p.Equipment,
					N: n, Duration: v.duration, State: v.state, DPS: one.Dps.Avg, SD: one.Dps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
					Actions: map[string][7]float64{}, Mana: map[string]float64{}, Targets: count}
				if v.state == "full" {
					row.Consumes = p.Consumables
				}
				average(one, &row)
				fmt.Printf("%s %s %s %g s %s x%d  %.1f (%.1f)\n", b.name, v.gear, v.state, v.duration, row.Race, count, row.DPS, row.SD)
				output = append(output, row)
			}
		}
	}
	save(filename, output)
}

// Other pieces in some slots: "12=19950,14=944/7942", by the index of the slot, an enchant after the slash.
func change(items []*proto.ItemSpec, gear string) {
	if !strings.Contains(gear, "=") {
		return
	}
	whole := func(text string) int32 {
		value, err := strconv.Atoi(text)
		if err != nil {
			panic("gear: " + gear)
		}
		return int32(value)
	}
	for _, swap := range strings.Split(gear, ",") {
		slot, piece, _ := strings.Cut(swap, "=")
		id, enchant, enchanted := strings.Cut(piece, "/")
		index := whole(slot)
		if whole(id) == 0 {
			items[index] = &proto.ItemSpec{}
			continue
		}
		items[index].Id = whole(id)
		if enchanted {
			items[index].Enchant = whole(enchant)
		}
	}
}

func or(v, fallback string) string {
	if v == "" {
		return fallback
	}
	return v
}

// The log of one fight of a build.
func trace(c caster, name string, words []string) {
	for _, b := range c.builds {
		if b.name != name {
			continue
		}
		p := player(c, name, proto.Race_RaceHuman)
		p.TalentsString, p.Rotation = talents(c.dir)[b.talents], core.GetAplRotation(c.dir+"/apls", b.apl).Rotation
		outfit := b.pre
		if setting("TRACE_GEAR") == "bis" {
			outfit = b.bis
		}
		p.Equipment = core.GetGearSet(c.dir+"/gear_sets", outfit).GearSet
		change(p.Equipment.Items, setting("TRACE_GEAR"))
		state, duration := or(setting("TRACE_STATE"), "raid"), number("TRACE_DURATION")
		if duration == 0 {
			duration = 180
		}
		if state == "full" {
			p.Consumables = goproto.Clone(c.consumes).(*proto.ConsumesSpec)
			p.Consumables.MhWeaponImbueId = b.scroll
		}
		raid, enc := fight(p, state, duration, 0, int(number("TRACE_TARGETS")))
		seed, _ := strconv.Atoi(or(setting("TRACE_SEED"), "1"))
		r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: 1, RandomSeed: int64(seed), Debug: true}})
		if r.Error != nil {
			panic(r.Error)
		}
		for _, line := range strings.Split(r.Logs, "\n") {
			keep := len(words) == 0
			for _, w := range words {
				keep = keep || strings.Contains(line, w)
			}
			if keep {
				fmt.Println(line)
			}
		}
		return
	}
	panic("no such build: " + name)
}

func save(filename string, output any) {
	raw, err := json.MarshalIndent(output, "", " ")
	if err != nil {
		panic(err)
	}
	if err = os.WriteFile(filename, append(raw, '\n'), 0644); err != nil {
		panic(err)
	}
}

// Statistics of a bare character, then with one buff, one set threshold or one consumable at a time.
func effects(name string, c caster) {
	stats := func(gear *proto.EquipmentSpec, consumes *proto.ConsumesSpec, rb *proto.RaidBuffs, pb *proto.PartyBuffs, ib *proto.IndividualBuffs) *proto.UnitStats {
		p := player(c, name, proto.Race_RaceUndead) // no racial bonus on a statistic
		p.Equipment, p.Consumables, p.Buffs, p.Rotation = gear, consumes, ib, &proto.APLRotation{}
		raid := core.SinglePlayerRaidProto(p, pb, rb, &proto.Debuffs{})
		return core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: core.MakeSingleTargetEncounter(0)}).RaidStats.Parties[0].Players[0].FinalStats
	}
	out := map[string]*proto.UnitStats{}
	bare := func(gear *proto.EquipmentSpec, consumes *proto.ConsumesSpec) *proto.UnitStats {
		return stats(gear, consumes, &proto.RaidBuffs{}, &proto.PartyBuffs{}, &proto.IndividualBuffs{})
	}
	out["base"] = bare(&proto.EquipmentSpec{}, &proto.ConsumesSpec{})
	for _, set := range core.ItemSets() {
		gear := &proto.EquipmentSpec{}
		for i := int32(1); i <= 8; i++ {
			id := 9000000 + set.ID*10 + i
			core.AddToDatabase(&proto.SimDatabase{Items: []*proto.SimItem{{Id: id, Name: set.Name, SetId: set.ID, SetName: set.Name, Type: proto.ItemType(i), ScalingOptions: map[int32]*proto.ScalingItemProperties{0: {}}}}})
			gear.Items = append(gear.Items, &proto.ItemSpec{Id: id})
			if set.Bonuses[i] != nil {
				func() {
					// The bonus of another class can refuse this one.
					defer func() { _ = recover() }()
					out[fmt.Sprintf("set %d %d", set.ID, i)] = bare(gear, &proto.ConsumesSpec{})
				}()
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
			for level := 1; level <= 3; level++ {
				switch f.Kind() {
				case protoreflect.BoolKind:
					if level > 1 {
						continue
					}
					msg.Set(f, protoreflect.ValueOfBool(true))
				case protoreflect.Int32Kind:
					msg.Set(f, protoreflect.ValueOfInt32(int32(level)))
				case protoreflect.EnumKind:
					if level > 2 {
						continue
					}
					msg.Set(f, protoreflect.ValueOfEnum(protoreflect.EnumNumber(level)))
				default:
					continue
				}
				out[fmt.Sprintf("buff %s %d", f.JSONName(), level)] = stats(&proto.EquipmentSpec{}, &proto.ConsumesSpec{}, rb, pb, ib)
			}
		}
	}
	filename := "effects_" + name + ".json"
	if v := setting("RS_OUT"); v != "" {
		filename = v
	}
	save(filename, out)
	fmt.Println(filename, len(out))
}
