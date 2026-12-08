"""Document Recipe Preview."""
import argparse
import json
import sys
from pathlib import Path



def run(data):
    """Execute a sequence of previews, activations, and scanning orders."""
    recipes, active = data["recipes"], data["active"]
    runs = []
    for event in data["events"]:
        (kind, request), = event.items()
        if kind == "order":
            selected = request.get("recipe", active)
        elif kind in ("preview", "activate"):
            selected = request
        else:
            raise ValueError(f"unknown operation: {kind}")
        if selected not in recipes:
            raise ValueError(f"unknown recipe: {selected}")
        if kind == "activate":
            active = selected
        else:
            runs.append({"kind": kind, "recipe": selected, "margin": recipes[selected]["margin"]})
    return {"active": active, "runs": runs}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
