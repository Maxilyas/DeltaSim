#!/usr/bin/env bash
# Rebuilds the ignored .ref workspace used by the WoWSims comparison benches (Linux, macOS, WSL).
# Needs git, Go (any recent version: it fetches the toolchain WoWSims pins) and Python 3 with pip.
# Nothing here is loaded by the game; the addon is the DeltaSim folder alone.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
ref="$root/.ref"
sha="$(awk 'NR==1{print $5}' "$root/DeltaSim/Catalog.lua")"
case "$sha" in [0-9a-f]*) ;; *) echo "Unexpected revision in Catalog.lua: $sha" >&2; exit 1;; esac
mkdir -p "$ref/bin"
export GOPATH="$ref/gopath" GOCACHE="$ref/gobuild" PATH="$ref/gopath/bin:$PATH"

if [ ! -d "$ref/forever/.git" ]; then
  git clone https://github.com/wowsims/forever.git "$ref/forever"
fi
git -C "$ref/forever" fetch --quiet origin
git -C "$ref/forever" checkout --quiet --detach "$sha"

python3 -m pip install --quiet lupa grpcio-tools pillow
go install google.golang.org/protobuf/cmd/protoc-gen-go@v1.36.12
(cd "$ref/forever" && python3 -m grpc_tools.protoc -I./proto \
  --go_opt=Mgoogle/protobuf/descriptor.proto=google.golang.org/protobuf/types/descriptorpb \
  --go_out=./sim/core proto/*.proto)

# The Rogue references and traces run as Go tests inside the reference package.
cp "$root/tools/effects_test.go" "$root/tools/reference_test.go" "$root/tools/trace_test.go" "$root/tools/poison_test.go" "$ref/forever/sim/rogue/"
(cd "$ref/forever" && go build -tags=with_db -o "$ref/bin/class_bench" "$root/tools/class_bench.go" \
  && go build -tags=with_db -o "$ref/bin/caster_bench" "$root/tools/caster_bench.go" \
  && go build -tags=with_db -o "$ref/bin/warrior_bench" "$root/tools/warrior_bench.go" \
  && go build -tags=with_db -o "$ref/bin/enhancement_bench" "$root/tools/enhancement_bench.go" \
  && go build -tags=with_db -o "$ref/bin/rogue_bench" "$root/tools/rogue_bench.go" \
  && go build -tags=with_db -o "$ref/bin/cat_bench" "$root/tools/cat_bench.go" \
  && go build -tags=with_db -o "$ref/bin/tank_bench" "$root/tools/tank_bench.go" \
  && go build -tags=with_db -o "$ref/bin/heal_bench" "$root/tools/heal_bench.go" \
  && go build -tags=with_db -o "$ref/bin/area_bench" "$root/tools/area_bench.go" \
  && go build -tags=with_db -o "$ref/bin/weights_bench" "$root/tools/weights_bench.go" \
  && go build -tags=with_db -o "$ref/bin/any_bench" "$root/tools/any_bench.go" \
  && go build -tags=with_db -o "$ref/bin/trace" "$root/tools/trace.go")

cat <<TXT
Reference $sha ready under .ref/forever.
  References, from .ref/forever:
    RS_TRIALS=1000 ../bin/class_bench                         -> tests/combat_refs.json
    RS_TRIALS=500 RS_PETS=1 ../bin/class_bench                -> tests/pet_refs.json
    RS_TRIALS=1000 RS_TARGETS=1,2,3,4,5,8 ../bin/class_bench  -> tests/multi_refs.json
    RS_TRIALS=1000 RS_VARIATION=5 ../bin/class_bench          -> tests/varied_refs.json
    RS_TRIALS=4000 RS_READY=1 ../bin/class_bench              -> tests/ready_refs.json
    RS_TRIALS=5000 ../bin/warrior_bench                       -> tests/warrior_refs.json, with RS_TARGETS or RS_VARIATION
      as above (_multi, _varied), RS_HABITS=1 (_habits), RS_PIECES=1 (_pieces), RS_TALENTS=1 (_talents), RS_SETS=1 (warrior_sets)
    python3 tools/warrior_wear.py, from the root               -> tests/warrior_wear_refs.json, every piece one at a time
    RS_TRIALS=5000 ../bin/enhancement_bench                   -> tests/enhancement_refs.json (stored with 10000), with RS_TARGETS or RS_VARIATION
      as above (_multi, _varied), RS_KIND=gear, habits or talents (_gear, _habits, _talents)
    RS_KIND=sheets RS_IN=../../tests/enhancement_sheets.json ../bin/enhancement_bench   -> the same file: statistics alone
    python3 tools/enhancement_wear.py, from the root           -> tests/enhancement_wear_refs.json, every piece one at a time
    python3 tools/rogue_wear.py, from the root                 -> tests/rogue_wear_refs.json, the same for the Rogue
    python3 tools/cat_wear.py, from the root                   -> tests/cat_wear_refs.json, the same for the cat Druid
    RS_TRIALS=1000 ../bin/area_bench                          -> tests/area_refs.json
    RS_TRIALS=4000 ../bin/caster_bench mage                   -> tests/mage_refs.json (RS_VARIATION, RS_TARGETS and RS_SWAPS: the three others)
    RS_TRIALS=4000 ../bin/caster_bench shaman                 -> tests/shaman_refs.json, in the same way, RS_TRIALS=8000 with RS_SWAPS
    RS_TRIALS=4000 ../bin/caster_bench druid                  -> tests/druid_refs.json, with RS_WAYS too for talents and habits, one by one
    RS_TRIALS=4000 ../bin/cat_bench                           -> tests/cat_refs.json, with RS_TARGETS, RS_VARIATION, RS_HABITS or RS_TALENTS
    RS_TRIALS=5000 ../bin/tank_bench warrior                  -> tests/warrior_tank_refs.json, with RS_TARGETS or RS_VARIATION as above
      (_multi, _varied), RS_WAYS=1 for a talent, a habit or a people at a time (_ways). The same for paladin and bear.
      RS_OWN=1 RS_TRIALS=10000 ../bin/tank_bench bear for a boss that nobody else makes bleed (_own)
    python3 tools/tank_wear.py WARRIOR, from the root          -> tests/warrior_tank_wear_refs.json, one change of gear at a time
    python3 tests/heal_check.py cases .ref/heal.cases.json, from the root, then ../bin/heal_bench ../heal.cases.json ../../tests/heal_refs.json
      -> the healers, with the list of priorities that DeltaSim plays (HEAL_N fights a case, 3000)
    RS_TRIALS=10000 ../bin/caster_bench priest                -> tests/priest_refs.json, with RS_EDITS too (python tests/priest.py edits talents, or habits)
    RS_TRIALS=4000 ../bin/caster_bench warlock                -> tests/warlock_refs.json
    ../bin/weights_bench 3000 warlock aff_wrack sm_ruin demo_fire_brand demo_shadow_brand destro   -> the table of docs/DEMONISTE.md
    RS_N=1000 RS_RAID=_raid go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference\$' -count=1
    RS_N=4000 go test -tags=with_db ./sim/rogue -run '^TestDeltaSimPoisons\$' -count=1        -> tests/poison_refs.json
    python3 tests/any_check.py HUNTER 24, from the root       -> nothing is written: characters drawn by lot, both engines side by side
  One reference fight, line by line:
    ../bin/trace holy_shock holy_shock Spent Casting
    TRACE_SEED=3 ../bin/caster_bench mage trace frost Frostbolt
    RS_TRACE=1 RS_ONLY=arms RS_CASE="pre raid 180" ../bin/warrior_bench Execute Rend
    RS_TRACE=1 RS_CASE="pre solo 45" ../bin/enhancement_bench Stormstrike 17364
    RS_TRACE=1 RS_SEED=5 RS_ONE="hemo 14:19019" ../bin/rogue_bench Thunderfury 21992
    RS_TRACE=1 RS_ONLY=cat RS_CASE="page raid 180" ../bin/cat_bench Shred Rip
    RS_TRACE=1 RS_ONLY=balanced RS_CASE="page raid 180" ../bin/tank_bench warrior Block 23925
    RS_TRACE=3 RS_TRACE_FILTER="Blade Flurry,1230700" go test -tags=with_db ./sim/rogue -run '^TestDeltaSimTrace\$' -count=1 -v
    TRACE_SEED=3 ../bin/heal_bench ../heal.cases.json trace "holy 5 180" Renew
  Lua side: python tests/detail.py holy_shock pre 180 1    python tests/check.py 1000 3 --detail
    python tests/warrior_check.py refs 2000 --only=arms --case="pre raid 180" --detail
    python tests/tank_check.py WARRIOR refs 2000 --only=balanced --case="page raid 180" --detail
TXT
