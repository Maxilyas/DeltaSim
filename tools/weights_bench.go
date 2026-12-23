// What a point of each statistic adds to a raid build of the reference, in its own simulator with its own list: the damage of
// one target for three minutes, with and without a good amount of it. For the casters whose page publishes no weights. Run from the
// WoWSims checkout with -tags=with_db.
//
//	../bin/weights_bench 3000 warlock aff_wrack sm_ruin demo_fire_brand demo_shadow_brand destro
//
// The builds are the files of ui/specs/<class>/dps/builds. Each number is against a point of spell damage, with its margin.
// docs/DEMONISTE.md keeps those of the Warlock, DeltaSim/Path.lua orders his level 60 lists with them.
package main

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"strconv"

	"github.com/wowsims/forever/sim/common"
	"github.com/wowsims/forever/sim/core"
	"github.com/wowsims/forever/sim/core/proto"
	"github.com/wowsims/forever/sim/warlock"
	"google.golang.org/protobuf/encoding/protojson"
)

var classes = map[string]func(){"warlock": warlock.RegisterWarlock}

// Enough of each to stand far above the luck of the fights, and under the 17% of hit that a boss asks for.
var rows = []struct {
	name string
	stat proto.Stat
	add  float64
}{{"", 0, 0}, {"sp", proto.Stat_StatSpellDamage, 80}, {"shadow", proto.Stat_StatShadowDamage, 80}, {"fire", proto.Stat_StatFireDamage, 80},
	{"int", proto.Stat_StatIntellect, 200}, {"spi", proto.Stat_StatSpirit, 200}, {"sta", proto.Stat_StatStamina, 200}, {"hr", proto.Stat_StatHitRating, 30},
	{"cr", proto.Stat_StatCritRating, 70}, {"haste", proto.Stat_StatHasteRating, 50}, {"mp5", proto.Stat_StatMP5, 50}, {"pierce", proto.Stat_StatSpellPiercing, 40}}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

func main() {
	if len(os.Args) < 4 || classes[os.Args[2]] == nil {
		panic("weights_bench <fights> <class> <build>...")
	}
	n, err := strconv.Atoi(os.Args[1])
	must(err)
	common.RegisterAllEffects()
	classes[os.Args[2]]()
	read := protojson.UnmarshalOptions{DiscardUnknown: true}
	for _, name := range os.Args[3:] {
		raw, err := os.ReadFile("ui/specs/" + os.Args[2] + "/dps/builds/" + name + ".build.json")
		must(err)
		var page struct{ RaidBuffs, PartyBuffs, Debuffs, Player json.RawMessage }
		must(json.Unmarshal(raw, &page))
		var base, one float64
		for _, row := range rows {
			p, rb, pb, db := &proto.Player{}, &proto.RaidBuffs{}, &proto.PartyBuffs{}, &proto.Debuffs{}
			must(read.Unmarshal(page.Player, p))
			must(read.Unmarshal(page.RaidBuffs, rb))
			must(read.Unmarshal(page.PartyBuffs, pb))
			must(read.Unmarshal(page.Debuffs, db))
			// The reaction and the end of a channel of the reference's page.
			p.ReactionTimeMs, p.ReactionTimeMaxMs, p.ChannelClipDelayMs, p.ChannelClipDelayMaxMs = 150, 350, 100, 250
			if row.add > 0 {
				more := make([]float64, len(proto.Stat_name))
				more[row.stat] = row.add
				p.BonusStats = &proto.UnitStats{Stats: more, ApiVersion: core.GetCurrentProtoVersion()}
			}
			enc := core.MakeSingleTargetEncounter(5)
			enc.Duration = 180
			res := core.RunRaidSim(&proto.RaidSimRequest{Raid: core.SinglePlayerRaidProto(p, pb, rb, db), Encounter: enc,
				SimOptions: &proto.SimOptions{Iterations: int32(n), RandomSeed: 101}})
			if res.Error != nil {
				panic(res.Error.Message)
			}
			dps := res.RaidMetrics.Dps
			if row.name == "" {
				base = dps.Avg
				fmt.Printf("%s: %.0f DPS", name, base)
				continue
			}
			gain, margin := (dps.Avg-base)/row.add, 2*math.Sqrt2*dps.Stdev/math.Sqrt(float64(n))/row.add
			if row.name == "sp" {
				one = gain
				fmt.Printf(", %.2f for a point of spell damage", one)
				continue
			}
			fmt.Printf(", %s %.2f±%.2f", row.name, gain/one, margin/one)
		}
		fmt.Println()
	}
}
