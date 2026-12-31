#!/usr/bin/env bash
# Post-plate hook for strandbeest_gripper/concepts/v10_tpu-pads (GRIP-9042), run by tools/build.sh from the repo root
# right after tools/plates.py (one PETG plate: the 2 jaws; one TPU 90A plate: the 6 pads). tools/plates.py drops
# per-object slicer settings, so this re-makes the TPU plate with them: lattice pads GRIP-0344 = slicer gyroid 15 %
# (as coupon GRIP-0251), ribs / dimples pads 100 % (solid as modelled), and checks the keys in the project
# (strandbeest_gripper/tools/plate_settings_v10.py). Never run two plates.py / Bambu runs at once (shared stage folder).
set -euo pipefail
cd "$(dirname "$0")/../../.."
python3 strandbeest_gripper/tools/plate_settings_v10.py
