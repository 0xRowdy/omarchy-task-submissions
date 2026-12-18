#!/bin/bash
set -eu
cat > /app/helper.py <<'PY'
def current_font(output):
    return output.partition("\n")[0].partition(",")[0].strip()
PY
