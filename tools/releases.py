"""Generate the availability filter from the same WoWSims revision as the catalogue."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]


def release_data(constants, proto):
    match = re.search(r'^\s*export const CURRENT_PHASE\s*=\s*Phase\.Phase(\d+)\s*;', constants, re.M)
    enum = re.search(r'enum\s+ContentPhase\s*\{([^}]*)\}', proto)
    if not match or not enum:
        raise ValueError("Check the new WoWSims phase schema")
    current = int(match[1])
    fields = dict(re.findall(r'\bContentPhase(\d+|Unknown)\s*=\s*(\d+)\s*;', enum[1]))
    unknown = int(fields.pop("Unknown"))
    phases = {int(key): int(value) for key, value in fields.items()}
    if (current not in phases or unknown in phases or 0 in phases or
            any(key != value for key, value in phases.items())):
        raise ValueError("WoWSims content phases no longer match the phase selector")
    return current, unknown, sorted(phases)


def main():
    repo = root / ".ref/forever"
    revision = (root / "DeltaSim/Catalog.lua").read_text(encoding="utf8").split()[4]
    if not re.fullmatch('[a-f0-9]{40}', revision):
        raise ValueError("Missing WoWSims revision")

    def read_source(path):
        return subprocess.check_output(["git", "show", revision + ":" + path], cwd=repo, encoding="utf8")

    current, unknown, phases = release_data(read_source("ui/sim/constants/other.ts"), read_source("proto/ui.proto"))
    parts = ",".join(f"[{n}]=true" for n in phases)
    lua = (f"-- Generated from WoWSims Forever {revision} by tools/releases.py\n"
           f"DeltaSimSources.release={{current={current},unknown={unknown},phases={{{parts}}}}}\n")
    (root / "DeltaSim/Release.lua").write_text(lua, encoding="utf8", newline="\n")
    print("WoWSims current phase", current, "unknown marker", unknown)


if __name__ == "__main__":
    main()
