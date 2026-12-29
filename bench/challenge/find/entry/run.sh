#!/bin/sh
# The entry that is scored: sh run.sh SCANS LIST.csv. This one is the plain search, ../search.py, the one to beat. Python finds the modules of that folder.
exec python3 -m search "$@"
