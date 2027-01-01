"""Fetch the Android-only driver and the matching loader sources into the build tree."""
import argparse
import shutil
from pathlib import Path
from zipfile import ZipFile

from prepare_voice import fetch

TOOLS = "8fae8ce254dfc1344527e05301e43f37dea2df80"
NS = "aa3975893d83ef1bc84c321ec60c65fbf1287887"
TURNIP = ("https://github.com/K11MCH1/AdrenoToolsDrivers/releases/download/"
          "v26.0.0-rc07/Turnip_v26.0.0_R7.zip")


def source(cache, repo, rev, sha, dest):
    archive = fetch(cache, f"https://codeload.github.com/bylaws/{repo}/zip/{rev}", sha)
    with ZipFile(archive) as data:
        for name in data.namelist():
            if name.endswith("/"):
                continue
            path = dest / Path(name).relative_to(f"{repo}-{rev}")
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists() or path.read_bytes() != data.read(name):
                path.write_bytes(data.read(name))


def prepare(out):
    cache = out / "downloads"
    cache.mkdir(parents=True, exist_ok=True)
    tools = out / "adrenotools"
    source(cache, "libadrenotools", TOOLS,
           "8c03f2a5f562fb5d61ac52d85b72e58742e464d7ea05235dae58d95550767193", tools)
    source(cache, "liblinkernsbypass", NS,
           "f3b08297d2ad89967e6043dfcc5ed00f2472f8e64ccb21db163e89871fc75237",
           tools / "lib/linkernsbypass")
    archive = fetch(cache, TURNIP, "e6e10ef71c31b6117ba5163f48a873b7d32e66a687e8c2d06c407cc740d97387")
    with ZipFile(archive) as driver:
        (out / "libturnip.so").write_bytes(driver.read("vulkan.ad07xx.so"))
    shutil.copyfile(tools / "LICENSE", out / "LICENSE-adrenotools.txt")
    shutil.copyfile(tools / "lib/linkernsbypass/LICENSE", out / "LICENSE-linkernsbypass.txt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    prepare(parser.parse_args().out)
