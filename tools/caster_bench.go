// Offline reference runner for the classes that cast. Run from the WoWSims checkout with -tags=with_db.
//
//	RS_TRIALS=4000 ../bin/caster_bench mage               every case of the class, tests/mage_refs.json. The others: priest,
//	    smite (the other Priest), shaman, druid, warlock
//	RS_VARIATION=5 ../bin/caster_bench mage               the same with a length drawn within 5 s, tests/mage_varied_refs.json
//	RS_TARGETS=1,2,3,4,5,8 ../bin/caster_bench mage       several identical targets, tests/mage_multi_refs.json
//	RS_SWAPS="frost 12=18820;fire 14=944/7942" ../bin/caster_bench mage  the pre-raid outfit with other pieces, by the index of
//	    the slot, an enchant after the slash: tests/mage_gear_refs.json. python tests/casters.py swaps MAGE prints those of the
//	    last file. For a Warlock, demon=Imp, gift=Voidwalker and curse=NoCurse change his demons and his curse.
//	RS_WAYS="balance eclipse=0;balance -9835;balance 9876>25298" ../bin/caster_bench druid  that outfit with other ranks of some
//	    talents, with the lines of the list that cast a spell left out, with another rank of a spell, with the Innervate of a
//	    Druid given to somebody else ("gift"), with the one of another Druid ("innervates") or a Power Infusion
//	    ("powerInfusions"): tests/druid_ways_refs.json. "solo" and "300s" change the case itself.
//	RS_EDITS="noDeath|cast shadow_word_death|# none" ../bin/caster_bench priest  that outfit with the page changed, for a class
//	    that has a single file for it: name|old text|new text and more pairs if needed, several changes apart by ";;". python
//	    tests/priest.py edits talents (or habits) prints those of tests/priest_talents_refs.json and tests/priest_habits_refs.json.
//	RS_STATE=full                                          plays the changes with the drinks of the page, or alone (solo)
//	RS_EFFECTS=1 ../bin/caster_bench mage                  what buffs, sets and consumables add to the statistics, effects_mage.json
//	RS_ONLY=frost, RS_OUT=<file>                           one build, another file
//	RS_TALENTS=<string>                                    other talents than those of the page
//	RS_MOB=1 RS_LEVEL=62                                   another kind of creature (proto.MobType), another level of the target
//	../bin/caster_bench mage trace frost [words...]        one fight line by line, the lines that hold one of the words.
//	    TRACE_SEED picks the fight, TRACE_STATE (solo, raid, full), TRACE_GEAR (pre, bis or other pieces), TRACE_RACE (NightElf...),
//	    TRACE_DURATION and TRACE_TARGETS its case, RS_EDITS and TRACE_WAY one change.
//
// A new class adds its builds to `classes`: the talents, priority lists and gear sets of its own page of the reference.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"regexp"
	"slices"
	"strconv"
	"strings"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/druid/balance"
	"github.com/wowsims/forever/sim/mage"
	"github.com/wowsims/forever/sim/priest"
	"github.com/wowsims/forever/sim/shaman/elemental"
	"github.com/wowsims/forever/sim/siml"
	"github.com/wowsims/forever/sim/warlock"
	"google.golang.org/protobuf/encoding/protojson"
	goproto "google.golang.org/protobuf/proto"
	"google.golang.org/protobuf/reflect/protoreflect"
)

// One build of the reference: the constant of presets.ts that holds its talents, its list, its two outfits and the
// scroll or the stone that its page puts on the weapon. "defaults" is what the single file of a page holds.
type build struct {
	name, talents, apl, pre, bis string
	scroll                       int32
}
type variant struct {
	gear, state string
	duration    float64
	race        proto.Race
	way         string
}
type caster struct {
	dir      string
	class    proto.Class
	register func()
	spec     func(*proto.Player)
	builds   []build
	// The staff or the pair of weapons of the case "weapon", which wears one piece more or less.
	weapon   int32
	consumes *proto.ConsumesSpec
	races    []proto.Race
	race     proto.Race       // of every case, a Human unless said
	own      *proto.RaidBuffs // what the character casts on itself, even alone
	others   []string         // more outfits from before the raids, one case each
	more     func(c caster, i int) []variant
	company  func(c caster, p *proto.Player, raid *proto.Raid) // the raid of its page, in place of that of fight
	// A page that is one file (defaults.siml) holds the talents, a list, the raid outfit, the drinks and the raid.
	page     bool
	settings *proto.IndividualSimSettings
	files    string  // the folder of the page that has a file for each build, with its talents, its list and its demons
	sheet    string  // the file of a page that is one file, defaults.siml unless said
	distance float64 // where he stands, twenty yards from the target unless said
}

const (
	human  = proto.Race_RaceHuman
	flying = proto.Race_RaceWindshaperSkyborne
)

func (c caster) player() proto.Race {
	if c.race != proto.Race_RaceUnknown {
		return c.race
	}
	return human
}

// The cases besides the usual ones. A build meets one other people, whose ability joins its own; a class with few builds shares
// them all out.
func peoples(c caster, i int) []variant {
	var list []variant
	for j := i % len(c.races); j < len(c.races); j += len(c.builds) {
		list = append(list, variant{"pre", "raid", 180, c.races[j], ""})
	}
	for _, name := range c.others {
		list = append(list, variant{name, "raid", 180, c.player(), ""})
	}
	return list
}

// A single build is seen in every state and at every length.
func everything(c caster) []variant {
	who := c.player()
	return []variant{{"bis", "solo", 180, who, ""}, {"pre", "solo", 45, who, ""}, {"pre", "solo", 300, who, ""}, {"bis", "raid", 45, who, ""}, {"bis", "raid", 300, who, ""},
		{"pre", "full", 45, who, ""}, {"pre", "full", 300, who, ""}, {"bis", "full", 45, who, ""}, {"bis", "full", 300, who, ""}}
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
		consumes: &proto.ConsumesSpec{FlaskId: 13512, FoodId: 13933, ElixirIds: []int32{13454, 250348, 250341, 250329}, MhImbueId: 20750, ResourcePotId: 13444, ExtraIds: []int32{277493}},
		races:    []proto.Race{proto.Race_RaceGnome, proto.Race_RaceHighOrderSkyborne, proto.Race_RaceOrc, proto.Race_RaceUndead, proto.Race_RaceTroll},
		more:     peoples,
	},
	"priest": {
		dir: "ui/specs/priest/dps", class: proto.Class_ClassPriest, register: priest.RegisterPriest, page: true,
		spec: func(p *proto.Player) {
			p.Spec = &proto.Player_DpsPriest{DpsPriest: &proto.DpsPriest{Options: &proto.DpsPriest_Options{ClassOptions: &proto.PriestOptions{Armor: proto.PriestOptions_InnerFire, PreShadowform: true}}}}
		},
		builds: []build{{"shadow", "defaults", "defaults", "pre_raid", "defaults", 0}},
		weapon: 278229,
		races:  []proto.Race{proto.Race_RaceDwarf, proto.Race_RaceNightElf, proto.Race_RaceGnome, proto.Race_RaceUndead, proto.Race_RaceTroll},
		// The two prayers that he casts on himself.
		own: &proto.RaidBuffs{PrayerOfSpirit: true, PowerWordFortitude: true},
		more: func(c caster, _ int) []variant {
			list := everything(c)
			for _, race := range c.races {
				list = append(list, variant{"pre", "raid", 180, race, ""}, variant{"pre", "raid", 45, race, ""}, variant{"bis", "full", 300, race, ""})
			}
			return list
		},
		// The raid that his page names. The totem is improved, as for the other classes: a raid is the same for everybody.
		company: func(c caster, p *proto.Player, raid *proto.Raid) {
			raid.Buffs, p.Buffs = c.settings.RaidBuffs, c.settings.Player.Buffs
			party := goproto.Clone(c.settings.PartyBuffs).(*proto.PartyBuffs)
			if party.ManaSpringTotem != 0 {
				party.ManaSpringTotem = proto.TristateEffect_TristateEffectImproved
			}
			raid.Parties[0].Buffs = party
		},
	},
	// The Shaman who casts. His page holds two sets of talents, one list and two outfits from before the raids.
	"shaman": {
		dir: "ui/specs/shaman/elemental", class: proto.Class_ClassShaman, register: elemental.RegisterElementalShaman, page: true,
		spec: func(p *proto.Player) {
			p.Spec = &proto.Player_ElementalShaman{ElementalShaman: &proto.ElementalShaman{Options: &proto.ElementalShaman_Options{ClassOptions: &proto.ShamanOptions{}}}}
		},
		builds: []build{
			{"tide", "defaults", "defaults", "pre_raid", "defaults", 0},
			{"focus", "ShamanisticFocusTalents", "defaults", "pre_raid", "defaults", 0},
		},
		weapon: 278229,
		races:  []proto.Race{proto.Race_RaceTroll, proto.Race_RaceOrc, proto.Race_RaceDwarf, proto.Race_RaceTauren},
		race:   flying,
		others: []string{"pre_raid_budget"},
		more:   peoples,
		// He drops his own Mana Spring and his own Mana Tide: the group does not give them.
		company: func(_ caster, _ *proto.Player, raid *proto.Raid) {
			raid.Parties[0].Buffs.ManaSpringTotem, raid.Parties[0].Buffs.ManaTideTotems = proto.TristateEffect_TristateEffectMissing, 0
		},
	},
	// The page of the Druid publishes one build. The aura of the Moonkin comes with his form, Mark of the Wild is his own spell.
	"druid": {
		dir: "ui/specs/druid/balance", class: proto.Class_ClassDruid, register: balance.RegisterBalanceDruid, page: true,
		spec: func(p *proto.Player) {
			p.Spec = &proto.Player_BalanceDruid{BalanceDruid: &proto.BalanceDruid{Options: &proto.BalanceDruid_Options{ClassOptions: &proto.DruidOptions{}}}}
		},
		builds: []build{{"balance", "defaults", "defaults", "pre_raid", "defaults", 0}},
		weapon: 278229, race: flying, own: &proto.RaidBuffs{MarkOfTheWild: true},
		races: []proto.Race{proto.Race_RaceNightElf, proto.Race_RaceTauren, proto.Race_RaceHighOrderSkyborne},
		more:  func(c caster, i int) []variant { return append(everything(c), peoples(c, i)...) },
	},
	// The page of the Warlock keeps the talents, the demons and the list of a build in one file of builds/. SM/Ruin left the
	// reference on 21 December 2026: tools/kept has what it was.
	"warlock": {
		dir: "ui/specs/warlock/dps", class: proto.Class_ClassWarlock, register: warlock.RegisterWarlock, files: "builds",
		spec: func(p *proto.Player) {
			p.Spec = &proto.Player_Warlock{Warlock: &proto.Warlock{Options: &proto.Warlock_Options{ClassOptions: &proto.WarlockOptions{}}}}
		},
		builds: []build{
			{"sm_ruin", "", "", "aff_wrack_preraid", "sm_ruin", 13603},
			{"aff_wrack", "", "", "aff_wrack_preraid", "aff_wrack", 13603},
			{"demo_fire_brand", "", "", "demo_fire_brand_preraid", "demo_fire_brand", 13701},
			{"demo_shadow_brand", "", "", "demo_shadow_brand_preraid", "demo_shadow_brand", 13603},
			{"destro", "", "", "destro_preraid", "destro", 13701},
		},
		weapon:   278229,
		consumes: &proto.ConsumesSpec{FlaskId: 13512, FoodId: 13935, ConjuredId: 12662, ElixirIds: []int32{250341, 250335, 13454, 250337, 9264, 6373}, MhImbueId: 20750, ResourcePotId: 13444, OffensivePotId: 250937},
		races:    []proto.Race{proto.Race_RaceOrc, proto.Race_RaceUndead, proto.Race_RaceGnome, proto.Race_RaceTroll, proto.Race_RaceOrc},
		// The outfit of the page in the other lengths too.
		more: func(c caster, i int) []variant {
			return []variant{{"pre", "raid", 180, c.races[i%len(c.races)], ""}, {"bis", "solo", 180, human, ""}, {"bis", "raid", 45, human, ""}, {"bis", "raid", 300, human, ""}}
		},
		// The group of his page: no Shaman who gives mana, no Dark Inspiration.
		company: func(_ caster, _ *proto.Player, raid *proto.Raid) {
			raid.Buffs = &proto.RaidBuffs{ArcaneIntellect: true, PrayerOfSpirit: true, MarkOfTheWild: true, PowerWordFortitude: true, GraceOfAirTotem: 1, WindfuryTotem: true, LeaderOfThePack: true, MoonkinAura: true}
			raid.Parties[0].Buffs = &proto.PartyBuffs{}
		},
	},
}

// The Smite Priest left the reference on 26 November 2026: tools/kept has his page. The other Priest in everything else, but for
// Holy Nova, that strikes who stands ten yards around him.
func init() {
	smite := classes["priest"]
	smite.dir, smite.sheet, smite.distance = "../../tools/kept", "smite.siml", 8
	smite.builds = []build{{"smite", "defaults", "defaults", "smite", "defaults", 0}}
	classes["smite"] = smite
}

// Reads the page of a class that has a single file for it.
func (c caster) read() caster {
	if c.page {
		f, err := siml.ReadFile(c.dir + "/" + or(c.sheet, "defaults.siml"))
		if err != nil {
			panic(err)
		}
		c.settings = f.Settings
	}
	return c
}

// The same class with other words on its page: other talents, a list with a line more or less.
func (c caster) edit(pairs []string) caster {
	path := c.dir + "/" + or(c.sheet, "defaults.siml")
	src, err := siml.ReadSource(path)
	if err != nil {
		panic(err)
	}
	text := string(src)
	for i := 0; i+1 < len(pairs); i += 2 {
		if strings.Count(text, pairs[i]) != 1 {
			panic("RS_EDITS: " + pairs[i])
		}
		text = strings.Replace(text, pairs[i], pairs[i+1], 1)
	}
	names, err := siml.DefaultNames()
	if err != nil {
		panic(err)
	}
	f, err := siml.Parse(path, []byte(text), names, siml.ReadSource)
	if err != nil {
		panic(err)
	}
	c.settings = f.Settings
	return c
}

// Where a file of the page is: in the reference, or in tools/kept for what left it.
func (c caster) folder(folder, file string) string {
	if _, err := os.Stat("../../tools/kept/" + file); err == nil {
		return "../../tools/kept"
	}
	return c.dir + "/" + folder
}

// The character of a build that has a file of its own.
func (c caster) open(name string) *proto.Player {
	file := name + ".build.json"
	raw, err := os.ReadFile(c.folder(c.files, file) + "/" + file)
	if err != nil {
		panic(err)
	}
	var build struct{ Player json.RawMessage }
	own := &proto.Player{}
	if err = json.Unmarshal(raw, &build); err == nil {
		err = protojson.UnmarshalOptions{DiscardUnknown: true}.Unmarshal(build.Player, own)
	}
	if err != nil {
		panic(err)
	}
	return own
}

// What a case asks of a Warlock: demon=Imp (the one that is out), gift=Voidwalker (the one that is gone), curse=NoCurse.
func choose(p *proto.Player, gear string) {
	spec := p.GetWarlock()
	if spec == nil {
		return
	}
	options := spec.Options.ClassOptions
	for _, choice := range strings.Split(gear, ",") {
		key, value, _ := strings.Cut(choice, "=")
		switch key {
		case "demon":
			options.Summon = proto.WarlockOptions_Summon(proto.WarlockOptions_Summon_value[value])
		case "gift":
			options.SacrificedDemon = proto.WarlockOptions_Summon(proto.WarlockOptions_Summon_value[value])
		case "curse":
			options.CurseOptions = proto.WarlockOptions_CurseOptions(proto.WarlockOptions_CurseOptions_value[value])
		}
	}
}

// The talents, the list of priorities and one of the outfits of a build, on this player.
func (c caster) dress(p *proto.Player, b build, gear string) {
	own := c.settings.GetPlayer()
	if c.files != "" {
		own = c.open(b.name)
		p.Spec = own.Spec
		choose(p, gear)
	}
	p.TalentsString, p.Rotation = own.GetTalentsString(), goproto.Clone(own.GetRotation()).(*proto.APLRotation) // way() hides lines of it
	if b.talents != "defaults" && b.talents != "" {
		p.TalentsString = talents(c.dir)[b.talents]
	}
	if b.apl != "defaults" && b.apl != "" {
		p.Rotation = core.GetAplRotation(c.dir+"/apls", b.apl).Rotation
	}
	if v := setting("RS_TALENTS"); v != "" {
		p.TalentsString = v
	}
	name, worn := b.pre, own.GetEquipment()
	if gear == "bis" {
		name = b.bis
	} else if slices.Contains(c.others, gear) {
		name = gear
	}
	if name != "defaults" {
		worn = core.GetGearSet(c.folder("gear_sets", name+".gear.json"), name).GearSet
	}
	p.Equipment = goproto.Clone(worn).(*proto.EquipmentSpec)
}

// Four lists of the Mage strike a single enemy, whatever their number. From three on, Flamestrike goes first when it lands on a ground that
// burns no more, as in MageCombat.lua. The next spell is chosen before the one on its way has landed: that one counts too.
func strike(p *proto.Player) {
	line := &proto.APLAction{}
	if err := protojson.Unmarshal([]byte(`{"castSpell":{"spellId":{"spellId":10216}},"condition":{"and":{"vals":[{"not":{"val":{"spellIsCasting":{"spellId":{"spellId":10216}}}}},
		{"cmp":{"op":"OpLe","lhs":{"dotRemainingTime":{"spellId":{"spellId":10216}}},"rhs":{"spellCastTime":{"spellId":{"spellId":10216}}}}}]}}}`), line); err != nil {
		panic(err)
	}
	p.Rotation.PriorityList = slices.Insert(p.Rotation.PriorityList, 0, &proto.APLListItem{Action: line})
}

// The drinks of the page, with what goes on the weapon of this build.
func (c caster) drinks(b build) *proto.ConsumesSpec {
	all := c.consumes
	if all == nil {
		all = c.settings.GetPlayer().GetConsumables()
	}
	all = goproto.Clone(all).(*proto.ConsumesSpec)
	if b.scroll != 0 {
		all.MhWeaponImbueId = b.scroll
	}
	return all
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
	Way                           string `json:",omitempty"` // what RS_WAYS changed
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
	for _, m := range regexp.MustCompile(`(?s)export const (\w+) = PresetUtils\.makePresetTalents\([^;]*?talentsString: '([\d-]+)'`).FindAllStringSubmatch(string(text), -1) {
		out[m[1]] = m[2]
	}
	return out
}

// The settings of the reference's page: reaction, end of a channel, distance, professions.
func player(c caster, name string, race proto.Race) *proto.Player {
	p := &proto.Player{Name: name, Class: c.class, Race: race, Consumables: &proto.ConsumesSpec{}, Buffs: &proto.IndividualBuffs{},
		ReactionTimeMs: 150, ReactionTimeMaxMs: 350, ChannelClipDelayMs: 100, ChannelClipDelayMaxMs: 250, DistanceFromTarget: 20,
		Profession1: proto.Profession_Engineering, Profession2: proto.Profession_Tailoring}
	if c.distance > 0 {
		p.DistanceFromTarget = c.distance
	}
	c.spec(p)
	return p
}

// A part of a way that changes the case: "solo", or its length, "300s".
func scene(part string) (string, float64, bool) {
	if part == "solo" {
		return part, 0, true
	}
	text, timed := strings.CutSuffix(part, "s")
	seconds, err := strconv.ParseFloat(text, 64)
	return "", seconds, timed && err == nil
}

// Other ranks of some talents ("eclipse=0,vengeance=2", by the names of the tree), the lines of the list that cast a spell left
// out ("-9835"), or another rank of a spell everywhere in the list ("9876>25298").
func (c caster) way(p *proto.Player, way string) {
	if way == "" {
		return
	}
	var trees []struct {
		Talents []struct{ FieldName string }
	}
	raw, err := os.ReadFile("ui/sim/talents/trees/" + strings.ToLower(strings.TrimPrefix(c.class.String(), "Class")) + ".json")
	if err == nil {
		err = json.Unmarshal(raw, &trees)
	}
	if err != nil {
		panic(err)
	}
	code := strings.Split(p.TalentsString+"--", "-")[:len(trees)]
	for _, change := range strings.Split(way, ",") {
		if change == "gift" {
			p.GetBalanceDruid().Options.ClassOptions.InnervateTarget = &proto.UnitReference{Type: proto.UnitReference_Player, Index: 1}
			continue
		}
		if change == "innervates" {
			p.Buffs.Innervates = 1
			continue
		}
		if change == "powerInfusions" {
			p.Buffs.PowerInfusions = 1
			continue
		}
		if _, _, ok := scene(change); ok {
			continue
		}
		if from, to, ok := strings.Cut(change, ">"); ok {
			list, err := protojson.Marshal(p.Rotation)
			if err != nil {
				panic(err)
			}
			spell := regexp.MustCompile(`("spellId": ?)` + from + `\b`)
			if !spell.Match(list) {
				panic("no line casts " + from)
			}
			other := &proto.APLRotation{}
			if err = protojson.Unmarshal(spell.ReplaceAll(list, []byte("${1}"+to)), other); err != nil {
				panic(err)
			}
			p.Rotation = other
			continue
		}
		if spell, cut := strings.CutPrefix(change, "-"); cut {
			hidden := 0
			for _, line := range p.Rotation.PriorityList {
				for _, id := range []*proto.ActionID{line.Action.GetCastSpell().GetSpellId(), line.Action.GetMultidot().GetSpellId(), line.Action.GetChannelSpell().GetSpellId()} {
					if id != nil && strconv.Itoa(int(id.GetSpellId())) == spell {
						line.Hide = true
						hidden++
					}
				}
			}
			if hidden == 0 {
				panic("no line casts " + spell)
			}
			continue
		}
		name, rank, _ := strings.Cut(change, "=")
		found := false
		for i, tree := range trees {
			for j, talent := range tree.Talents {
				if talent.FieldName == name {
					ranks := []byte(code[i] + strings.Repeat("0", len(tree.Talents)-len(code[i])))
					ranks[j], found = rank[0], true
					code[i] = string(ranks)
				}
			}
		}
		if !found {
			panic("no talent " + name)
		}
	}
	p.TalentsString = strings.Join(code, "-")
}

func fight(c caster, p *proto.Player, state string, duration, variation float64, count int) (*proto.Raid, *proto.Encounter) {
	rb, pb := &proto.RaidBuffs{}, &proto.PartyBuffs{}
	if c.own != nil {
		rb = c.own
	}
	// Curse of the Elements is on the target in every state, as for the other classes (tools/class_bench.go).
	debuffs := &proto.Debuffs{CurseOfRecklessness: true, GiftOfArthas: true, SunderArmor: true, CurseOfElements: true}
	if state != "solo" {
		rb = &proto.RaidBuffs{PrayerOfSpirit: true, ArcaneIntellect: true, MarkOfTheWild: true, PowerWordFortitude: true, MoonkinAura: true}
		pb = &proto.PartyBuffs{ManaSpringTotem: proto.TristateEffect_TristateEffectImproved, ManaTideTotems: 1, DarkInspiration: 5}
		p.Buffs.GreaterBlessingOfKings, p.Buffs.GreaterBlessingOfWisdom = true, 1
		debuffs.JudgementOfWisdom = true
	}
	raid := core.SinglePlayerRaidProto(p, pb, rb, debuffs)
	if c.company != nil && state != "solo" {
		c.company(c, p, raid)
	}
	if p.GetBalanceDruid().GetOptions().GetClassOptions().GetInnervateTarget() != nil {
		raid.TargetDummies = 1 // who receives it
	}
	enc := core.MakeSingleTargetEncounter(0)
	enc.Duration, enc.DurationVariation = duration, variation
	if v := number("RS_MOB"); v > 0 {
		enc.Targets[0].MobType = proto.MobType(v)
	}
	if v := number("RS_LEVEL"); v > 0 {
		enc.Targets[0].Level = int32(v)
	}
	for len(enc.Targets) < count {
		enc.Targets = append(enc.Targets, enc.Targets[0])
	}
	return raid, enc
}

// The changes of RS_SWAPS or RS_WAYS, by build: "frost 12=18820;fire 14=944/7942".
func changes(name string) map[string][]string {
	out := map[string][]string{}
	for _, v := range strings.Split(setting(name), ";") {
		if build, change, ok := strings.Cut(strings.TrimSpace(v), " "); ok {
			out[build] = append(out[build], change)
		}
	}
	return out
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
	c = c.read()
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
	swaps, ways := changes("RS_SWAPS"), changes("RS_WAYS")
	if len(swaps) > 0 {
		filename = "../../tests/" + name + "_gear_refs.json"
	}
	if len(ways) > 0 {
		filename = "../../tests/" + name + "_ways_refs.json"
	}
	edits, order := map[string][]string{}, []string{} // the changes of the page, and as they came
	for _, v := range strings.Split(setting("RS_EDITS"), ";;") {
		if name, rest, ok := strings.Cut(v, "|"); ok {
			edits[name] = strings.Split(rest, "|")
			order = append(order, name)
		}
	}
	if v := setting("RS_OUT"); v != "" {
		filename = v
	} else if len(edits) > 0 {
		panic("RS_EDITS needs RS_OUT")
	}
	who := c.player()
	usual := variant{"pre", or(setting("RS_STATE"), "raid"), 180, who, ""}
	var output []sample
	for i, b := range c.builds {
		if only := setting("RS_ONLY"); only != "" && only != b.name {
			continue
		}
		list := []variant{usual}
		switch {
		case len(edits) > 0:
			for _, name := range order {
				list = append(list, variant{name, usual.state, 180, who, ""})
			}
		case len(swaps) > 0 || len(ways) > 0:
			for _, gear := range swaps[b.name] {
				list = append(list, variant{gear, usual.state, 180, who, ""})
			}
			for _, way := range ways[b.name] {
				v := usual
				v.way = way
				for _, part := range strings.Split(way, ",") {
					state, seconds, _ := scene(part)
					v.state = or(state, v.state)
					if seconds > 0 {
						v.duration = seconds
					}
				}
				list = append(list, v)
			}
			if len(list) == 1 {
				continue
			}
		case !multi:
			list = append([]variant{{"pre", "solo", 180, who, ""}, usual, {"bis", "raid", 180, who, ""}, {"pre", "raid", 45, who, ""}, {"pre", "raid", 300, who, ""},
				{"weapon", "raid", 180, who, ""}, {"no_trinket", "raid", 180, who, ""}, {"no_chest", "raid", 180, who, ""}, {"no_ring", "raid", 180, who, ""},
				{"pre", "full", 180, who, ""}, {"bis", "full", 180, who, ""}}, c.more(c, i)...)
		}
		for _, v := range list {
			c := c
			if pairs := edits[v.gear]; pairs != nil {
				c = c.edit(pairs)
				v.race = c.settings.Player.Race
			}
			for _, count := range counts {
				p := player(c, b.name, v.race)
				c.dress(p, b, v.gear)
				c.way(p, v.way)
				if name == "mage" && b.apl != "frost" && count > 2 {
					strike(p)
				}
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
					p.Consumables = c.drinks(b)
				}
				raid, enc := fight(c, p, v.state, v.duration, variation, count)
				stats := core.ComputeStats(&proto.ComputeStatsRequest{Raid: raid, Encounter: enc}).RaidStats.Parties[0].Players[0]
				r := core.RunRaidSim(&proto.RaidSimRequest{Raid: raid, Encounter: enc, SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 12345}})
				if r.Error != nil {
					panic(r.Error)
				}
				one := r.RaidMetrics.Parties[0].Players[0]
				row := sample{Name: b.name, Talents: p.TalentsString, GearName: v.gear, Race: strings.TrimPrefix(v.race.String(), "Race"), Revision: strings.TrimSpace(string(hash)), Gear: p.Equipment,
					N: n, Duration: v.duration, State: v.state, DPS: one.Dps.Avg, SD: one.Dps.Stdev, Stats: stats.FinalStats.Stats, Pseudo: stats.FinalStats.PseudoStats, Sets: stats.Sets,
					Actions: map[string][7]float64{}, Mana: map[string]float64{}, Targets: count, Way: v.way}
				if v.state == "full" {
					row.Consumes = p.Consumables
				}
				average(one, &row)
				for _, pet := range one.Pets {
					average(pet, &row)
				}
				fmt.Printf("%s %s %s %g s %s x%d %s %.1f (%.1f)\n", b.name, v.gear, v.state, v.duration, row.Race, count, v.way, row.DPS, row.SD)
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
		if _, err := strconv.Atoi(slot); err != nil {
			continue // a choice of the class (choose)
		}
		id, enchant, enchanted := strings.Cut(piece, "/")
		index := whole(slot)
		if whole(id) == 0 {
			items[index] = &proto.ItemSpec{}
			continue
		}
		// A random suffix belongs to the piece that goes.
		items[index].Id, items[index].RandomSuffix = whole(id), 0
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
		if _, change, ok := strings.Cut(setting("RS_EDITS"), "|"); ok {
			c = c.edit(strings.Split(change, "|"))
		}
		race := c.player()
		if v, ok := proto.Race_value["Race"+setting("TRACE_RACE")]; ok {
			race = proto.Race(v)
		}
		p := player(c, name, race)
		c.dress(p, b, setting("TRACE_GEAR"))
		c.way(p, setting("TRACE_WAY"))
		change(p.Equipment.Items, setting("TRACE_GEAR"))
		state, duration := or(setting("TRACE_STATE"), "raid"), number("TRACE_DURATION")
		if duration == 0 {
			duration = 180
		}
		if state == "full" {
			p.Consumables = c.drinks(b)
		}
		raid, enc := fight(c, p, state, duration, 0, int(number("TRACE_TARGETS")))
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
	plain := proto.Race_RaceUndead // no racial bonus on a statistic
	if c.race != proto.Race_RaceUnknown {
		plain = c.races[0]
	}
	stats := func(gear *proto.EquipmentSpec, consumes *proto.ConsumesSpec, rb *proto.RaidBuffs, pb *proto.PartyBuffs, ib *proto.IndividualBuffs) *proto.UnitStats {
		p := player(c, name, plain)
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
