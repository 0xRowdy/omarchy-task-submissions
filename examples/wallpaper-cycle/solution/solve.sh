#!/bin/bash
set -eu
cat > /app/helper.py <<'PY'
def next_background(paths, selected, linked):
    if not paths:
        return None
    current = selected or linked
    if current not in paths:
        return paths[0]
    return paths[(paths.index(current) + 1) % len(paths)]
PY
