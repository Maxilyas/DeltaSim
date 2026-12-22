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
cp "$root/tools/effects_test.go" "$root/tools/reference_test.go" "$root/tools/trace_test.go" "$ref/forever/sim/rogue/"
(cd "$ref/forever" && go build -tags=with_db -o "$ref/bin/class_bench" "$root/tools/class_bench.go" \
  && go build -tags=with_db -o "$ref/bin/area_bench" "$root/tools/area_bench.go" \
  && go build -tags=with_db -o "$ref/bin/trace" "$root/tools/trace.go")

cat <<TXT
Reference $sha ready under .ref/forever.
  References, from .ref/forever:
    RS_TRIALS=1000 ../bin/class_bench                         -> tests/combat_refs.json
    RS_TRIALS=500 RS_PETS=1 ../bin/class_bench                -> tests/pet_refs.json
    RS_TRIALS=1000 RS_TARGETS=1,2,3,4,5,8 ../bin/class_bench  -> tests/multi_refs.json
    RS_TRIALS=1000 RS_VARIATION=5 ../bin/class_bench          -> tests/varied_refs.json
    RS_TRIALS=1000 ../bin/area_bench                          -> tests/area_refs.json
    RS_N=1000 RS_RAID=_raid go test -tags=with_db ./sim/rogue -run '^TestDeltaSimReference\$' -count=1
  One reference fight, line by line:
    ../bin/trace holy_shock holy_shock Spent Casting
    RS_TRACE=3 RS_TRACE_FILTER="Blade Flurry,22482" go test -tags=with_db ./sim/rogue -run '^TestDeltaSimTrace\$' -count=1 -v
  Lua side: python tests/detail.py holy_shock pre 180 1    python tests/check.py 1000 3 --detail
TXT
