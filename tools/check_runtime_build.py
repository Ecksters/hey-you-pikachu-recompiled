"""Keep stale, statically recompiled game binaries out of release packages."""
import argparse
from hashlib import sha256
from pathlib import Path


def verify_graph(build):
    graph = (build / "build.ninja").read_text(encoding="utf-8").replace("\\", "/").lower()
    for forbidden in ("recompiledfuncs", "rsp/n_aspmain.cpp", "baserom.us.z64"):
        if forbidden in graph:
            raise SystemExit(f"Static game input in build graph: {forbidden}")
    for required in ("runtime_layout.inc", "src/main/audio_rsp.cpp", "liverecomp"):
        if required not in graph:
            raise SystemExit(f"Missing runtime build input: {required}")


def check(binary, record=False):
    verify_graph(binary.parent)
    stamp = binary.with_name(binary.name + ".runtime-sha256")
    digest = sha256(binary.read_bytes()).hexdigest()
    if record:
        stamp.write_text(digest, encoding="ascii")
    elif not stamp.is_file() or stamp.read_text(encoding="ascii") != digest:
        raise SystemExit("Missing or stale runtime build stamp. Rebuild the host before packaging.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--record", action="store_true", help="Called by CMake after linking")
    args = parser.parse_args()
    check(args.binary, args.record)
