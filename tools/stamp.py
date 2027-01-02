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
  python3 tools/stamp.py --check    # read the served stamp and say whether it is HEAD
"""
import datetime
import subprocess
import sys
import urllib.request

PATH = "deploy.txt"
SITE = "https://artofwisdombook.github.io/deploy.txt"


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


def check():
    sha, _ = head()
    try:
        served = urllib.request.urlopen(SITE, timeout=20).read().decode("utf-8", "replace")
    except Exception as exc:                                    # noqa: BLE001 - any failure is "cannot tell"
        print("cannot read the served stamp: %s" % exc)
        return 2
    served_sha = ""
    for line in served.splitlines():
        if line.startswith("sha: "):
            served_sha = line[5:].strip()
    print("served: %s" % (served_sha[:12] or "no stamp"))
    print("local : %s" % sha[:12])
    if not served_sha:
        print("the served page has no stamp - it predates this file, so it predates every commit after it")
        return 1
    print("MATCH" if served_sha == sha else "DIFFERENT - the served build is not this commit")
    return 0 if served_sha == sha else 1


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else write())
