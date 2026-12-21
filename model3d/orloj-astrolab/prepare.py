"""Resolve the simplified astrolabe's arbors and meshes from the Czech example."""
import json
from pathlib import Path
import sys

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from tools.periody import Solver


def parameters():
    doc = yaml.safe_load((ROOT / "examples/orloj-astrolab.yaml").read_text(encoding="utf-8"))
    train = Solver(doc)
    train.solve()
    if train.problems or set(train.seeds) != {"h-slunce"}:
        raise ValueError((train.seeds, train.problems))
    arbors, gears = {}, {}
    parts = {p["id"]: p for p in doc["stroj"]["prvky"]}
    roles = {"slunecni": "sun", "hvezdny": "zodiac", "mesicni": "moon"}
    for shaft in doc["stroj"]["hridele"]:
        name = shaft["id"]
        rate, known = train.relative(name)
        if not known:
            raise ValueError(name)
        # Blender and glTF use positive anticlockwise rotation as seen from the dial.
        arbors[name] = dict(xy=shaft["poloha"], rate=-float(rate))
        for key in shaft["nese"]:
            p = parts[key]
            if "zuby" in p:
                gears[key] = dict(arbor=name, teeth=p["zuby"], diameter=p["roztecny_prumer"])
    for link in doc["stroj"]["vazby"]:
        if link["typ"] != "zaber":
            continue
        a, b = link["z"], link["do"]
        role = roles.get(parts[b].get("role"), "phase")
        driver, wheel = gears[a], gears[b]
        if role != "phase":
            driver["pair"] = role
        wheel.update(pair=role, driver=a)
        ax, ay = arbors[driver["arbor"]]["xy"]
        bx, by = arbors[wheel["arbor"]]["xy"]
        if (ay != by or bx <= ax or abs(driver["diameter"] + wheel["diameter"] - 2*(bx-ax)) > 2e-6
                or abs(driver["diameter"]/driver["teeth"] - wheel["diameter"]/wheel["teeth"]) > 1e-6):
            raise ValueError(f"Incompatible pitch circles or centers for {a} and {b}")
    return dict(arbors=arbors, gears=gears)


if __name__ == "__main__":
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build/params.json").write_text(json.dumps(parameters(), indent=2))
