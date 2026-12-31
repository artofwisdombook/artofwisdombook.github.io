#!/usr/bin/env python3
"""ship - gate the tree, then prove the bytes pushed are the bytes that passed.

The delivered-sha comparison used to live in build.py, where it asked whether the tree matched what a
lane delivered. That is the wrong question in the wrong place: it forbids repairing a live file, and it
let a lane gate a tree it was not going to ship and restore its edit afterwards - a pass on the wrong
tree. What must hold is that what ships is what was gated, and that is only knowable at the ship step.

So: build (the gate) with the version, take a manifest of the sha256 of every file that goes out, commit
and push those bytes, then read them back out of HEAD and compare. A mismatch stops and says which file.

  python3 tools/ship.py --version aow-app-v623 --message "what this ship does"
  python3 tools/ship.py --version aow-app-v623 --message "..." --dry-run
"""
import argparse, hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIP_PATHS = ("app/content", "app/sw.js", "app/index.html", "out/content")
REMOTE = "git@github.com:artofwisdombook/artofwisdombook.github.io.git"


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def out_files():
    files = []
    for rel in SHIP_PATHS:
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full):
            files.append(rel)
        elif os.path.isdir(full):
            for b in sorted(os.listdir(full)):
                if b.endswith((".json", ".js", ".html", ".webmanifest", ".png")):
                    files.append(os.path.join(rel, b))
    return files


def git(*args, check=True):
    return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True, text=True, check=check)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--message", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    print("== gate ==")
    gate = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--version", a.version],
                          cwd=ROOT, capture_output=True, text=True)
    sys.stdout.write(gate.stdout[-4000:])
    if gate.returncode != 0:
        # build.py stops after a passing gate when sw.js already carries the version - a re-run of the same
        # version, which is not a gate failure. Anything else is.
        sw = open(os.path.join(ROOT, "app", "sw.js")).read()
        if "no version constant to bump" in gate.stdout and a.version in sw:
            print("note: sw.js already carries %s and the gate passed above - continuing" % a.version)
        else:
            print("ship stopped: the gate did not pass; nothing was committed or pushed")
            return 1

    manifest = {rel: sha256(os.path.join(ROOT, rel)) for rel in out_files()}
    print("== manifest: %d file(s) ==" % len(manifest))
    with open(os.path.join(ROOT, "tools", "ship_manifest.json"), "w") as fh:
        json.dump({"version": a.version, "files": manifest}, fh, indent=1, sort_keys=True)
    changed = [ln[3:] for ln in git("status", "--porcelain").stdout.splitlines() if ln.strip()]
    # A gate that reads the working tree while the commit carries only SHIP_PATHS can pass on bytes nobody
    # ships: on 31 Dec three re-keyed tools baselines were applied, read by the gate, and left behind by the
    # commit. Anything outside the shipped paths has to be committed by hand before a ship, or the green
    # number belongs to a tree that does not exist in HEAD.
    stray = [p for p in changed
             if p != "tools/ship_manifest.json"
             and not any(p == s or p.startswith(s + "/") for s in SHIP_PATHS)]
    if stray:
        print("ship stopped: %d file(s) changed outside the shipped paths and left uncommitted - the gate "
              "read them but this commit would not carry them:" % len(stray))
        for p in stray[:12]:
            print("  " + p)
        if len(stray) > 12:
            print("  ... and %d more" % (len(stray) - 12))
        print("commit them yourself, or revert them, then ship again")
        return 1

    if a.dry_run:
        print("dry run: nothing committed or pushed")
        return 0

    add = [p for p in changed if any(p == s or p.startswith(s + "/") for s in SHIP_PATHS)]
    if "tools/ship_manifest.json" in changed:
        add.append("tools/ship_manifest.json")
    if not add:
        print("ship stopped: nothing under %s changed" % (", ".join(SHIP_PATHS),))
        return 1
    git("add", *add)
    git("commit", "-m", a.message)
    env = dict(os.environ, GIT_SSH_COMMAND="ssh -i %s/.ssh/aow_deploy -o StrictHostKeyChecking=no "
                                          "-o IdentitiesOnly=yes" % os.environ.get("HOME", ""))
    subprocess.run(["git", "push", REMOTE, "main"], cwd=ROOT, env=env, check=True)

    bad = []
    for rel, want in manifest.items():
        got = hashlib.sha256(subprocess.run(["git", "show", "HEAD:" + rel], cwd=ROOT,
                                            capture_output=True).stdout).hexdigest()
        if got != want:
            bad.append("%s: pushed %s != gated %s" % (rel, got[:12], want[:12]))
    if bad:
        for b in bad:
            print("  " + b)
        print("ship FAILED: what was pushed is not what passed the gate")
        return 1
    head = git("rev-parse", "--short", "HEAD").stdout.strip()
    print("ship ok: %d file(s) verified byte for byte against the gate, HEAD %s, %s" % (len(manifest), head, a.version))
    return 0


if __name__ == "__main__":
    sys.exit(main())
