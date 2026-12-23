#!/usr/bin/env bash
# Post-plate hook for fit_coupons/v4_strength-coupons (GRIP-9039), run by tools/build.sh from the repo root right after
# tools/plates.py (which makes only the PETG plate and drops per-object settings). Re-makes the PLA plate and re-applies
# the per-object 6 wall loops to both shipped plates (fit_coupons/tools/mixed_plate_strength.py, which also re-slices,
# checks the G-code and rewrites docs/plates_slice.log). verify_strength_coupons.py fails if a shipped plate lacks them.
# Never run two plates.py / Bambu runs at once (shared stage folder).
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 tools/plates.py fit_coupons/v4_strength-coupons --only GRIP-0314,GRIP-0315,GRIP-0316,GRIP-0317 \
  --tag pla --material PLA
python3 fit_coupons/tools/mixed_plate_strength.py
