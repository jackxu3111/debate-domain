"""Local preferences and single-writer round coordination. Python 3.9+."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import time

LIMITS = {"quick": (2, 5), "standard": (5, 15), "deep": (8, 30)}
MODES = ("strict", "optimize", "explore")
DEFAULTS = dict(mode="ask", preset="standard", participants=3, judge="current",
                pro="auto", con="auto", engine="auto",
                judge_effort="ask", pro_effort="ask", con_effort="ask")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=path.parent,
                                     delete=False) as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
    try:
        os.replace(out.name, path)
    finally:
        Path(out.name).unlink(missing_ok=True)


def preferences(args):
    base = os.getenv("APPDATA" if os.name == "nt" else "XDG_CONFIG_HOME")
    path = (Path(base) if base else Path.home() / ".config") / "debate-domain/config.json"
    data = json.loads(path.read_text(encoding="utf8")) if path.exists() else {"version": 1, "profiles": {}}
    if data.get("version") != 1 or not isinstance(data.get("profiles"), dict):
        raise ValueError("unsupported config")
    profiles = data["profiles"]
    profile = {**DEFAULTS, **profiles.get(args.host, {})}
    if args.action == "setup":
        changes = {k: getattr(args, k) for k in DEFAULTS if getattr(args, k) is not None}
        for role in ("judge", "pro", "con"):
            if role in changes and changes[role] != profile[role]:
                changes.setdefault(role + "_effort", "ask")
        profile.update(changes)
        profiles[args.host] = profile
        save(path, data)
    return dict(path=str(path), configured=args.host in profiles, profile=profile)


def coordinate(args):
    root = args.directory
    path = root / "state.json"
    if args.action == "start":
        brief = args.brief.read_text(encoding="utf8").strip()
        if not brief:
            raise ValueError("empty brief")
        rounds, minutes = LIMITS[args.preset]
        root.mkdir(parents=True, exist_ok=False)
        (root / "brief.md").write_text(brief, encoding="utf8")
        state = dict(mode=args.mode, preset=args.preset, participants=args.participants,
                     round=1, max_rounds=rounds, deadline=time.time()+minutes*60,
                     status="running", completed=0)
    else:
        state = json.loads(path.read_text(encoding="utf8"))
    current = root / f"round-{state['round']:02d}"
    missing = [r for r in ("pro", "con") if not (current / (r+".md")).is_file()
               or not (current / (r+".md")).read_text(encoding="utf8").strip()]
    expired = time.time() >= state["deadline"]
    if args.action == "status":
        return dict(state, missing=missing, expired=expired)
    if args.action == "advance":
        if state["status"] != "running":
            raise ValueError("match already closed")
        if missing and not (expired or args.stop):
            raise ValueError("missing submissions: " + ", ".join(missing))
        if not missing:
            state["completed"] = state["round"]
        reason = args.stop
        if expired:
            reason = "deadline"
        elif not reason and state["round"] >= state["max_rounds"]:
            reason = "round limit"
        elif not reason and state["round"] >= 3 and not args.question:
            reason = "regular rounds complete"
        if reason:
            state.update(status="interrupted" if missing else "closed", reason=reason)
        else:
            state["round"] += 1
            state["question"] = args.question
    if state["status"] == "running":
        (root / f"round-{state['round']:02d}").mkdir()
    save(path, state)
    return state


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("show", "setup", "start", "status", "advance"):
        cmd = sub.add_parser(action)
        if action in ("show", "setup"):
            cmd.add_argument("host")
        else:
            cmd.add_argument("directory", type=Path)
        if action == "setup":
            for key in ("judge", "pro", "con"):
                cmd.add_argument("--"+key)
                cmd.add_argument("--"+key+"-effort")
            cmd.add_argument("--engine", choices=("auto", "native", "orca", "file", "manual"))
            cmd.add_argument("--mode", choices=MODES+("ask",))
        if action in ("setup", "start"):
            cmd.add_argument("--preset", choices=LIMITS, required=action == "start")
            cmd.add_argument("--participants", type=int, choices=(2, 3), required=action == "start")
        if action == "start":
            cmd.add_argument("--brief", type=Path, required=True)
            cmd.add_argument("--mode", choices=MODES, required=True)
        if action == "advance":
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--stop", type=str.strip)
            group.add_argument("--question", type=str.strip)
    args = parser.parse_args()
    try:
        result = preferences(args) if args.action in ("show", "setup") else coordinate(args)
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
