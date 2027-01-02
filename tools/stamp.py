# -*- coding: utf-8 -*-
"""Write deploy.txt: the one request that answers "is what a reader gets the thing I fixed".

THE TEST THIS REPLACES (2 Jan 2027). sw.js's `const V='aow-v2'` looks like a version and is a CACHE
NAME: it was set in 5f4336a on 1 January and 5f4336a is 249 commits behind the deployed main, so
mapping it to a commit reports "not live" on a site that deploys every time main moves. A false
negative from a test that looks sound is worse than no test.

THE STAMP IS THREE LINES AND NEEDS NO PARSING: the full sha, the commit subject, the build time in
UTC. Served as deploy.txt at the site root, so `curl https://<site>/deploy.txt` says which commit a
reader is getting. Nothing else goes in it - a stamp that needs parsing is a stamp nobody reads.

  python3 tools/stamp.py            # write deploy.txt for HEAD
  python3 tools/stamp.py --check    # read the served stamp; accepts any ancestor of HEAD and says how far behind
"""
import datetime
import os
import subprocess
import sys
import urllib.request

PATH = "deploy.txt"
URL = os.environ.get("STAMP_URL", "https://artofwisdombook.github.io/deploy.txt")


def head():
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    subject = subprocess.run(["git", "log", "-1", "--format=%s"], capture_output=True, text=True).stdout.strip()
    return sha, subject


def write():
    sha, subject = head()
    built = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("sha: %s\nsubject: %s\nbuilt: %s\n" % (sha, subject, built))
    print("wrote %s for %s" % (PATH, sha[:12]))
    return 0


def _sha(rev):
    return subprocess.run(["git", "rev-parse", rev], capture_output=True, text=True).stdout.strip()


def compare(served_sha, head_sha):
    """THE SERVED BUILD IS USUALLY BEHIND, AND THAT IS NOT A FAULT (Main, 2 Jan 2027, after the served
    stamp named 9ee98dd while main was five commits ahead). deploy.txt can only name a commit that
    exists when it runs, so it names the ship commit and the deploy lands behind whatever else has
    merged since. Accept any commit that is an ancestor of HEAD and say how far behind; fail loudly
    only when the served sha is not an ancestor at all - a wrong branch, a rolled-back deploy, or a
    stamp from another site. A check that cries wolf is the sw.js problem in a new costume."""
    if not served_sha:
        print("NO STAMP - the served page predates this file, so it predates every commit after it")
        return 1
    if served_sha == head_sha:
        print("MATCH (HEAD)")
        return 0
    known = subprocess.run(["git", "cat-file", "-e", served_sha], capture_output=True).returncode == 0
    if not known:
        print("CANNOT TELL - the served sha %s is not in this clone; fetch before believing anything" % served_sha[:12])
        return 2
    if subprocess.run(["git", "merge-base", "--is-ancestor", served_sha, head_sha],
                      capture_output=True).returncode == 0:
        behind = subprocess.run(["git", "rev-list", "--count", "%s..%s" % (served_sha, head_sha)],
                                capture_output=True, text=True).stdout.strip()
        print("MATCH (served build %s commit%s behind HEAD)" % (behind, "" if behind == "1" else "s"))
        return 0
    print("DIFFERENT - the served sha is not an ancestor of HEAD: wrong branch, rolled-back deploy, or a stamp from another site")
    return 1


def check():
    head_sha = _sha("HEAD")
    try:
        served = urllib.request.urlopen(URL, timeout=20).read().decode("utf-8", "replace")
    except Exception as exc:                                    # noqa: BLE001 - any failure is "cannot tell"
        print("cannot read the served stamp: %s" % exc)
        return 2
    served_sha = ""
    for line in served.splitlines():
        if line.startswith("sha: "):
            served_sha = line[5:].strip()
    print("served: %s" % (served_sha[:12] or "no stamp"))
    print("local : %s (HEAD)" % head_sha[:12])
    return compare(served_sha, head_sha)


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else write())
