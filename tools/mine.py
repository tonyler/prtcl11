"""Ποσοστά: σε πόσες υποθέσεις κάθε αδικήματος υπάρχει κάθε είδος εγγράφου, με και χωρίς σύλληψη.

    python3 -I tools/mine.py            # τα βασικά αδικήματα
    python3 -I tools/mine.py ΟΠΛΟΚΑΤΟΧΗ  # οποιονδήποτε φάκελο του αρχείου
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archeio import ADIKIMATA, cases, eidos, label, norm  # noqa: E402


def report(folder):
    groups = {"με σύλληψη": [], "χωρίς σύλληψη": []}
    unknown = collections.Counter()
    for _, docs in cases(folder):
        types = set()
        for d in docs:
            k = eidos(d)
            if k:
                types.add(k)
            else:
                unknown[norm(d)] += 1
        groups["με σύλληψη" if "syllipsi" in types else "χωρίς σύλληψη"].append(types)
    print(f"\n=== {folder}: {sum(map(len, groups.values()))} υποθέσεις")
    for g, sets in groups.items():
        if not sets:
            continue
        print(f"  -- {g}: {len(sets)}")
        for k, v in collections.Counter(t for s in sets for t in s).most_common():
            print(f"     {100 * v // len(sets):3d}%  {label(k)}")
    print("  -- χωρίς είδος:", ", ".join(f"{k} ({v})" for k, v in unknown.most_common(12)))


if __name__ == "__main__":
    for f in sys.argv[1:] or [x for v in ADIKIMATA.values() for x in v]:
        report(f)
