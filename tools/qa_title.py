#!/usr/bin/env python3
"""qa_title - prove one year file's decan titles before you deliver it.

A thin wrapper over tools/titlefold.py so the gate and a lane run the same instrument.

    python3 tools/qa_title.py app/content/ar_m14.json
    python3 tools/qa_title.py --all --count
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import titlefold

if __name__ == "__main__":
    sys.exit(titlefold.main(sys.argv))
