"""Build address metadata from the symbol map. Never read instructions or a ROM."""
from pathlib import Path
import sys
import tomllib

sections = tomllib.loads(Path("syms/hyp.syms.toml").read_text())["section"]
rules = {}
for line in Path("syms/runtime.txt").read_text().splitlines():
    if line and not line.startswith("#"):
        action, name = line.split()
        if action not in ("host", "skip") or name in rules:
            raise ValueError(line)
        rules[name] = action

lines = ['extern "C" {']
for name, rule in rules.items():
    if rule == "host":
        lines.append(f"extern recomp_func_t {name}_recomp;")
lines.extend(["}", "constexpr Segment segments[] = {"])
for s in sections:
    lines.append("    {0x%Xu, 0x%Xu, 0x%Xu}," % (s["rom"], s["vram"], s["size"]))
lines.append("};")
lines.append("const Symbol symbols[] = {")
for index, s in enumerate(sections):
    for f in s["functions"]:
        target = f["name"]
        rule = rules.pop(target, None) if index == 0 else None
        if rule == "skip":
            continue
        if f["size"] % 4 or f["vram"] < s["vram"] or f["vram"] + f["size"] > s["vram"] + s["size"]:
            raise ValueError(target)
        handler = target + "_recomp" if rule else "nullptr"
        lines.append("    {%d, 0x%Xu, 0x%Xu, %s}," % (index, f["vram"], f["size"], handler))
if rules:
    raise ValueError(f"Unknown host symbols: {rules}")
lines.append("};")
Path(sys.argv[1]).write_text("\n".join(lines) + "\n")
