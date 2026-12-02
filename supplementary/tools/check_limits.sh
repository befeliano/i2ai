#!/bin/sh
# Checks the hard limits: max lines per file and max 120 characters per line.
status=0
for spec in REPORT.md:250 TESTS.md:150 DECISIONS.md:100; do
  f=${spec%%:*}; max=${spec##*:}
  [ -f "$f" ] || { echo "-- $f missing"; continue; }
  n=$(awk 'END{print NR}' "$f")
  [ "$n" -le "$max" ] && echo "ok $f: $n/$max lines" || { echo "FAIL $f: $n/$max lines"; status=1; }
  long=$(awk 'length($0)>120{print NR": "length($0)}' "$f")
  [ -z "$long" ] || { echo "FAIL $f lines over 120 chars:"; echo "$long"; status=1; }
done
exit $status
