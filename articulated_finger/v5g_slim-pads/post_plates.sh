#!/usr/bin/env bash
# Post-plate hook for articulated_finger/v5g_slim-pads (GRIP-9041), run by tools/build.sh from the repo root right after
# tools/plates.py (which makes one plate per PARTS.md material: PLA new parts, PETG kept v5d parts, TPU pads, and drops
# per-object settings). 1) the "finger" plate: all 9 rigid finger parts in PLA on one plate (user rule: PLA bodies, PETG
# pins; v5g has no printed pins); 2) the per-object slicer settings of the TPU pad plate (lattice pads = slicer gyroid,
# pillows 100 %): articulated_finger/tools/plate_settings_v5g.py, which re-slices and checks the keys in the project.
# Never run two plates.py / Bambu runs at once (shared stage folder).
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 tools/plates.py articulated_finger/v5g_slim-pads \
  --only GRIP-0204,GRIP-0272,GRIP-0273,GRIP-0274,GRIP-0275,GRIP-0326,GRIP-0327,GRIP-0328,GRIP-0329 --tag finger --material PLA
python3 articulated_finger/tools/plate_settings_v5g.py
