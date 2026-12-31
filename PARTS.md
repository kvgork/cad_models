# Part-number register

Scheme: `<PROJ>-<NNNN>`. Parts take 0001–8999 and assemblies 9000–9999. A number is never reused or renumbered. Change that breaks fit or function with the old part → new number. Change that keeps fit → next revision.

Codes: `SO101` (SO-101 arm accessories), `JTNK` (JeTank), `GRIP` (gripper R&D), `STOR` (workshop storage), `DESK` (desk gadgets: desk display), `PHON` (phone holders, 2026-12-25), `LIB` (vendor/library parts, read-only).

Names: every part also has a short lower-case **name** (`a-z 0-9 -`). File and component names are `<PN>_<name>`, for example `GRIP-0015_link-j-hub.json`; exports are `<PN>_<name>_<REV>.<ext>`. This table is the single source of truth: the generators read the Name column.

Revisions: unreleased print iterations are `X1`, `X2`, … (X2 of GRIP-0013…0018, 0023, 0024, 0029…0032, 0034 = X1 + debossed label, used in v5; earlier versions keep X1) (property `revision`, export name, embossed where room). Release = letter `A`, `B`, … (skip I O Q S X Z) + git tag `<PN>/<REV>`.

| PN | Name | Rev | Description | Folder | Material / process |
|---|---|---|---|---|---|
| GRIP-0001 | baseplate | X1 | BASEPLATE, GRIPPER TESTER | gripper_tester | PLA/PETG, FDM |
| GRIP-0002 | gripper-adapter | X1 | ADAPTER, GRIPPER, DOVETAIL | gripper_tester, gripper_tester/v2_fe-urt2 | PETG, FDM |
| GRIP-0003 | frame | X1 | FRAME, FINGER, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG/ASA, FDM |
| GRIP-0004 | crank | X1 | CRANK, FINGER, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0005 | link-j | X1 | LINK, J, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0006 | link-k | X1 | LINK, K, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0007 | link-c | X1 | LINK, C, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0008 | link-f | X1 | LINK, F, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0009 | triangle-bde | X1 | TRIANGLE, BDE, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0010 | triangle-ghi-fingertip | X1 | TRIANGLE, GHI, FINGERTIP, STRANDBEEST | strandbeest_gripper/v1_single-finger | PETG, FDM |
| GRIP-0011 | frame-dual | X1 | FRAME, DUAL FINGER, STRANDBEEST | strandbeest_gripper/v2_dual-finger | PETG/ASA, FDM |
| GRIP-0012 | gear-crank-servo | X1 | GEAR, CRANK, SERVO SIDE, Z20 M1 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0013 | gear-crank-idle | X2 | GEAR, CRANK, IDLE SIDE, Z20 M1 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0014 | gear-idler-z33 | X2 | GEAR, IDLER, Z33 M1 (qty 2) | strandbeest_gripper/v2_dual-finger, strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0015 | link-j-hub | X2 | LINK, J, HUB, STRANDBEEST V2 (qty 2) | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0016 | link-k | X2 | LINK, K, STRANDBEEST V2 (qty 2) | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0017 | link-c | X2 | LINK, C, STRANDBEEST V2 (qty 2) | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0018 | link-f-hub | X2 | LINK, F, HUB, STRANDBEEST V2 (qty 2) | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0019 | triangle-bde-finger1 | X1 | TRIANGLE, BDE, FINGER 1, STRANDBEEST V2 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0020 | triangle-ghi-pad-finger1 | X1 | TRIANGLE, GHI, PAD, FINGER 1, STRANDBEEST V2 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0021 | triangle-bde-finger2 | X1 | TRIANGLE, BDE, FINGER 2 (MIRROR), STRANDBEEST V2 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0022 | triangle-ghi-pad-finger2 | X1 | TRIANGLE, GHI, PAD, FINGER 2 (MIRROR), STRANDBEEST V2 | strandbeest_gripper/v2_dual-finger | PETG, FDM |
| GRIP-0023 | triangle-ghi-hub-finger1 | X2 | TRIANGLE, GHI, F HUB, FINGER 1, STRANDBEEST V3 (v3a/v3b; qty 1 in v3a, 2 in v3b) | strandbeest_gripper/v3a_pivot-jaws, v3b_twin-legs | PETG, FDM |
| GRIP-0024 | triangle-ghi-hub-finger2 | X2 | TRIANGLE, GHI, F HUB, FINGER 2 (MIRROR), STRANDBEEST V3 | strandbeest_gripper/v3a_pivot-jaws, v3b_twin-legs | PETG, FDM |
| GRIP-0025 | jaw-pivot | X1 | JAW, PIVOT, 25 MM, STRANDBEEST V3A (qty 2) | strandbeest_gripper/v3a_pivot-jaws | PETG, FDM |
| GRIP-0026 | triangle-ghi-nose-finger1 | X1 | TRIANGLE, GHI, PAD + NOSE, FINGER 1, STRANDBEEST V3C | strandbeest_gripper/v3c_rigid-nose | PETG, FDM |
| GRIP-0027 | triangle-ghi-nose-finger2 | X1 | TRIANGLE, GHI, PAD + NOSE, FINGER 2 (MIRROR), STRANDBEEST V3C | strandbeest_gripper/v3c_rigid-nose | PETG, FDM |
| GRIP-0028 | frame-twin | X1 | FRAME, TWIN LEG, STRANDBEEST V3B | strandbeest_gripper/v3b_twin-legs | PETG/ASA, FDM |
| GRIP-0029 | gear-crank-twin-finger1 | X2 | GEAR, CRANK, TWIN LEG, FINGER 1, Z20 M1 | strandbeest_gripper/v3b_twin-legs | PETG, FDM |
| GRIP-0030 | gear-idler-z60 | X2 | GEAR, IDLER, Z60 M1 (qty 2) | strandbeest_gripper/v3b_twin-legs | PETG, FDM |
| GRIP-0031 | jaw-twin | X2 | JAW, TWIN LEG, 91 MM, STRANDBEEST V3B (qty 2) | strandbeest_gripper/v3b_twin-legs | PETG, FDM |
| GRIP-0032 | gear-crank-twin-finger2 | X2 | GEAR, CRANK, TWIN LEG, FINGER 2, Z20 M1 | strandbeest_gripper/v3b_twin-legs | PETG, FDM |
| GRIP-0033 | frame-hand | X1 | FRAME, DUAL FINGER, HAND DRIVE, STRANDBEEST V4 | strandbeest_gripper/v4_thumb-wheel | PETG, FDM |
| GRIP-0034 | gear-crank-axle | X2 | GEAR, CRANK, ON AXLE, Z20 M1 (replaces the horn-mounted GRIP-0012) | strandbeest_gripper/v4_thumb-wheel | PETG, FDM |
| GRIP-0035 | thumb-wheel | X1 | WHEEL, THUMB, KNURLED D50, GEAR Z40 M1 | strandbeest_gripper/v4_thumb-wheel | PETG, FDM |
| GRIP-0036 | pin-j3 | X1 | PIN, PRINTED, D3, SHANK 8.5, J3 | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0037 | pin-j4 | X1 | PIN, PRINTED, D3, SHANK 15.5, J4 | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0038 | pin-j2-j5 | X1 | PIN, PRINTED, D3, SHANK 19, J2 + J5 | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0039 | pin-crank-axle | X1 | PIN, PRINTED, D3, SHANK 21.5, CRANK AXLE | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0040 | pin-gear-axle | X1 | PIN, PRINTED, D3, SHANK 23.5, IDLER + WHEEL AXLE | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0041 | pin-jaw | X1 | PIN, PRINTED, D3, SHANK 25, JAW PIVOT | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0042 | pin-g | X1 | PIN, PRINTED, D3, SHANK 38, G | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0043 | pin-j1-shoulder | X1 | PIN, PRINTED, SHOULDER D4 X 24.5, PRESS TIP, J1 | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0044 | cap-pin | X1 | CAP, PRESS-ON, FOR D3 PRINTED PIN | strandbeest_gripper/v4a_printed-pins | PETG, FDM |
| GRIP-0045 | snap-pin-j3 | X1 | PIN, SNAP, PRINTED, D3, SHANK 6.7, J3 | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0046 | snap-pin-j4 | X1 | PIN, SNAP, PRINTED, D3, SHANK 13.7, J4 | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0047 | snap-pin-j2-j5 | X1 | PIN, SNAP, PRINTED, D3, SHANK 17.2, J2 + J5 | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0048 | snap-pin-crank-axle | X1 | PIN, SNAP, PRINTED, D3, SHANK 19.7, CRANK AXLE | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0049 | snap-pin-gear-axle | X1 | PIN, SNAP, PRINTED, D3, SHANK 21.4, IDLER + WHEEL AXLE | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0050 | snap-pin-jaw | X1 | PIN, SNAP, PRINTED, D3, SHANK 23.2, JAW PIVOT | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0051 | snap-pin-g | X1 | PIN, SNAP, PRINTED, D3, SHANK 35.9, G | strandbeest_gripper/v4b_snap-pins | PETG, FDM |
| GRIP-0052 | base-plate | X1 | BASE, FINRAY GRIPPER, RAIL + SCREW WALL + PINION POST | finray_tests/v1_parallel | PETG, FDM |
| GRIP-0053 | carriage-a | X1 | CARRIAGE, JAW A, NUT TRAP + RACK, FINRAY GRIPPER | finray_tests/v1_parallel | PETG, FDM |
| GRIP-0054 | carriage-b | X1 | CARRIAGE, JAW B, RACK + ARM, FINRAY GRIPPER | finray_tests/v1_parallel | PETG, FDM |
| GRIP-0055 | pinion-z18 | X1 | GEAR, PINION, Z18 M1, FINRAY GRIPPER | finray_tests/v1_parallel | PETG, FDM |
| GRIP-0056 | knob | X1 | KNOB, THUMB, D32, M6 HEX HEAD | finray_tests/v1_parallel | PETG, FDM |
| GRIP-0057 | finray-a-baseline | X1 | FINGER, FIN RAY, A BASELINE, 6 RIBS 0 DEG | finray_tests/v1_parallel | TPU 90A, FDM |
| GRIP-0058 | finray-b-wrap | X1 | FINGER, FIN RAY, B WRAP, 5 RIBS +15 DEG THIN | finray_tests/v1_parallel | TPU 90A, FDM |
| GRIP-0059 | finray-c-stiff | X1 | FINGER, FIN RAY, C STIFF, 7 RIBS -15 DEG THICK | finray_tests/v1_parallel | TPU 90A, FDM |
| GRIP-0060 | frame-twin-hand | X1 | FRAME, TWIN LEG, HAND DRIVE, STRANDBEEST V5 | strandbeest_gripper/v5_parallel-jaws | PETG, FDM |
| GRIP-0061 | snap-pin-idler-z60 | X1 | PIN, SNAP, PRINTED, D3, SHANK 20.2, Z60 IDLER AXLE | strandbeest_gripper/v5_parallel-jaws | PETG, FDM |
| GRIP-0062 | frame-mirror-legs | X1 | FRAME, MIRRORED TWIN LEGS, HAND DRIVE, STRANDBEEST V6 | strandbeest_gripper/v6_mirror-legs | PETG, FDM |
| GRIP-0063 | gear-crank-mirror-finger1 | X1 | GEAR, CRANK, MIRRORED LEG B, FINGER 1, Z20 M1 | strandbeest_gripper/v6_mirror-legs | PETG, FDM |
| GRIP-0064 | gear-crank-mirror-finger2 | X1 | GEAR, CRANK, MIRRORED LEG B, FINGER 2, Z20 M1 | strandbeest_gripper/v6_mirror-legs | PETG, FDM |
| GRIP-0065 | gear-idler-leg-b | X1 | GEAR, IDLER, LEG B DRIVE, 4.3 THICK, M1 | strandbeest_gripper/v6_mirror-legs, strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0066 | jaw-long-slot | X1 | JAW, LONG SLOT, MIRRORED TWIN LEGS, STRANDBEEST V6 | strandbeest_gripper/v6_mirror-legs, strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0067 | finray-a-plus15 | X1 | FINGER, FIN RAY, A ANGLE-ONLY, 6 RIBS +15 DEG | finray_tests/v1_parallel | TPU 90A, FDM |
| GRIP-0068 | finray-a-minus15 | X1 | FINGER, FIN RAY, A ANGLE-ONLY, 6 RIBS -15 DEG | finray_tests/v1_parallel | TPU 90A, FDM |
| GRIP-0069 | baseplate-fe-urt2 | X2 | BASEPLATE, GRIPPER TESTER, FE-URT-2 | gripper_tester/v2_fe-urt2 | PETG, FDM |
| GRIP-0070 | frame-sandwich | X2 | FRAME, SANDWICH, 8 PILLARS, HAND DRIVE, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0071 | top-plate | X1 | PLATE, TOP, CRANK ARM + G + HUB BEARINGS, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0072 | arm-crank-top | X1 | ARM, CRANK, TOP, J1 PRESS HOLE, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0073 | knob-thumb-hex | X1 | KNOB, THUMB, KNURLED D50, HEX SOCKET, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0074 | gear-wheel-hub | X1 | GEAR, THUMB WHEEL, Z40 M1, HUB + HEX KEY THROUGH TOP PLATE | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0075 | pin-j1-shoulder-double-press | X1 | PIN, PRINTED, SHOULDER D4, PRESS TIPS BOTH ENDS, 2 FLATS, J1 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0076 | gear-crank-a1-sandwich | X1 | GEAR, CRANK, A1, Z20 M1, SHORT J1 HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0077 | gear-crank-a2-sandwich | X1 | GEAR, CRANK, A2, Z20 M1, SHORT J1 HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0078 | gear-crank-b1-sandwich | X1 | GEAR, CRANK, B1, MIRRORED LEG B, Z20 M1, SHORT J1 HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0079 | gear-crank-b2-sandwich | X1 | GEAR, CRANK, B2, MIRRORED LEG B, Z20 M1, SHORT J1 HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0080 | link-j-v7 | X1 | LINK, J, HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0081 | link-k-v7 | X1 | LINK, K, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0082 | link-c-v7 | X1 | LINK, C, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0083 | link-f-hub-v7 | X1 | LINK, F, HUB, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0084 | triangle-bde-finger1-v7 | X1 | TRIANGLE, BDE, FINGER 1, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0085 | triangle-bde-finger2-v7 | X1 | TRIANGLE, BDE, FINGER 2 (MIRROR), STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0086 | triangle-ghi-hub-finger1-v7 | X1 | TRIANGLE, GHI, F HUB, FINGER 1, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0087 | triangle-ghi-hub-finger2-v7 | X1 | TRIANGLE, GHI, F HUB, FINGER 2 (MIRROR), STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0088 | snap-pin-2f-crank-axle | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 6.0, CRANK AXLE | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0089 | snap-pin-2f-idler-z20 | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 6.5, Z20 IDLER AXLE | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0090 | snap-pin-2f-j2-j3 | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 6.7, J2 + J3 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0091 | snap-pin-2f-z33-arm | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 7.7, Z33 IDLER + CRANK ARM | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0092 | snap-pin-2f-j4 | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 10.2, J4 | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0093 | snap-pin-2f-g-top | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 11.2, G UPPER (C) | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0094 | snap-pin-2f-j5-g-low | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 13.7, J5 + G LOWER (BDE) | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0095 | snap-pin-2f-jaw | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 15.2, JAW | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0096 | snap-pin-2f-pillar | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 39.2, PILLAR + TOP PLATE | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0097 | snap-pin-2f-wheel | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 47.7, THUMB WHEEL AXLE | strandbeest_gripper/v7_sandwich | PETG, FDM |
| GRIP-0098 | split-jaw-a-w30 | X1 | JAW, SPLIT ARTIFACT, A FIXED END, BLOCK W30 | grasp_validation | PETG, FDM |
| GRIP-0099 | split-jaw-b-w30 | X1 | JAW, SPLIT ARTIFACT, B LOAD END, BLOCK W30 | grasp_validation | PETG, FDM |
| GRIP-0100 | split-jaw-a-d30 | X1 | JAW, SPLIT ARTIFACT, A FIXED END, CYLINDER D30 | grasp_validation | PETG, FDM |
| GRIP-0101 | split-jaw-b-d30 | X1 | JAW, SPLIT ARTIFACT, B LOAD END, CYLINDER D30 | grasp_validation | PETG, FDM |
| GRIP-0102 | cal-cradle-v | X1 | CRADLE, V, CALIBRATION, SPLIT ARTIFACT D30 | grasp_validation | PETG, FDM |
| GRIP-0103 | cal-platform | X1 | PLATFORM, MASS, CALIBRATION, SPLIT ARTIFACT | grasp_validation | PETG, FDM |
| GRIP-0104 | dovetail-receptacle-2020 | X1 | RECEPTACLE, DOVETAIL, GRIPPER MOUNT, 2020 / TABLE (DR-1A) | grasp_validation | PETG, FDM |
| GRIP-0105 | hub-box | X1 | BOX, SENSOR HUB, ESP32 + 4 HX711 + INA219 | grasp_validation | PETG, FDM |
| GRIP-0106 | hub-lid | X1 | LID, SENSOR HUB | grasp_validation | PETG, FDM |
| GRIP-0107 | frame-four-bar | X1 | FRAME, FOUR-BAR, 4 Q COLUMNS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0108 | top-plate-four-bar | X1 | PLATE, TOP, CRANK + ROCKER BEARINGS, SLOT WINDOW, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0109 | knob-double-d | X1 | KNOB, THUMB, KNURLED D40, DOUBLE-D BORE, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0110 | gear-crank-a1-eccentric | X1 | GEAR, CRANK, A1, Z46 M1, ECCENTRIC BOSS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0111 | gear-crank-b1-eccentric | X1 | GEAR, CRANK, B1, Z46 M1, ECCENTRIC BOSS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0112 | gear-crank-a2-eccentric | X1 | GEAR, CRANK, A2, Z46 M1, ECCENTRIC BOSS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0113 | gear-crank-b2-eccentric | X1 | GEAR, CRANK, B2, Z46 M1, ECCENTRIC BOSS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0114 | gear-idler-z24 | X1 | GEAR, IDLER, Z24 M1, FINGER SYNC | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0115 | coupler-eccentric | X3 | COUPLER, ECCENTRIC RING, FOUR-BAR (FINGER 2 FLIPPED) | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0116 | rocker-q-b | X1 | ROCKER, Q-B, FOUR-BAR | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0117 | jaw-four-bar | X1 | JAW, PARALLEL, HOLE + SHORT SLOT, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0118 | shaft-crank-double-d | X1 | SHAFT, CRANK, D5, DOUBLE-D, SNAP, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0119 | shaft-crank-knob | X1 | SHAFT, CRANK, D5, DOUBLE-D, SNAP, KNOB LENGTH, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0120 | snap-pin-2f-q-column | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, Q COLUMN + TOP PLATE | strandbeest_gripper/v8_four-bar, strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0121 | pin-press-head-b | X1 | PIN, PRESS, HEADED, D3, 2 FLATS, B (COUPLER-ROCKER) | strandbeest_gripper/v8_four-bar, strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0122 | pin-press-head-p | X1 | PIN, PRESS, HEADED, D3, 2 FLATS, P (COUPLER-JAW) | strandbeest_gripper/v8_four-bar, strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0123 | snap-pin-2f-idler-down | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, Z24 IDLER, HEAD IN GEAR | strandbeest_gripper/v8_four-bar | PETG, FDM |
| GRIP-0124 | base-plate-modules | X1 | BASE, FINRAY GRIPPER V2, RAIL + SCREW WALL + PINION POST + MODULE NUT POCKETS | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0125 | carriage-a-modules | X1 | CARRIAGE, JAW A, NUT TRAP + RACK, 2 INSERTS FOR MODULES, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0126 | carriage-b-modules | X1 | CARRIAGE, JAW B, RACK + ARM, 2 INSERTS FOR MODULES, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0127 | holder-parallel | X1 | HOLDER, PARALLEL MODULE, PINNED FINGER ROOT, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0128 | bracket-pull-left | X1 | BRACKET, PULL MODULE, LEFT (JAW A SIDE), OUTER PIN + SLIDER GUIDE, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0129 | bracket-pull-right | X1 | BRACKET, PULL MODULE, RIGHT (JAW B SIDE), OUTER PIN + SLIDER GUIDE, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0130 | slider-pull | X1 | SLIDER, PULL MODULE, INNER PIN, DRIVE BOSS, FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0131 | cam-plate-pull-left | X1 | PLATE, CAM, 45 DEG SLOT, PULL MODULE, LEFT (CARRIAGE A), FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0132 | cam-plate-pull-right | X1 | PLATE, CAM, 45 DEG SLOT, PULL MODULE, RIGHT (CARRIAGE B), FINRAY V2 | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0133 | finray-a-pinned | X1 | FINGER, FIN RAY, A BASELINE, OPEN ROOT, 2 PINNED CORNER BOSSES | finray_tests/v2_multi-actuation | TPU 90A, FDM |
| GRIP-0134 | snap-pin-2f-finger | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, FINGER ROOT BOSS | finray_tests/v2_multi-actuation | PETG, FDM |
| GRIP-0135 | finray-a-c-socket | X1 | FINGER, FIN RAY, A BASELINE, OPEN ROOT, 2 D5 CORNER CYLINDERS (C-SOCKET TEST) | finray_tests/v2b_c-socket | TPU 90A, FDM |
| GRIP-0136 | holder-c-socket | X1 | HOLDER, PARALLEL, 2 C-SOCKETS, FINGER SLIDES IN FROM TOP (C-SOCKET TEST) | finray_tests/v2b_c-socket | PETG, FDM |
| GRIP-0137 | frame-four-bar-idler-posts | X1 | FRAME, FOUR-BAR, 4 Q COLUMNS, 2 D8 IDLER POSTS, STRANDBEEST V8B | strandbeest_gripper/v8b_idler-post | PETG, FDM |
| GRIP-0138 | gear-idler-z24-post | X1 | GEAR, IDLER, Z24 M1, D8.3 BORE ON FRAME POST, FINGER SYNC | strandbeest_gripper/v8b_idler-post | PETG, FDM |
| GRIP-0139 | snap-pin-2f-idler-cap | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, D10 CAP HEAD HOLDS Z24 IDLER ON POST | strandbeest_gripper/v8b_idler-post, strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0140 | base-finger-raptor | X1 | BASE, ARTICULATED FINGER, GRIP-0002 DOVETAIL, SCS0009 CRADLE, MCP FORK ON POSTS, CORD + ELASTIC BARS | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0141 | phalanx-proximal-raptor | X1 | PHALANX, PROXIMAL 45, KNUCKLE FORK, CORD + ELASTIC CHANNELS, ARTICULATED FINGER V1 | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0142 | phalanx-middle-raptor | X1 | PHALANX, MIDDLE 25, KNUCKLE TONGUE + FORK, CORD + ELASTIC CHANNELS, ARTICULATED FINGER V1 | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0143 | phalanx-distal-raptor | X1 | PHALANX, DISTAL 22, KNUCKLE TONGUE, ROUND TIP, ARTICULATED FINGER V1 | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0144 | snap-pin-2f-finger-mcp | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, MCP (BASE CHEEKS + PROXIMAL) | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0145 | snap-pin-2f-finger-knuckle | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, PIP / DIP KNUCKLE | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0146 | pull-ring-cord | X1 | RING, PULL, FLEXOR CORD, HAND OPERATION | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0147 | spool-cord-scs0009 | X1 | SPOOL, FLEXOR CORD, ON SCS0009 SPLINE (SERVO STAGE) | articulated_finger/v1_raptor-cord | PETG, FDM |
| GRIP-0148 | base-finger-rod | X1 | BASE, ARTICULATED FINGER V2, CENTRED DOVETAIL, SCS0009 CRADLE (DEEP), MCP FORK, B0 LUG | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0149 | phalanx-proximal-rod | X1 | PHALANX, PROXIMAL 45, KNUCKLE FORK, MCP LEVER ARM, P1 EAR, ARTICULATED FINGER V2 | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0150 | phalanx-middle-rod | X1 | PHALANX, MIDDLE 25, KNUCKLE TONGUE + FORK, M1 EAR, ARTICULATED FINGER V2 | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0151 | phalanx-distal-rod | X1 | PHALANX, DISTAL 22, KNUCKLE TONGUE, ROUND TIP, D1 EAR, ARTICULATED FINGER V2 | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0152 | horn-rod-scs0009 | X1 | HORN, ROD DRIVE, ON SCS0009 SPLINE OR DUMMY STUB, HAND LEVER | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0153 | rod-push-mcp | X1 | ROD, PUSH, HORN TO MCP LEVER, ARTICULATED FINGER V2 | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0154 | link-pip-coupler | X1 | LINK, CROSSED, BASE B0 TO MIDDLE M1 (PIP FOLLOWS MCP) | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0155 | link-dip-coupler | X1 | LINK, CROSSED, PROXIMAL P1 TO DISTAL D1 (DIP FOLLOWS PIP) | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0156 | dummy-servo-scs0009 | X1 | DUMMY, SCS0009 ENVELOPE, D3.7 STUB, HAND OPERATION BEARING FOR THE HORN | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0157 | snap-pin-2f-link-ear | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 6.2, LINK EARS + HORN | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0158 | snap-pin-2f-link-base | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 8.1, PIP LINK ON BASE LUG | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0159 | snap-pin-2f-lever | X1 | PIN, SNAP, PRINTED, D3, 2 FLATS, SHANK 14.7, ROD ON MCP LEVER | articulated_finger/v2_rod-fourbar | PETG, FDM |
| GRIP-0160 | base-finger-inner | X3 | BASE, ARTICULATED FINGER V3, CENTRED DOVETAIL, SCS0009 CRADLE (-Y), MCP CHEEKS, B0 PIVOT, OPEN +Y BACK | articulated_finger/v3_inner-links | PETG, FDM |
| GRIP-0161 | phalanx-proximal-inner | X1 | PHALANX, PROXIMAL 45, TWIN TONGUES + CHEEKS, INNER LINK SLOTS, MCP LEVER, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0162 | phalanx-middle-inner | X1 | PHALANX, MIDDLE 25, TWIN TONGUES + CHEEKS, INNER LINK SLOTS, M1 PIVOT, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0163 | phalanx-distal-inner | X1 | PHALANX, DISTAL 22, TWIN TONGUES, ROUND TIP, D1 PIVOT, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0164 | link-pip-inner | X1 | LINK, INNER, B0 TO M1 (PIP FOLLOWS MCP), 2.4 THICK, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0165 | link-dip-inner | X1 | LINK, INNER, P1 TO D1 (DIP FOLLOWS PIP), 2.4 THICK, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable, articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0166 | rod-push-inner | X1 | ROD, PUSH, INNER, HORN TO MCP LEVER, 2.4 THICK, ARTICULATED FINGER V3 | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0167 | horn-inner-scs0009 | X1 | HORN, CENTRE LAYER, ON SCS0009 SPLINE OR DUMMY STUB, BACK HAND PAD | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0168 | dummy-servo-scs0009-v3 | X1 | DUMMY, SCS0009 ENVELOPE (-Y CRADLE), D3.7 STUB, HAND OPERATION BEARING FOR THE HORN | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0169 | pin-2f-knuckle-stub | X1 | PIN, PRINTED, D3.1 X 5.95, 2 FLATS, PRESS IN TONGUE, TURNS IN CHEEK | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable, articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0170 | pin-2f-tongue-pivot | X1 | PIN, PRINTED, D3.1 X 11.2, 2 FLATS, PRESS IN TWIN TONGUES (M1, D1, L) | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable, articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0171 | pin-2f-cheek-pivot | X1 | PIN, PRINTED, D3.1 X 17.8, 2 FLATS, PRESS IN -Y CHEEK (B0, P1) | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle, articulated_finger/v4c_wave-turntable, articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0172 | pin-2f-horn-rod | X1 | PIN, PRINTED, D3.1, HEAD D5.5, 2 FLATS, PRESS IN HORN, ROD TURNS ON IT | articulated_finger/v3_inner-links, articulated_finger/v4a_wave-yoke, articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0173 | yoke-finger-wave | X1 | YOKE, ARTICULATED FINGER V4A, V3 BASE ABOVE THE DOVETAIL (SCS0009 CRADLE, MCP CHEEKS), REAR LEG + TAIL, HAND LEVER | articulated_finger/v4a_wave-yoke | PETG, FDM |
| GRIP-0174 | frame-finger-wave-yoke | X1 | FRAME, ARTICULATED FINGER V4A, GRIP-0002 DOVETAIL, PALM POST, REAR TOWER, WAVE STOP WINDOW | articulated_finger/v4a_wave-yoke | PETG, FDM |
| GRIP-0175 | axle-2f-wave-palm | X1 | AXLE, PRINTED, D4 X 9.2, 2 FLATS, PALM WAVE BEARING, PRESS IN FRAME POST | articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0176 | axle-2f-wave-rear | X1 | AXLE, PRINTED, D4 X 10.3, 2 FLATS, REAR WAVE BEARING, PRESS IN FRAME TOWER | articulated_finger/v4a_wave-yoke, articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0177 | carrier-finger-wave | X1 | CARRIER, ARTICULATED FINGER V4C, V3 BASE ON A LOW WAVE AXLE, CORNER STOPS, HAND LEVER | articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0178 | frame-finger-wave-turntable | X1 | FRAME, ARTICULATED FINGER V4C, GRIP-0002 DOVETAIL, AXLE LUGS, WAVE STOP PADS | articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0179 | axle-2f-wave-low | X1 | AXLE, PRINTED, D4 X 30.6, 2 FLATS, LOW WAVE AXLE, PRESS IN FRAME LUGS | articulated_finger/v4c_wave-turntable | PETG, FDM |
| GRIP-0180 | frame-finger-wave-knuckle | X1 | FRAME, ARTICULATED FINGER V4B, V3 BASE (SCS0009 CRADLE 2.5 TO -Y) WITH THE KNUCKLE CUT AWAY, PALM POST, REAR TOWER, WAVE STOP EARS | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0181 | knuckle-finger-wave | X2 | KNUCKLE, ARTICULATED FINGER V4B, MCP CHEEKS + B0 + EXTENSION STOP, +Y TAIL, REAR BOSS, WAVE HANDLE | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0182 | phalanx-proximal-wave | X1 | PHALANX, PROXIMAL 45, AS GRIP-0161 WITH THE ROD SLOT THROUGH THE WHOLE CENTRE ZONE (CENTRED TILTING ROD) | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0183 | rod-push-wave | X1 | ROD, PUSH, CENTRED, 3.0 THICK, HOURGLASS BORES (TILTS 18 DEG ON ITS PINS), ARTICULATED FINGER V4B | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0184 | horn-wave-scs0009 | X1 | HORN, ON SCS0009 SPLINE OR DUMMY STUB, H ARM, SHAFT TO +Y WITH HEX FOR THE HAND LEVER | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0185 | lever-curl-hand | X1 | LEVER, HAND, CURL, ON THE HORN HEX (+Y SIDE), KNOB | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0186 | pin-2f-horn-rod-wave | X1 | PIN, PRINTED, D3.1, HEAD D5.5, 2 FLATS, PRESS IN HORN, CENTRED ROD TILTS ON IT | articulated_finger/v4b_wave-knuckle | PETG, FDM |
| GRIP-0187 | frame-four-bar-so101 | X1 | FRAME, FOUR-BAR, 4 Q COLUMNS, 2 D8 IDLER POSTS, HORN-HUB BEARING, BRACKET TAB, STRANDBEEST V9 SO-101 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0188 | top-plate-four-bar-so101 | X1 | PLATE, TOP, CRANK + ROCKER BEARINGS, SLOT WINDOW, STRANDBEEST V9 SO-101 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0189 | hub-horn-sts3215-a1 | X1 | HUB, ON THE STS3215 HORN (4 M3), 2 DRIVE PEGS, D4 DOUBLE-D A1 SHAFT WITH SNAP, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0190 | gear-crank-a1-z33-pegs | X1 | GEAR, CRANK, A1, Z33 M0.8, ECCENTRIC BOSS, 2 PEG HOLES FOR THE HORN HUB, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0191 | gear-crank-b1-z33 | X1 | GEAR, CRANK, B1, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0192 | gear-crank-a2-z33 | X1 | GEAR, CRANK, A2, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0193 | gear-crank-b2-z33 | X1 | GEAR, CRANK, B2, Z33 M0.8, ECCENTRIC BOSS, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0194 | gear-idler-z19-post | X1 | GEAR, IDLER, Z19 M0.8, D8.3 BORE ON FRAME POST, FINGER SYNC, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0195 | coupler-eccentric-so101 | X1 | COUPLER, ECCENTRIC RING, FOUR-BAR, 6 WIDE (FINGER 2 FLIPPED), STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0196 | rocker-q-b-so101 | X1 | ROCKER, Q-B, FOUR-BAR, 6 WIDE, D10 EYE, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0197 | jaw-four-bar-so101 | X1 | JAW, PARALLEL, 7 WIDE, HOLE + SHORT SLOT, RJ45 CLAMP GAP 10, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0198 | shaft-crank-d4-double-d | X1 | SHAFT, CRANK, D4, DOUBLE-D, SNAP, STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo, strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0199 | bracket-so101-wall | X1 | BRACKET, L, FRAME TAB TO THE SO-101 GRIPPER -Y WALL (2 M3), STRANDBEEST V9 | strandbeest_gripper/v9_so101-servo | PETG, FDM |
| GRIP-0200 | phalanx-proximal-diff | X3 | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT (LUGS, CRANK ROOM, STOP HEELS), ARTICULATED FINGER V5, MCP SNAP COUNTERBORES + THRUST RINGS (X3) | articulated_finger/v5a_differential-servo | PETG, FDM |
| GRIP-0201 | phalanx-middle-ears | X1 | PHALANX, MIDDLE 25, TWIN TONGUES + DORSAL EARS (M1), PIP 0-90, ARTICULATED FINGER V5 | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0202 | phalanx-distal-curl90 | X1 | PHALANX, DISTAL 22, AS GRIP-0163 WITH LINK SLOTS FOR PIP 0-90, ARTICULATED FINGER V5 | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0203 | fork-sway-knuckle | X3 | FORK, SWAY, MCP CHEEKS + RIBS, D8 JOURNAL WITH 2 FLATS, FLEX STOP LOBES, ARTICULATED FINGER V5 | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0204 | cap-journal-d8 | X1 | CAP, RETAINING, PRESS ON D8 JOURNAL END | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual, articulated_finger/v5d_metal-hardware, articulated_finger/v5f_metal-servo, articulated_finger/v5g_slim-pads | PETG, FDM |
| GRIP-0205 | crank-plate-curl-up1 | X2 | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), E ARM 9, COLLAR TOWARD -Y, B COLLAR TO THE DORSAL LINK (X2) | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0206 | crank-plate-curl-up2 | X1 | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0205), COLLAR TOWARD +Y | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0207 | link-dorsal-curl | X1 | LINK, DORSAL, BELL CRANK TO MIDDLE EARS, 2.4 THICK | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0208 | rod-knuckle-long | X1 | ROD, KNUCKLE, 55 LONG, BALL ENDS (HOURGLASS), LOWER HORN TO -Y LUG | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0209 | rod-knuckle-short | X1 | ROD, KNUCKLE, 39 LONG, BALL ENDS (HOURGLASS), UPPER HORN TO +Y LUG | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0210 | rod-curl | X1 | ROD, CURL, 26.5 LONG, BALL ENDS (HOURGLASS), CURL HORN TO BELL CRANK E | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0211 | pin-2f-crank-pivot | X1 | PIN, PRINTED, D3.1 X 3.25, 2 FLATS, PRESS IN PROXIMAL ARM, CRANK PLATE TURNS ON IT (Q) | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual | PETG, FDM |
| GRIP-0212 | pin-2f-crank-tie | X1 | PIN, PRINTED, D3.1 X 7.9, 2 FLATS, PRESS IN BOTH CRANK PLATES (E, B) | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0213 | pin-2f-lug-head | X1 | PIN, PRINTED, D3.1, HEAD D5, 2 FLATS, PRESS IN PROXIMAL LUG, KNUCKLE ROD BALL END ON IT | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0214 | pin-2f-mcp-stub | X1 | PIN, PRINTED, D3.1 X 3.9, 2 FLATS, PRESS IN PROXIMAL ARM, TURNS IN FORK CHEEK (MCP) | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual | PETG, FDM |
| GRIP-0215 | pin-2f-horn-head | X1 | PIN, PRINTED, D3.1 X 5.9, HEAD D5, 2 FLATS, ALONG X, PRESS IN HORN, ROD BALL END ON IT | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0216 | frame-brick-servo | X1 | FRAME, 3 X SCS0009 POCKETS (BRICK) WITH CABLE WINDOWS, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5A | articulated_finger/v5a_differential-servo, articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0217 | horn-knuckle-low | X1 | HORN, SCS0009 SPLINE, R 10.5, LOWER KNUCKLE SERVO, M2 SCREW SEAT | articulated_finger/v5a_differential-servo | PETG, FDM |
| GRIP-0218 | horn-knuckle-high | X1 | HORN, SCS0009 SPLINE, R 10.5, UPPER KNUCKLE SERVO, M2 SCREW SEAT | articulated_finger/v5a_differential-servo | PETG, FDM |
| GRIP-0219 | horn-curl | X1 | HORN, SCS0009 SPLINE, R 6.5, CURL SERVO, M2 SCREW SEAT | articulated_finger/v5a_differential-servo | PETG, FDM |
| GRIP-0220 | frame-brick-manual | X1 | FRAME, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, TESTER DOVETAIL, ARTICULATED FINGER V5B | articulated_finger/v5b_differential-manual, articulated_finger/v5d_metal-hardware | PETG, FDM |
| GRIP-0221 | crankshaft-knuckle-low | X2 | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0222 | crankshaft-knuckle-high | X2 | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), SQUARE 7 END; X2: ARM LAYER 1.0 TOWARD THE PALM | articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0223 | crankshaft-curl | X1 | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), SQUARE 7 END, 4.5 LONGER | articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0224 | lever-hand-square7 | X1 | LEVER, HAND, 30 LONG, SQUARE 7 PRESS HOLE, THUMB PAD | articulated_finger/v5b_differential-manual, articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0225 | pin-2f-crank-axle | X1 | PIN, PRINTED, D3.1 X 12.2, 2 FLATS, THROUGH BOTH PROXIMAL ARMS AND CRANK PLATES (Q), REPLACES 2 X GRIP-0211 | articulated_finger/v5a_differential-servo, articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0226 | pin-snap-mcp | X1 | PIN, SNAP, PRINTED, D3.1, HEAD D5 X 0.8, BARB IN PROXIMAL ARM COUNTERBORE, TURNS IN FORK CHEEK (MCP), REPLACES GRIP-0214 | articulated_finger/v5a_differential-servo | PETG, FDM |
| GRIP-0227 | fit-coupon-dowel-press | X1 | COUPON, FIT, DOWEL PRESS, D3 2.9/3.0/3.1, D2 1.9/2.0/2.1 (C1) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0228 | fit-coupon-dowel-turn | X1 | COUPON, FIT, DOWEL TURNING, D3 3.00/3.02/3.05 + HORIZONTAL 3.02 (C2) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0229 | fit-coupon-m2-thread | X1 | COUPON, FIT, M2 THREAD, PILOT 1.6 L1.75 / L4, HEAT-SET INSERT M2X3 (C3) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0230 | fit-coupon-pt-screw | X1 | COUPON, FIT, PT SCREW 2.5, PILOT 1.8/1.9/2.0 (C4) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0231 | fit-coupon-bushing-bore | X1 | COUPON, FIT, BUSHING BORE, GFM-0608-04, 8.0/8.1/8.2 (C5) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0232 | fit-coupon-shaft-press | X1 | COUPON, FIT, SHAFT PRESS, D6 6.0/6.1/6.2, VERTICAL + HORIZONTAL (C6) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0233 | fit-coupon-bed-edge | X1 | COUPON, FIT, BED EDGE, 3.1 AND 8.1 WITH / WITHOUT 0.3 CHAMFER (C7) | fit_coupons/v1_metal-hardware | PETG, FDM |
| GRIP-0234 | fit-coupon-pad-slot | X1 | COUPON, FIT, PAD SLOT, V5 PROXIMAL DOVETAIL + DIMPLE (C8) | fit_coupons/v1_metal-hardware, fit_coupons/v2_finray-pad-tests | PETG, FDM |
| GRIP-0235 | fit-coupon-pad-insert | X1 | COUPON, FIT, PAD INSERT, V5 PROXIMAL TONGUE + BUMP, FLAT (C8) | fit_coupons/v1_metal-hardware | TPU 95A, FDM |
| GRIP-0236 | lever-hand-curl-hub | X1 | LEVER, HAND, CURL, SQUARE 7 PRESS HOLE, D14.2 HUB SLEEVE OVER THE DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), THUMB PAD, REPLACES ONE GRIP-0224 | articulated_finger/v5b_differential-manual, articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0237 | pin-2f-mcp-glue | X1 | PIN, PRINTED, D3.1 X 4.15, HEAD D5 X 0.8, 2 FLATS, ELEPHANT-FOOT CHAMFERS, GLUED (CA) IN PROXIMAL ARM, TURNS IN FORK CHEEK D3.3 (MCP), REPLACES GRIP-0226 | articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0238 | phalanx-proximal-diff-glue | X1 | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT, AS GRIP-0200 X3 WITHOUT MCP SNAP COUNTERBORES (GLUED MCP PINS GRIP-0237), ARTICULATED FINGER V5B | articulated_finger/v5b_differential-manual, articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0239 | frame-brick-thumb | X1 | FRAME, THUMB BRICK, 27 WIDE, 3 X D12 SHAFT BORES WITH PRINTED BRAKE SHOES, SWAY TOWER + STOP PADS, NO DOVETAIL, 3 X M3 THROUGH HOLES TO THE BASE, ARTICULATED FINGER V5C | articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0240 | knob-hand-square7 | X1 | KNOB, HAND, D14 X 8, 6 FLUTES, SQUARE 7 PRESS HOLE, ON THE KNUCKLE HAND SHAFTS (GRIP-0221 / 0222) | articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0241 | knob-hand-curl-sleeve | X1 | KNOB, HAND, CURL, D14.2 X 10, SLEEVE OVER THE D12 DRUM TO 0.5 FROM THE FRAME (CURL SHAFT RETENTION), SQUARE 7 PRESS HOLE, ON GRIP-0223 | articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0242 | base-thumb-t1 | X1 | BASE, THUMB T1, WEDGE FROM THE BRICK TO THE PALM SIDE FACE, 2 X M3 INSERTS ON THE PALM FACE, 3 X M3 INSERTS FOR THE BRICK SCREWS | articulated_finger/v5c_thumb-manual | PETG, FDM |
| GRIP-0243 | finray-pad-fr1-baseline | X1 | PAD, TPU, FIN RAY TEST, FR1 BASELINE (P1): DEPTH 4.5, 3 RIBS, LEAN 15, FLANK 1.0, RIB 0.9, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0244 | finray-pad-fr2-depth65 | X1 | PAD, TPU, FIN RAY TEST, FR2: AS FR1 WITH DEPTH 6.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0245 | finray-pad-fr3-depth85 | X1 | PAD, TPU, FIN RAY TEST, FR3: AS FR1 WITH DEPTH 8.5 (12 MM SLIM FINGER PREVIEW), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0246 | finray-pad-fr4-ribs5 | X1 | PAD, TPU, FIN RAY TEST, FR4: AS FR1 WITH 5 RIBS, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0247 | finray-pad-fr5-lean0 | X1 | PAD, TPU, FIN RAY TEST, FR5: AS FR1 WITH RIBS SQUARE TO THE FACES (LEAN 0), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0248 | finray-pad-fr6-lean30 | X1 | PAD, TPU, FIN RAY TEST, FR6: AS FR1 WITH LEAN 30, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0249 | finray-pad-fr7-wall085 | X1 | PAD, TPU, FIN RAY TEST, FR7: AS FR1 WITH FLANKS AND RIBS 0.85, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0250 | finray-pad-fr8-wall12 | X1 | PAD, TPU, FIN RAY TEST, FR8: AS FR1 WITH FLANKS AND RIBS 1.2, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0251 | pad-test-p2a-lattice-gyroid | X1 | PAD, TPU, PAD TEST 9 (P2A): LATTICE A, SOLID 4.5 BLOCK, SLICER GYROID 15 % PER-OBJECT SETTING, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0252 | pad-test-p4a-split-bump | X1 | PAD, TPU, PAD TEST 10 (P4A): FIN RAY P1 SPLIT, +X HALF 8.8 LONG, C8 TONGUE + SNAP BUMP, 8.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0253 | pad-test-p4b-split-plain | X1 | PAD, TPU, PAD TEST 10 (P4B): FIN RAY P1 SPLIT, -X HALF 8.8 LONG, NO BUMP (C8 HAS ONE DIMPLE), C8 TONGUE, 8.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0254 | pad-test-p2b-lattice-sheet | X1 | PAD, TPU, PAD TEST 11 (P2B): LATTICE B, SINUSOIDAL SHEET CORE PERIOD 6, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0255 | pad-test-p2c-chevron | X1 | PAD, TPU, PAD TEST 12 (P2C): CHEVRON TREAD 0.9 X 0.7 PITCH 2.7 ON A 3.8 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0256 | pad-test-p2d-pillars | X1 | PAD, TPU, PAD TEST 13 (P2D): SOFT PILLARS D1.2-0.9 X 2 HEX PITCH 3 ON A 2.5 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0257 | pad-test-p2e-domes | X1 | PAD, TPU, PAD TEST 14 (P2E): HOLLOW DOMES D5.5 X 2 WALL 0.9 ON A 2.5 BASE, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0258 | pad-test-r1-round-tubes | X1 | PAD, TPU, PAD TEST 15 (R1): 5 ROUND TUBE CELLS D2.5 ALONG THE SLOT, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0259 | pad-test-r2-oval-cells | X1 | PAD, TPU, PAD TEST 16 (R2): 4 OVAL TUBE CELLS LEANING 25 DEG, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0260 | pad-test-r3-arched-ribs | X1 | PAD, TPU, PAD TEST 17 (R3): FIN RAY FR1 WITH 3 ARCHED RIBS (BOW 0.6), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0261 | pad-test-r4-wavy-ribs | X1 | PAD, TPU, PAD TEST 18 (R4): 3 WAVY RIBS (SINE, AMPLITUDE 0.45, ONE WAVE), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0262 | finray-pad-fr9-depth75 | X1 | PAD, TPU, FIN RAY TEST, FR9: AS FR1 WITH DEPTH 7.5 (SLIM FINGER MIDDLE), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0263 | pad-test-s2b-sheet-d65 | X1 | PAD, TPU, PAD TEST 20 (S2B 6.5): SLIM FINGER LATTICE B, SHEET CORE PERIOD 7, DEPTH 6.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0264 | pad-test-s2b-sheet-d75 | X1 | PAD, TPU, PAD TEST 21 (S2B 7.5): SLIM FINGER LATTICE B, SHEET CORE PERIOD 7, DEPTH 7.5, C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0265 | pad-test-pw1-pillow-finray | X1 | PAD, TPU, PAD TEST 22 (PW1): PILLOW FIN RAY, GRIP FACE CROWN 1, CORNERS R2, DEPTH 6.5 (SLIM S5), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0266 | pad-test-pw2-pillow-hollow | X1 | PAD, TPU, PAD TEST 23 (PW2): HOLLOW PILLOW, CROWN 1, CORNERS R2, DEPTH 6.5, SNAP CELL + ONE AIR CHAMBER (SLIM S6), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0267 | pad-test-pw3-pillow-finray-c2 | X1 | PAD, TPU, PAD TEST 24 (PW3): PILLOW FIN RAY, CROWN 2, CORNERS R2, DEPTH 7.5 (SLIM S7), C8 TONGUE + SNAP BUMP, 17.8 X 20.5, ID MARKS | fit_coupons/v2_finray-pad-tests | TPU 90A, FDM |
| GRIP-0268 | phalanx-proximal-dowel | X1 | PHALANX, PROXIMAL 45, DIFFERENTIAL KNUCKLE ROOT FOR D3 STEEL DOWELS (PRESS 3.1 / TURN 3.02) + M2 BALL STUDS (TILTED LUG SEATS TAPPED M2), Q ACCESS 3.4, M1 NOTCH, RELIEFS, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0269 | phalanx-middle-dowel | X1 | PHALANX, MIDDLE 25, AS GRIP-0201 WITH D3 STEEL DOWEL HOLES (PRESS 3.1 / TURN 3.02), ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0270 | phalanx-distal-dowel | X1 | PHALANX, DISTAL 22, AS GRIP-0202 WITH D3 STEEL DOWEL HOLES (PRESS 3.1), ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0271 | link-dip-inner-dowel | X1 | LINK, DIP, INNER, AS GRIP-0165 WITH D3 DOWEL TURNING HOLES 3.02 + BED LEAD-INS, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0272 | link-dorsal-curl-dowel | X1 | LINK, DORSAL, AS GRIP-0207 WITH D3 DOWEL TURNING HOLES 3.02, CUT ROUND THE E BALL SOCKET, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo, articulated_finger/v5g_slim-pads | PETG, FDM |
| GRIP-0273 | crank-plate-curl-up1-dowel | X1 | PLATE, BELL CRANK, CURL, +Y SIDE (UP1), AS GRIP-0205 X2 WITH D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo, articulated_finger/v5g_slim-pads | PETG, FDM |
| GRIP-0274 | crank-plate-curl-up2-dowel | X1 | PLATE, BELL CRANK, CURL, -Y SIDE (UP2, MIRROR OF GRIP-0273), D3 / D2 DOWEL HOLES, E BALL SEAT, RELIEFS, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway, articulated_finger/v5f_metal-servo, articulated_finger/v5g_slim-pads | PETG, FDM |
| GRIP-0275 | fork-sway-knuckle-dowel | X1 | FORK, SWAY, AS GRIP-0203 X3 (D8 JOURNAL, BED-EDGE CHAMFERS) WITH MCP DOWELS PRESSED + GLUED IN THE CHEEKS (3.1), NO FLEX STOP LIP, NARROW LOBES, CHEEK FLATS, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5f_metal-servo, articulated_finger/v5g_slim-pads | PETG, FDM |
| GRIP-0276 | crankshaft-knuckle-low-stud | X1 | SHAFT, HAND, D12 DRUM + HORN R 10.5 (LOWER KNUCKLE INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0277 | crankshaft-knuckle-high-stud | X1 | SHAFT, HAND, D12 DRUM + HORN R 10.5 (UPPER KNUCKLE INPUT), D3.4 BOSS 2.2 PROUD WITH M2 TAPPED BALL STUD AND K2 CLEARANCE FLAT, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0278 | crankshaft-curl-stud | X1 | SHAFT, HAND, D12 DRUM + HORN R 6.5 (CURL INPUT), M2 TAPPED BALL STUD, LEVER SCREW PILOT, SQUARE 7 END, ARTICULATED FINGER V5D | articulated_finger/v5d_metal-hardware, articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0279 | frame-brick-flex-slot | X1 | FRAME, AS GRIP-0220 WITHOUT SWAY TOWER / D8.2 BORE / PADS: FLEXURE FRAME BLOCK WITH SWAY STOP PADS (FE PIVOT SHIFT AT 20 DEG), FOOT SLOT 0.1 PER SIDE, 2 PT 2.5 PILOTS D1.9 X 7.5, ARTICULATED FINGER V5E | articulated_finger/v5e_flex-sway | PETG, FDM |
| GRIP-0280 | fork-flexure-xsc | X1 | FORK, SWAY FLEXURE: GRIP-0275 MCP SIDE + COMB CROSS-SPRING XSC (5 STRIPS 1 2 1 2 1, +-30 DEG, L 20, T 0.9) + FOOT + FLANGE FOR 2 PT 2.5 X 8, ARTICULATED FINGER V5E | articulated_finger/v5e_flex-sway | PLA/PETG, FDM |
| GRIP-0281 | flex-coupon-xsc-t09 | X1 | COUPON, FLEXURE HINGE, XSC COMB CROSS-SPRING AS GRIP-0280 (5 STRIPS 1 2 1 2 1, +-30 DEG, L 20, T 0.9), ARM WITH LOAD SLOT R 40, POINTER + ANGLE SCALE, STOPS +-25, 4 D3 REFERENCE HOLES | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0282 | flex-coupon-xsc-t08 | X1 | COUPON, FLEXURE HINGE, AS GRIP-0281 WITH LEAF T 0.8 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0283 | flex-coupon-xsc-t10 | X1 | COUPON, FLEXURE HINGE, AS GRIP-0281 WITH LEAF T 1.0 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0284 | flex-coupon-xsc45 | X1 | COUPON, FLEXURE HINGE, COMB CROSS-SPRING 7 STRIPS +-45 DEG, L 20, T 0.9, BODY AS GRIP-0281 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0285 | flex-coupon-xs3 | X1 | COUPON, FLEXURE HINGE, SEPARATED CROSS-SPRING 3 LEAVES 1 2 1 +-45 DEG, L 20, T 0.9, BODY AS GRIP-0281 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0286 | flex-coupon-cw | X1 | COUPON, FLEXURE HINGE, CARTWHEEL (2 LEAVES JOINED AT THE PIVOT), L 32, T 0.9, BODY AS GRIP-0281 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0287 | flex-coupon-lh | X1 | COUPON, FLEXURE HINGE, SINGLE LEAF (LIVING HINGE), L 20, T 0.9, BODY AS GRIP-0281 | fit_coupons/v3_flex-hinges | PLA/PETG, FDM |
| GRIP-0288 | flex-coupon-drum-2leaf | X1 | COUPON, DRUM FLEXURE D1, ONE PIECE: HUB + 2 S-SPIRAL LEAVES (T 0.9, WRAP 300 DEG) + RING R 12, CONE TO THE ARM, BODY AS GRIP-0281 | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0289 | flex-coupon-drum-slot-base | X1 | COUPON, DRUM FLEXURE D2, BASE PART: GRIP-0281 BASE + RING R 12 WITH 2 LEAF SLOTS | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0290 | flex-coupon-drum-slot-hub | X1 | COUPON, DRUM FLEXURE D2, ARM PART: GRIP-0281 ARM + CONE + HUB WITH 2 LEAF SLOTS | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0291 | flex-leaf-drum-t06 | X1 | LEAF, DRUM FLEXURE D2, S-SPIRAL T 0.6, TABS 1.6 BOTH ENDS, LOOSE | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0292 | flex-leaf-drum-t08 | X1 | LEAF, DRUM FLEXURE D2, AS GRIP-0291 WITH T 0.8 | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0293 | flex-leaf-drum-t10 | X1 | LEAF, DRUM FLEXURE D2, AS GRIP-0291 WITH T 1.0 | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0294 | flex-coupon-drum-glue-base | X1 | COUPON, DRUM FLEXURE D3 SPLIT, BASE HALF: GRIP-0281 BASE + RING + LEAF A T 0.9 WITH GLUE TAB + GLUE POCKET FOR LEAF B | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0295 | flex-coupon-drum-glue-hub | X1 | COUPON, DRUM FLEXURE D3 SPLIT, FINGER HALF: GRIP-0281 ARM + CONE + HUB + LEAF B T 0.9 WITH GLUE TAB + GLUE POCKET FOR LEAF A | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0296 | flex-coupon-drum-clock | X1 | COUPON, DRUM FLEXURE D4, ONE PIECE CLOCK SPRING: HUB + 2 S-SPIRAL ARMS (T 0.8, WRAP 380 DEG) + RING R 12, BODY AS GRIP-0281 | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0297 | flex-jig-drum-dowels | X1 | JIG, DRUM COUPONS D2 / D3: PLATE OVER THE 4 D3 REFERENCE DOWELS, HOLDS ARM AT 0 DEG WHILE LEAVES GO IN OR GLUE SETS | fit_coupons/v3b_drum-flex | PLA/PETG, FDM |
| GRIP-0298 | flex-coupon-butterfly-a | X1 | COUPON, RIGID-PIVOT FLEXURE R1A, ONE PIECE: PLANAR BUTTERFLY PIVOT, 4 STAGES 8 LEAVES T 0.5 / 0.45, BODY AS GRIP-0281 | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0299 | flex-coupon-butterfly-b | X1 | COUPON, RIGID-PIVOT FLEXURE R1B, AS GRIP-0298 WITH LEAVES T 0.55 / 0.5 | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0300 | flex-coupon-cartwheel-long | X1 | COUPON, RIGID-PIVOT FLEXURE R2, ONE PIECE: CARTWHEEL, 2 LEAVES T 0.6 JOINED AT THE AXIS, ROOTS IN BASE / ARM SLOTS, BODY AS GRIP-0281 | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0301 | flex-coupon-drum-pin | X1 | COUPON, RIGID-PIVOT FLEXURE R3: DRUM AS GRIP-0288 WITH D3 PIN BORE 3.02 ON THE AXIS AND 0.5 TOP RELIEF, 2 DOWEL HOLES FOR THE YOKE | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0302 | flex-yoke-drum-pin | X1 | YOKE, RIGID-PIVOT FLEXURE R3: BAR ON THE ARM AXIS OVER THE PIVOT, ON 2 D3 X 10 DOWELS, PRESS HOLE FOR THE D3 X 16 PIN | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0303 | flex-coupon-fourbar-v | X1 | COUPON, RIGID-PIVOT FLEXURE R4, ONE PIECE: TRAPEZOID FOUR-BAR, ARM TONGUE + 2 LEAVES T 0.45 TO THE BASE, LEAF LINES MEET AT THE AXIS, BODY AS GRIP-0281 | fit_coupons/v3c_rigid-pivot-flex | PLA/PETG, FDM |
| GRIP-0304 | horn-knuckle-low-stud | X1 | HORN, SCS0009 SPLINE, R 10.5, LOWER KNUCKLE SERVO, M2 SCREW SEAT, M2 TAPPED BALL STUD (ARM AS GRIP-0276), ARTICULATED FINGER V5F | articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0305 | horn-knuckle-high-stud | X1 | HORN, SCS0009 SPLINE, R 10.5, UPPER KNUCKLE SERVO, M2 SCREW SEAT, D3.4 BOSS 2.2 PROUD WITH M2 TAPPED BALL STUD AND K2 CLEARANCE FLAT (ARM AS GRIP-0277), ARTICULATED FINGER V5F | articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0306 | horn-curl-stud | X1 | HORN, SCS0009 SPLINE, R 6.5, CURL SERVO, M2 SCREW SEAT, M2 TAPPED BALL STUD (ARM AS GRIP-0278), ARTICULATED FINGER V5F | articulated_finger/v5f_metal-servo | PETG, FDM |
| GRIP-0307 | flex-coupon-finger-butterfly-a | X1 | COUPON, FINGER-SIZE FLEXURE R1A (V5E ENVELOPE R 12): PLANAR BUTTERFLY PIVOT, 4 STAGES 8 LEAVES T 0.5 / 0.45, COMPACT BODY | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0308 | flex-coupon-finger-butterfly-b | X1 | COUPON, FINGER-SIZE FLEXURE R1B, AS GRIP-0307 WITH LEAVES T 0.55 / 0.5 | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0309 | flex-coupon-finger-cartwheel | X1 | COUPON, FINGER-SIZE FLEXURE R2 (R 12): CARTWHEEL, 2 LEAVES T 0.6 JOINED AT THE AXIS, ROOTS IN THE ROOT ARCS, COMPACT BODY | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0310 | flex-coupon-finger-drum-pin | X1 | COUPON, FINGER-SIZE FLEXURE R3: DRUM AS GRIP-0288 WITH D3 PIN BORE 3.02 ON THE AXIS AND 0.5 TOP RELIEF, 2 YOKE DOWEL HOLES, COMPACT BODY | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0311 | flex-yoke-finger-drum-pin | X1 | YOKE, FINGER-SIZE FLEXURE R3: 11.6 WIDE BAR OVER THE PIVOT ON 2 D3 X 10 DOWELS SIDE BY SIDE, PRESS HOLE FOR THE D3 X 16 PIN | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0312 | flex-coupon-finger-xsc | X1 | COUPON, FINGER-SIZE FLEXURE XSC: COMB CROSS-SPRING LEAVES AS GRIP-0280 (5 STRIPS, +-30 DEG, L 20, T 0.9), COMPACT BODY | fit_coupons/v3d_finger-size-flex | PLA/PETG, FDM |
| GRIP-0313 | housing-so101-strandbeest | X1 | HOUSING, SO-101 GRIPPER BODY REPLACEMENT: WRIST-ROLL HORN HUB (D20 RECESS + 4 M3 AS LIB-0005), STS3215 POCKET, BULKHEAD + TAB WING FOR THE V9 FRAME, STRANDBEEST V9B | strandbeest_gripper/v9b_so101-housing | PETG, FDM |
| GRIP-0314 | strength-strip-flat | X1 | COUPON, STRENGTH STRIP FLAT (S-F): 1.6 X 12 X 70 CANTILEVER LYING FLAT ON A CLAMP BLOCK, HOOK HOLE, 1 MM TICK FIN BESIDE THE HOOK | fit_coupons/v4_strength-coupons | PLA/PETG, FDM |
| GRIP-0315 | strength-strip-edge | X1 | COUPON, STRENGTH STRIP ON EDGE (S-E): 1.6 X 12 X 70 CANTILEVER ON ITS LONG EDGE ON A CLAMP BLOCK, ARCHED OVER A 1 MM TICK PLATE AT THE HOOK HOLE | fit_coupons/v4_strength-coupons | PLA/PETG, FDM |
| GRIP-0316 | strength-stub-upright | X1 | COUPON, STRENGTH STUB UPRIGHT (S-Z): 1.6 X 16 X 45 COLUMN PRINTED ALONG Z ON A CLAMP BLOCK, TESTED HORIZONTAL, HOOK HOLE, 1 MM TICK FIN | fit_coupons/v4_strength-coupons | PLA/PETG, FDM |
| GRIP-0317 | strength-snap-ladder | X1 | COUPON, SNAP STRAIN LADDER (P-L): 6 PRONGS 1.15 X 2.6 (SNAP BARB HALF) IN 2 MM GAUGE SLOTS, 2 TO 7 PERCENT ROOT STRAIN | fit_coupons/v4_strength-coupons | PLA/PETG, FDM |
| GRIP-0318 | coin-cup | X1 | CUP, COIN, TWIN BORE: 2 X 25 EUR 2 COINS (D25.75), BAIL HOLE ACROSS BOTH BORES FOR A THREAD | fit_coupons/v4_strength-coupons | PETG, FDM |
| GRIP-0319 | hook-v3d-slot | X1 | HOOK, LOAD, FLAT 1.4 THICK: STRADDLES THE V3D LEVER IN ITS 2.0 LOAD SLOT AT R 24, EYE FOR THE CUP BAIL | fit_coupons/v4_strength-coupons | PETG, FDM |
| GRIP-0320 | gripper-adapter-self-tap | X1 | ADAPTER, GRIPPER, DOVETAIL, M3 SELF-TAP PILOT HOLES (NO INSERTS) | gripper_tester/v2b_self-tap-adapter | PETG, FDM |
| GRIP-0321 | fork-flexure-r2-dropin | X1 | FORK, SWAY FLEXURE, DROP-IN FOR GRIP-0280: SAME FORK / FOOT / FLANGE, LEAVES = R2D CARTWHEEL (2 LEAVES T 0.5 AT +-30 DEG JOINED ON THE AXIS, 10.0 + 11.4 LONG), 2 TOP-BLOCK SLOTS, ARM UNDERSIDES -0.28, ARTICULATED FINGER V5E | fit_coupons/v3e_finger-sway-dropin | PLA/PETG, FDM |
| GRIP-0322 | flex-test-base-v5e-slot | X1 | BASE, FLEXURE TEST, GRIP-0279 MOUNT PORTION (FOOT SLOT 0.1 PER SIDE, STOP PADS, 2 PT 2.5 PILOTS) ON A FOOT PLATE, 2 ANGLE SCALES FOR AN M3 ROD POINTER AT R 30 | fit_coupons/v3e_finger-sway-dropin | PLA/PETG, FDM |
| GRIP-0323 | fork-flexure-r1a-wide | X1 | FORK, SWAY FLEXURE R1A (V3D GRIP-0307 BUTTERFLY LEAVES AND BODIES), GRIP-0280 FORK / FOOT WITH NOTHING RIGID INSIDE R 12.6 OF THE SWAY AXIS, TOP BLOCK RAISED, FLANGE SCREWS AT Y 10.6, TEST BASE GRIP-0325 ONLY (NEEDS A NEW FINGER FRAME) | fit_coupons/v3e_finger-sway-dropin | PLA/PETG, FDM |
| GRIP-0324 | fork-flexure-r2-wide | X1 | FORK, SWAY FLEXURE R2 (V3D GRIP-0309 CARTWHEEL: 2 LEAVES T 0.6 AT +-40 DEG, 11.4 + 11.4), GRIP-0280 FORK WITH A FOOT HEAD FOR THE FIXED ROOTS, INNER BLOCKS CUT, FLANGE SCREWS AT Y 10.6, TEST BASE GRIP-0325 ONLY (NEEDS A NEW FINGER FRAME) | fit_coupons/v3e_finger-sway-dropin | PLA/PETG, FDM |
| GRIP-0325 | flex-test-base-r12 | X1 | BASE, FLEXURE TEST FOR R1A / R2 FORKS: FOOT SLOT 0.1 PER SIDE + R2 HEAD POCKET, NOTHING INSIDE R 12.6 IN THE LEAF ZONE, STOP PADS IN FRONT OF THE LEAF ZONE, 2 PT 2.5 PILOTS AT Y 10.6, 2 ANGLE SCALES (NOT THE V5E FRAME) | fit_coupons/v3e_finger-sway-dropin | PLA/PETG, FDM |
| GRIP-0326 | phalanx-proximal-slim-pads | X1 | PHALANX, PROXIMAL, AS GRIP-0268 TRIMMED TO 12 MM DEEP ABOVE Z 76.2 (R 8 BACK HUMP AT THE PIP), 2 PAD DOVETAIL SLOTS + 2 SNAP DIMPLES, PIP STOP BLOCK, SLIM DIP LINK P1, ARTICULATED FINGER V5G | articulated_finger/v5g_slim-pads | PLA, FDM |
| GRIP-0327 | phalanx-middle-slim-pads | X1 | PHALANX, MIDDLE, AS GRIP-0269 TRIMMED TO 12 MM DEEP (R 8 BACK HUMPS AT PIP / DIP), 1 PAD DOVETAIL SLOT + SNAP DIMPLE, SLIM DIP LINK SWEEP, ARTICULATED FINGER V5G | articulated_finger/v5g_slim-pads | PLA, FDM |
| GRIP-0328 | phalanx-distal-slim-pads | X1 | PHALANX, DISTAL, AS GRIP-0270 TRIMMED TO 12 MM DEEP, TIP R 6 ABOUT Z 146.5, 1 PAD DOVETAIL SLOT AT 118 DEG + SNAP DIMPLE, SLIM DIP LINK D1, ARTICULATED FINGER V5G | articulated_finger/v5g_slim-pads | PLA, FDM |
| GRIP-0329 | link-dip-inner-slim | X1 | LINK, DIP, INNER, SLIM FINGER: P1 (0, 4.75) / D1 (-2.75, 4.5), BAR 2.4 X 2.4, D3 DOWEL TURNING HOLES 3.02, ARTICULATED FINGER V5G | articulated_finger/v5g_slim-pads | PLA, FDM |
| GRIP-0330 | pad-slim-proximal-lattice-gyroid | X1 | PAD, TPU, SLIM PROXIMAL, LATTICE A: SOLID BOX ENVELOPE 6.5 DEEP (4.5 BELOW THE PALM STEP), SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), 2 DOVETAIL TONGUES + SNAP BUMPS | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0331 | pad-slim-middle-lattice-gyroid | X1 | PAD, TPU, SLIM MIDDLE, LATTICE A: SOLID BOX ENVELOPE 7.5 DEEP, SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0332 | pad-slim-distal-lattice-gyroid | X1 | PAD, TPU, SLIM DISTAL TIP WRAP, LATTICE A: SOLID BOX ENVELOPE 6.5 DEEP, SLICER GYROID 15 % PER-OBJECT SETTING, DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0333 | pad-slim-proximal-pillow-finray-c1 | X1 | PAD, TPU, SLIM PROXIMAL, PILLOW FIN RAY CROWN 1, CORNERS R 2, 6.5 DEEP (SLIM S5 / S7 PROXIMAL, AS GRIP-0265), 2 DOVETAIL TONGUES + SNAP BUMPS | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0334 | pad-slim-middle-pillow-finray-c1 | X1 | PAD, TPU, SLIM MIDDLE, PILLOW FIN RAY CROWN 1, CORNERS R 2, 7.5 DEEP (SLIM S5, AS GRIP-0265), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0335 | pad-slim-distal-pillow-finray-c1 | X1 | PAD, TPU, SLIM DISTAL TIP WRAP, PILLOW FIN RAY CROWN 1, CORNERS R 2, 6.5 DEEP (SLIM S5), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0336 | pad-slim-proximal-pillow-hollow | X1 | PAD, TPU, SLIM PROXIMAL, HOLLOW PILLOW CROWN 1, CORNERS R 2, 6.5 DEEP, SNAP CELLS + AIR CHAMBER (SLIM S6, AS GRIP-0266), 2 DOVETAIL TONGUES + SNAP BUMPS | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0337 | pad-slim-middle-pillow-hollow-c2 | X1 | PAD, TPU, SLIM MIDDLE, HOLLOW PILLOW CROWN 2, CORNERS R 2, 7.5 DEEP, SNAP CELL + AIR CHAMBER (SLIM S6), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0338 | pad-slim-distal-pillow-hollow-c2 | X1 | PAD, TPU, SLIM DISTAL TIP WRAP, HOLLOW PILLOW CROWN 2, CORNERS R 2, 6.5 DEEP, SNAP CELL + 2 AIR CHAMBERS (SLIM S6), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0339 | pad-slim-middle-pillow-finray-c2 | X1 | PAD, TPU, SLIM MIDDLE, PILLOW FIN RAY CROWN 2, CORNERS R 2, 7.5 DEEP (SLIM S7, AS GRIP-0267), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0340 | pad-slim-distal-pillow-finray-c2 | X1 | PAD, TPU, SLIM DISTAL TIP WRAP, PILLOW FIN RAY CROWN 2, CORNERS R 2, 6.5 DEEP (SLIM S7), DOVETAIL TONGUE + SNAP BUMP | articulated_finger/v5g_slim-pads | TPU 90A, FDM |
| GRIP-0341 | jaw-four-bar-so101-pad-f1 | X1 | JAW, PARALLEL, AS GRIP-0197 (SAME HOLE + SLOT) WITH A DOVETAIL POCKET FOR A SLIDE-IN TPU PAD (IN FROM THE TOP), 0.6 FACE SETBACK, 2 SNAP DIMPLES, FINGER 1 (MIRROR OF GRIP-0342), STRANDBEEST V10 PAD TEST | strandbeest_gripper/concepts/v10_tpu-pads | PETG, FDM |
| GRIP-0342 | jaw-four-bar-so101-pad-f2 | X1 | JAW, PARALLEL, AS GRIP-0197 (SAME HOLE + SLOT) WITH A DOVETAIL POCKET FOR A SLIDE-IN TPU PAD (IN FROM THE TOP), 0.6 FACE SETBACK, 2 SNAP DIMPLES, FINGER 2 (MIRROR OF GRIP-0341), STRANDBEEST V10 PAD TEST | strandbeest_gripper/concepts/v10_tpu-pads | PETG, FDM |
| GRIP-0343 | pad-jaw-v10-ribs | X1 | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, 8 GROOVES = RIBS ACROSS THE PULL DIRECTION, 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | strandbeest_gripper/concepts/v10_tpu-pads | TPU 90A, FDM |
| GRIP-0344 | pad-jaw-v10-lattice-gyroid | X1 | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, SOLID IN CAD, SLICER GYROID 15 % PER-OBJECT SETTING (AS GRIP-0251), 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | strandbeest_gripper/concepts/v10_tpu-pads | TPU 90A, FDM |
| GRIP-0345 | pad-jaw-v10-dimples | X1 | PAD, TPU, JAW GRIP, DOVETAIL SLAB 2.3 THICK, FLAT FACE WITH D1.2 DIMPLE TEXTURE, 2 SNAP BUMPS, STRANDBEEST V10 PAD TEST | strandbeest_gripper/concepts/v10_tpu-pads | TPU 90A, FDM |
| GRIP-9001 | assy-tester-fit-check | X1 | ASSY, GRIPPER TESTER, FIT CHECK | gripper_tester | — |
| GRIP-9002 | assy-single-finger | X1 | ASSY, FINGER, STRANDBEEST (v1: single finger + anvil) | strandbeest_gripper/v1_single-finger | — |
| GRIP-9003 | assy-dual-finger | X1 | ASSY, GRIPPER, DUAL FINGER, STRANDBEEST V2 (feeder) | strandbeest_gripper/v2_dual-finger | — |
| GRIP-9004 | assy-pivot-jaws | X1 | ASSY, GRIPPER, DUAL FINGER, PIVOT JAWS, STRANDBEEST V3A | strandbeest_gripper/v3a_pivot-jaws | — |
| GRIP-9005 | assy-twin-legs | X1 | ASSY, GRIPPER, DUAL FINGER, TWIN LEG PARALLEL JAWS, STRANDBEEST V3B | strandbeest_gripper/v3b_twin-legs | — |
| GRIP-9007 | assy-thumb-wheel | X1 | ASSY, GRIPPER, DUAL FINGER, PIVOT JAWS, THUMB WHEEL, STRANDBEEST V4 | strandbeest_gripper/v4_thumb-wheel | — |
| GRIP-9006 | assy-rigid-nose | X1 | ASSY, GRIPPER, DUAL FINGER, RIGID NOSE, STRANDBEEST V3C | strandbeest_gripper/v3c_rigid-nose | — |
| GRIP-9008 | assy-printed-pins | X1 | ASSY, GRIPPER, THUMB WHEEL, PRINTED PINS, STRANDBEEST V4A | strandbeest_gripper/v4a_printed-pins | — |
| GRIP-9009 | assy-snap-pins | X1 | ASSY, GRIPPER, THUMB WHEEL, SNAP PINS, STRANDBEEST V4B | strandbeest_gripper/v4b_snap-pins | — |
| GRIP-9010 | assy-finray-gripper | X1 | ASSY, GRIPPER, THUMB SCREW, SLIDE-IN FIN RAY FINGERS | finray_tests/v1_parallel | — |
| GRIP-9011 | assy-parallel-jaws | X1 | ASSY, GRIPPER, TWIN LEG PARALLEL JAWS, THUMB WHEEL, SNAP PINS, STRANDBEEST V5 | strandbeest_gripper/v5_parallel-jaws | — |
| GRIP-9012 | assy-mirror-legs | X1 | ASSY, GRIPPER, MIRRORED TWIN LEGS, LONG PARALLEL JAWS, STRANDBEEST V6 | strandbeest_gripper/v6_mirror-legs | — |
| GRIP-9013 | assy-tester-fe-urt2-fit-check | X1 | ASSY, GRIPPER TESTER, FE-URT-2, FIT CHECK | gripper_tester/v2_fe-urt2 | — |
| GRIP-9014 | assy-sandwich | X1 | ASSY, GRIPPER, SANDWICH FRAME, MIRRORED TWIN LEGS, STRANDBEEST V7 | strandbeest_gripper/v7_sandwich | — |
| GRIP-9015 | assy-grasp-bench-stage1-2 | X1 | ASSY, GRASP VALIDATION BENCH, STAGES 1-2 (FORCE CHAIN, SPLIT ARTIFACTS, DR-1A) | grasp_validation | — |
| GRIP-9016 | assy-four-bar | X3 | ASSY, GRIPPER, FOUR-BAR LEGS, ECCENTRIC CRANKS, STRANDBEEST V8 | strandbeest_gripper/v8_four-bar | — |
| GRIP-9017 | assy-finray-multi-actuation | X1 | ASSY, FINRAY TEST RIG V2, SWAPPABLE ACTUATION MODULES (PARALLEL MOUNTED, PULL PARKED) | finray_tests/v2_multi-actuation | — |
| GRIP-9018 | assy-finray-c-socket | X1 | ASSY, FINRAY TEST RIG V2B, PARALLEL, C-SOCKET FINGER ROOTS | finray_tests/v2b_c-socket | — |
| GRIP-9019 | assy-four-bar-idler-posts | X1 | ASSY, GRIPPER, FOUR-BAR LEGS, IDLERS ON FRAME POSTS, STRANDBEEST V8B | strandbeest_gripper/v8b_idler-post | — |
| GRIP-9020 | assy-finger-raptor-cord | X1 | ASSY, ARTICULATED FINGER V1, RAPTOR CORD + ELASTIC, HAND PULL (SERVO-READY) | articulated_finger/v1_raptor-cord | — |
| GRIP-9021 | assy-finger-rod-fourbar | X1 | ASSY, ARTICULATED FINGER V2, SERVO HORN ROD + CROSSED FOUR-BAR LINKS (COUPLED), HAND LEVER (SERVO-READY) | articulated_finger/v2_rod-fourbar | — |
| GRIP-9022 | assy-finger-inner-links | X1 | ASSY, ARTICULATED FINGER V3, LINKS + ROD INSIDE THE FINGER (COUPLED), BACK HAND PAD (SERVO-READY) | articulated_finger/v3_inner-links | — |
| GRIP-9023 | assy-finger-wave-yoke | X1 | ASSY, ARTICULATED FINGER V4A, WAVE +-20 ON A YOKE UNDER THE KNUCKLE, V3 CURL PARTS, HAND LEVERS | articulated_finger/v4a_wave-yoke | — |
| GRIP-9024 | assy-finger-wave-knuckle | X1 | ASSY, ARTICULATED FINGER V4B, WAVE +-20 IN A 2-AXIS KNUCKLE, SERVO + HORN FIXED, HAND LEVERS | articulated_finger/v4b_wave-knuckle | — |
| GRIP-9025 | assy-finger-wave-turntable | X1 | ASSY, ARTICULATED FINGER V4C, WAVE +-20 ON A LOW TURNTABLE AXLE, V3 CURL PARTS, HAND LEVERS | articulated_finger/v4c_wave-turntable | — |
| GRIP-9026 | assy-strandbeest-so101 | X1 | ASSY, STRANDBEEST V9, SMALL FOUR-BAR ON THE SO-101 GRIPPER, DRIVEN BY ITS STS3215 (RJ45 SIZE) | strandbeest_gripper/v9_so101-servo | — |
| GRIP-9027 | assy-finger-differential-servo | X1 | ASSY, ARTICULATED FINGER V5A, 3 MOTIONS, DIFFERENTIAL KNUCKLE + CURL CRANK, 3 X SCS0009 (BRICK) | articulated_finger/v5a_differential-servo | — |
| GRIP-9028 | assy-finger-differential-manual | X1 | ASSY, ARTICULATED FINGER V5B, AS V5A WITH 3 PRINTED HAND SHAFTS + LEVERS, BRAKE SHOES, NO SERVOS, NO FASTENERS | articulated_finger/v5b_differential-manual | — |
| GRIP-9029 | assy-thumb-manual | X1 | ASSY, ARTICULATED FINGER V5C, THUMB T1 (FIXED BASE), V5B X2 FINGER ON A 27 WIDE MANUAL BRICK, 3 KNOBS, SCREWED TO THE BASE | articulated_finger/v5c_thumb-manual | — |
| GRIP-9030 | assy-finray-pad-tests | X1 | ASSY, FIT COUPONS V2, 25 TPU PAD TESTS (FR1-FR9, P2A-P2E, P4, R1-R4, S2B 6.5/7.5, PW1-PW3), 2 X GRIP-0234 C8 SLOT | fit_coupons/v2_finray-pad-tests | — |
| GRIP-9031 | assy-finger-metal-hardware | X1 | ASSY, ARTICULATED FINGER V5D, V5B X2 WITH METAL HARDWARE: D3 / D2 STEEL DOWELS, M2 BALL JOINTS ON THREADED RODS, BALL STUDS, LEVER SCREWS; PRINTED D8 SWAY JOURNAL + CAP | articulated_finger/v5d_metal-hardware | — |
| GRIP-9032 | assy-finger-flex-sway | X1 | ASSY, ARTICULATED FINGER V5E, V5D WITH THE D8 SWAY JOURNAL + CAP REPLACED BY A PRINTED COMB CROSS-SPRING FLEXURE (XSC) ON A FOOT SCREWED INTO THE FRAME | articulated_finger/v5e_flex-sway | — |
| GRIP-9033 | assy-flex-hinge-coupons | X1 | ASSY, FIT COUPONS V3, FLEXURE HINGE TEST COUPONS: 2 X XSC T 0.9, XSC T 0.8, XSC T 1.0, XSC45, XS3, CW, LH | fit_coupons/v3_flex-hinges | — |
| GRIP-9034 | assy-drum-flex-coupons | X1 | ASSY, FIT COUPONS V3B, DRUM FLEXURE TEST COUPONS: D1 2-LEAF DRUM, D2 SLOTTED DRUM + LEAF SETS T 0.6 / 0.8 / 1.0, D3 GLUED SPLIT DRUM, D4 CLOCK SPRING, DOWEL JIG | fit_coupons/v3b_drum-flex | — |
| GRIP-9035 | assy-rigid-pivot-flex-coupons | X1 | ASSY, FIT COUPONS V3C, RIGID-PIVOT FLEXURE TEST COUPONS: R1A / R1B BUTTERFLY, R2 LONG CARTWHEEL, R3 DRUM + D3 PIN + YOKE, R4 TRAPEZOID FOUR-BAR | fit_coupons/v3c_rigid-pivot-flex | — |
| GRIP-9036 | assy-finger-metal-servo | X1 | ASSY, ARTICULATED FINGER V5F, V5D FINGER (STEEL DOWELS, M2 BALL JOINTS ON THREADED RODS, PRINTED D8 SWAY JOURNAL + CAP) ON THE V5A SERVO FRAME WITH 3 SCS0009 AND M2 BALL-STUD HORNS | articulated_finger/v5f_metal-servo | — |
| GRIP-9037 | assy-finger-size-flex-coupons | X1 | ASSY, FIT COUPONS V3D, FINGER-SIZE FLEXURE TEST COUPONS (V5E ENVELOPE R 12 X 20.8) ON A COMPACT BODY: R1A / R1B BUTTERFLY, R2 CARTWHEEL, R3 DRUM + D3 PIN + YOKE, XSC REFERENCE | fit_coupons/v3d_finger-size-flex | — |
| GRIP-9038 | assy-strandbeest-so101-housing | X1 | ASSY, STRANDBEEST V9B, V9 FOUR-BAR ON A PRINTED HOUSING THAT REPLACES THE SO-101 GRIPPER BODY, DRIVEN BY ITS STS3215, ON THE WRIST ROLL HORN OR THE TESTER ADAPTER GRIP-0002 | strandbeest_gripper/v9b_so101-housing | — |
| GRIP-9039 | assy-strength-coupons | X1 | ASSY, FIT COUPONS V4, STRENGTH COUPONS: STRIPS FLAT / ON EDGE, UPRIGHT STUB, SNAP STRAIN LADDER, COIN CUP AND V3D SLOT HOOK, PLA AND PETG SETS | fit_coupons/v4_strength-coupons | — |
| GRIP-9040 | assy-finger-sway-dropin-coupons | X1 | ASSY, FIT COUPONS V3E, SWAY FLEXURES FOR THE V5E FINGER: DROP-IN R2D (GRIP-0321) ON A GRIP-0279 MOUNT BASE (GRIP-0322) + FULL R1A / R2 FORKS (GRIP-0323 / GRIP-0324) ON A WIDE TEST BASE (GRIP-0325), PLA AND PETG SETS | fit_coupons/v3e_finger-sway-dropin | — |
| GRIP-9041 | assy-finger-slim-pads | X1 | ASSY, ARTICULATED FINGER V5G, V5D FINGER WITH 12 MM DEEP SLIM PHALANGES AND SLIDE-IN TPU PADS (4 DESIGNS X 3 PHALANGES), FITS THE V5D MANUAL BASE AND THE V5F SERVO BASE (BASES = REFERENCE) | articulated_finger/v5g_slim-pads | — |
| GRIP-9042 | assy-strandbeest-tpu-pad-test | X1 | ASSY, STRANDBEEST V10 CONCEPT, TPU GRIP PAD TEST KIT: 2 RECESSED JAWS (GRIP-0341 / GRIP-0342) + 3 PAD PAIRS (RIBS / LATTICE / DIMPLES) ON THE V9B GRIPPER (V9B PARTS = REFERENCE) | strandbeest_gripper/concepts/v10_tpu-pads | — |
| SO101-0001 | tip-moving-jaw | X1 | TIP, JAW, MOVING, CALIBRATION | gripper_tips/v1_full-cap | red PLA/PETG, FDM |
| SO101-0002 | tip-fixed-jaw | X1 | TIP, JAW, FIXED, CALIBRATION | gripper_tips/v1_full-cap | red PLA/PETG, FDM |
| SO101-0003 | tip-moving-jaw-open | X1 | TIP, JAW, MOVING, CALIBRATION, OPEN GRIP FACE | gripper_tips/v2_open-inside | red PLA/PETG, FDM |
| SO101-0004 | tip-fixed-jaw-open | X1 | TIP, JAW, FIXED, CALIBRATION, OPEN GRIP FACE | gripper_tips/v2_open-inside | red PLA/PETG, FDM |
| JTNK-0001 | lidar-holder | X1 | HOLDER, LIDAR, RPLIDAR C1 | lidar_holder | PETG, FDM |
| JTNK-9001 | assy-lidar-fit-check | X1 | ASSY, LIDAR HOLDER, FIT CHECK | lidar_holder | — |
| STOR-0001 | shelf-lid | X1 | SHELF, STACKABLE, TOP = DRAWER LID, NO FLOOR, FLANGE RAILS + SNAP SKIRT | storage_drawers/v1_gridfinity | PETG, FDM |
| STOR-0002 | drawer-grid-5x4 | X1 | DRAWER, GRIDFINITY 5X4 FLOOR, TOP FLANGES, CLICK DETENT, FITS MANTA CASE | storage_drawers/v1_gridfinity | PETG, FDM |
| STOR-0003 | spacer-frame | X1 | FRAME, SPACER, NO TOP NO FLOOR, UNDER A SHELF FOR A TALL DRAWER | storage_drawers/v1_gridfinity | PETG, FDM |
| STOR-0004 | bin-1x1x3-test | X1 | BIN, GRIDFINITY 1X1X3, PLAIN, FIT TEST | storage_drawers/v1_gridfinity | PETG, FDM |
| STOR-0005 | drawer-grid-5x4-v2 | X1 | DRAWER, GRIDFINITY 5X4, MORE SLIDE CLEARANCE, HOOK HANDLE (FITS STOR-0001 SHELF) | storage_drawers/v2_loose-fit | PETG, FDM |
| STOR-9001 | assy-drawer-stack | X1 | ASSY, STORAGE, 2 SHELVES + SPACER + DRAWER + TEST BIN | storage_drawers/v1_gridfinity | — |
| STOR-9002 | assy-drawer-stack-v2 | X1 | ASSY, STORAGE V2, 2 SHELVES + SPACER + V2 DRAWER + TEST BIN | storage_drawers/v2_loose-fit | — |
| DESK-0001 | bezel-puck | X1 | BEZEL, ROUND PUCK, HOLDS 1.28 IN ROUND DISPLAY, SNAP GROOVE | desk_display/v1_tilted-puck | PETG (PLA test), FDM |
| DESK-0002 | back-cover-puck | X1 | COVER, BACK, PUCK, SNAP ARMS, PRESS RIBS, BOOT/RESET PIN HOLES | desk_display/v1_tilted-puck | PETG (PLA test), FDM |
| DESK-0003 | base-tilt-25 | X1 | BASE, TILTED 25 DEG CRADLE, USB-C PLUG POCKET, BALLAST BORE, MODULE DOVETAIL CHANNEL | desk_display/v1_tilted-puck | PETG (PLA test), FDM |
| DESK-9001 | assy-desk-display-puck | X1 | ASSY, DESK DISPLAY, TILTED PUCK, RP2350-TOUCH-LCD-1.28 | desk_display/v1_tilted-puck | — |
| DESK-0004 | bezel-puck-lens | X1 | BEZEL, ROUND PUCK, FITS TOUCH LENS D38.5, CRUSH RIBS, FPC NOTCH, SNAP GROOVE | desk_display/v2_lens-fit | PETG (PLA test), FDM |
| DESK-0005 | back-cover-spring | X1 | COVER, BACK, PUCK, SNAP ARMS, 4 SPRING TONGUES, BOOT/RESET PIN HOLES | desk_display/v2_lens-fit, desk_display/v2c_bezel-fixed, desk_display/v2d_jumper-exit, desk_display/v2e_ballast-lead | PETG (PLA test), FDM |
| DESK-0006 | base-tilt-25-d46 | X1 | BASE, TILTED 25 DEG CRADLE, D46 PUCK SOCKET, USB-C PLUG POCKET, BALLAST BORE, MODULE DOVETAIL CHANNEL, LATCH POCKET | desk_display/v2_lens-fit, desk_display/v2c_bezel-fixed | PETG (PLA test), FDM |
| DESK-0007 | fit-ring-coupon-lens | X1 | COUPON, FIT, 4 LENS BORE RINGS D38.5-40.0, CRUSH RIBS, LABELLED | desk_display/v2_lens-fit | PLA or PETG, FDM |
| DESK-0008 | button-module-stop | X1 | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | desk_display/v2_lens-fit, desk_display/v2c_bezel-fixed, desk_display/v2d_jumper-exit, desk_display/v2e_ballast-lead, desk_display/v2f_compact-stand, desk_display/v2g_simple-stand, desk_display/v2h_taped-minimal | PETG (PLA test), FDM |
| DESK-9002 | assy-desk-display-puck-v2 | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2, LENS FIT, RP2350-TOUCH-LCD-1.28 | desk_display/v2_lens-fit | — |
| DESK-0009 | fit-bezel-tab-rib-p05 | X1 | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB +0.05 (CONTROL), LABEL +05 | desk_display/v2b_bezel-fit | PLA or PETG, FDM |
| DESK-0010 | fit-bezel-tab-rib-0 | X1 | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB 0.00, LABEL 0 | desk_display/v2b_bezel-fit | PLA or PETG, FDM |
| DESK-0011 | fit-bezel-tab-rib-m05 | X1 | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB -0.05 (TIPS CLEAR), LABEL -05 | desk_display/v2b_bezel-fit | PLA or PETG, FDM |
| DESK-0012 | fit-bezel-tab-rib-m10 | X1 | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB -0.10 (TIPS CLEAR), LABEL -10 | desk_display/v2b_bezel-fit | PLA or PETG, FDM |
| DESK-0013 | bezel-tab-pocket | X1 | BEZEL, ROUND PUCK, FITS TOUCH LENS D38.5, CRUSH RIBS 0 (V2B FIT KIT RESULT), PCB USB TAB POCKET, FPC NOTCH, SNAP GROOVE | desk_display/v2c_bezel-fixed | PETG (PLA test), FDM |
| DESK-9003 | assy-bezel-fit-kit | X1 | ASSY, BEZEL FIT KIT, 4 DESK-0004 BEZELS WITH USB TAB POCKET AT CRUSH RIB +0.05 / 0 / -0.05 / -0.10 | desk_display/v2b_bezel-fit | — |
| DESK-9004 | assy-desk-display-puck-v2c | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2C, V2 WITH BEZEL DESK-0013 (USB TAB POCKET, CRUSH RIBS 0), RP2350-TOUCH-LCD-1.28 | desk_display/v2c_bezel-fixed | — |
| DESK-0014 | bezel-jumper-exit | X1 | BEZEL, ROUND PUCK, DESK-0013 + JUMPER EXIT: USB TAB OPENING OPENED THROUGH THE BOTTOM WALL 27.2 WIDE FOR THE STOP BUTTON LEAD | desk_display/v2d_jumper-exit, desk_display/v2e_ballast-lead | PETG (PLA test), FDM |
| DESK-0015 | base-tilt-25-jumper-slot | X1 | BASE, DESK-0006 + 27.8 WIDE USB-C AND LEAD POCKET, SIDE SLOT UNDER THE BASE FOR THE STOP BUTTON LEAD (-X) | desk_display/v2d_jumper-exit | PETG (PLA test), FDM |
| DESK-9005 | assy-desk-display-puck-v2d | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2D, V2C WITH JUMPER EXIT (BEZEL DESK-0014, BASE DESK-0015), RP2350-TOUCH-LCD-1.28 | desk_display/v2d_jumper-exit | — |
| DESK-0016 | base-tilt-25-ballast-lead | X1 | BASE, DESK-0015 + LEAD WINDOW FROM THE USB-C POCKET INTO THE BALLAST BORE: STOP BUTTON LEAD OUT AT THE BACK FACE | desk_display/v2e_ballast-lead | PETG (PLA test), FDM |
| DESK-9006 | assy-desk-display-puck-v2e | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2E, V2D WITH THE LEAD THROUGH THE BALLAST BORE (BASE DESK-0016), RP2350-TOUCH-LCD-1.28 | desk_display/v2e_ballast-lead | — |
| DESK-0017 | bezel-deep-back | X1 | BEZEL, ROUND PUCK, DESK-0013 FRONT (LENS SEAT, CRUSH RIBS 0, USB TAB POCKET) 4.5 MM DEEPER AT THE BACK: SNAP GROOVE MOVED BACK, ROOM FOR THE STOP BUTTON LEAD | desk_display/v2f_compact-stand, desk_display/v2g_simple-stand, desk_display/v2h_taped-minimal | PETG (PLA test), FDM |
| DESK-0018 | back-cover-deep-lead-hole | X1 | COVER, BACK, PUCK, DESK-0005 SNAP ARMS AND SPRING TONGUES 4.5 MM FURTHER BACK, NUB POSTS, LONGER BOOT/RESET TUBES, LEAD HOLE 11.5 X 6.5 | desk_display/v2f_compact-stand, desk_display/v2g_simple-stand, desk_display/v2h_taped-minimal | PETG (PLA test), FDM |
| DESK-0019 | stand-tall-25-usb-bend | X1 | STAND, TILTED 25 DEG PUCK SOCKET, DISPLAY CENTRE 71 HIGH, USB-C PLUG SLOT + R15 CABLE BEND CHAMBER + TUNNEL TO THE BACK, 3 COIN BORES | desk_display/v2f_compact-stand | PETG (PLA test), FDM |
| DESK-0020 | button-foot-ballast | X1 | FOOT, STOP BUTTON MODULE, DOCK PLATE (V2 DOVETAIL CHANNEL + LATCH POCKET FOR THE DESK-0008 RAIL) + COIN TOWER, BUTTON STANDS ALONE ON THE DESK | desk_display/v2f_compact-stand, desk_display/v2g_simple-stand | PETG (PLA test), FDM |
| DESK-9007 | assy-desk-display-puck-v2f | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2F, COMPACT TALL STAND (DESK-0019), DEEP PUCK BACK (DESK-0017/0018), LEAD OUT OF THE COVER, BUTTON MODULE ON ITS OWN FOOT (DESK-0020), RP2350-TOUCH-LCD-1.28 | desk_display/v2f_compact-stand | — |
| DESK-0021 | stand-block-25-open-slot | X1 | STAND, PLAIN BLOCK WITH ONE 25 DEG SLOPED FACE, PUCK SOCKET, DISPLAY CENTRE 71 HIGH, USB-C PLUG SLOT + STRAIGHT OPEN CABLE SLOT UNDERNEATH TO THE BACK, 3 COIN BORES | desk_display/v2g_simple-stand | PETG (PLA test), FDM |
| DESK-9008 | assy-desk-display-puck-v2g | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2G, V2F WITH A PLAIN BLOCK STAND (DESK-0021) AND AN OPEN CABLE SLOT, PUCK DESK-0017/0018, BUTTON MODULE ON ITS FOOT (DESK-0008/0020), RP2350-TOUCH-LCD-1.28 | desk_display/v2g_simple-stand | — |
| DESK-0022 | stand-block-25-taped-plate | X1 | STAND, MINIMAL PLAIN BLOCK WITH ONE 25 DEG SLOPED FACE, PUCK SOCKET, DISPLAY CENTRE 72 ABOVE THE TABLE, USB-C PLUG SLOT OPEN TO THE FRONT + OPEN CABLE SLOT TO THE BACK, THIN FOOT PLATE FOR DOUBLE-SIDED TAPE | desk_display/v2h_taped-minimal | PETG (PLA test), FDM |
| DESK-0023 | button-plate-taped | X1 | PLATE, STOP BUTTON MODULE, V2 DOVETAIL CHANNEL + LATCH POCKET FOR THE DESK-0008 RAIL ON A THIN FLAT PLATE FOR DOUBLE-SIDED TAPE | desk_display/v2h_taped-minimal | PETG (PLA test), FDM |
| DESK-9009 | assy-desk-display-puck-v2h | X1 | ASSY, DESK DISPLAY, TILTED PUCK V2H, TAPED TO THE TABLE: MINIMAL STAND ON A FOOT PLATE (DESK-0022), BUTTON MODULE ON A TAPED PLATE (DESK-0008/0023), PUCK DESK-0017/0018, RP2350-TOUCH-LCD-1.28 | desk_display/v2h_taped-minimal | — |
| LIB-0001 | so101-base | — | BASE, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0002 | so101-handle | — | HANDLE, SO-101 LEADER (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0003 | so101-moving-jaw | — | JAW, MOVING, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0004 | so101-waveshare-plate | — | PLATE, MOUNTING, WAVESHARE, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0005 | so101-wrist-roll-follower | — | WRIST ROLL, FOLLOWER GRIPPER, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0006 | so101-wrist-roll-pitch | — | WRIST ROLL PITCH, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0007 | so101-wrist-roll | — | WRIST ROLL, SO-101 (vendor STEP) | lib/so101 | purchased/vendor |
| LIB-0008 | rplidar-c1 | — | LIDAR, RPLIDAR C1 (vendor STEP) | lib/rplidar_c1 | purchased |
| LIB-0009 | servo-sts3215 | — | SERVO, STS3215 (vendor STEP) | lib/sts3215, base/feetech_sts3215 (identical copy) | purchased |
| LIB-0010 | servo-scs0009 | — | SERVO, SCS0009, MICRO SERIAL BUS (vendor STEP) | base/feetech_scs0009 | purchased |
| LIB-0011 | dowel-pin-d3x4 | — | PIN, DOWEL, D3 X 4, HARDENED, M6 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0012 | dowel-pin-d3x6 | — | PIN, DOWEL, D3 X 6, HARDENED, M6 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0013 | dowel-pin-d3x8 | — | PIN, DOWEL, D3 X 8, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0014 | dowel-pin-d3x10 | — | PIN, DOWEL, D3 X 10, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0015 | dowel-pin-d3x12 | — | PIN, DOWEL, D3 X 12, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0016 | dowel-pin-d3x18 | — | PIN, DOWEL, D3 X 18, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased |
| LIB-0017 | dowel-pin-d2x8 | — | PIN, DOWEL, D2 X 8, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d2 | steel, hardened, purchased |
| LIB-0018 | ball-joint-m2-l19 | — | BALL JOINT, M2, L19, SOCKET + BALL (D5, D2 BORE) | base/m2_ball-joint | POM/PA socket, steel or POM ball, purchased |
| LIB-0019 | ball-joint-m2-l19-cut12 | — | BALL JOINT, M2, L19, SHANK CUT TO 12 FROM BALL CENTRE | base/m2_ball-joint | L19 ball joint, shank sawn to 12, purchased (modified) |
| LIB-0020 | threaded-rod-m2x36-7 | — | ROD, THREADED, M2 X 36.7, CUT FROM 300 STOCK | base/m2_threaded-rod | steel, zinc plated (or A2), purchased, cut to length |
| LIB-0021 | threaded-rod-m2x20-3 | — | ROD, THREADED, M2 X 20.3, CUT FROM 300 STOCK | base/m2_threaded-rod | steel, zinc plated (or A2), purchased, cut to length |
| LIB-0022 | threaded-rod-m2x11-5 | — | ROD, THREADED, M2 X 11.5, CUT FROM 300 STOCK | base/m2_threaded-rod | steel, zinc plated (or A2), purchased, cut to length |
| LIB-0023 | nut-m2 | — | NUT, HEX, M2, ISO 4032 / DIN 934 | base/iso4032_nut-m2 | steel 8 / A2, purchased |
| LIB-0024 | screw-button-m2x8 | — | SCREW, BUTTON HEAD, HEX SOCKET, M2 X 8, ISO 7380 STYLE (CATALOGUE; ISO 7380-1 STARTS AT M3) | base/iso7380_screw-m2 | steel 10.9 / A2, purchased |
| LIB-0025 | washer-m2 | — | WASHER, PLAIN, M2, ISO 7089 | base/iso7089_washer-m2 | steel / A2, purchased |
| LIB-0026 | bushing-gfm-0608-04 | — | BUSHING, FLANGED, IGLIDUR G, ID6 OD8 FL12 L4, IGUS GFM-0608-04 | base/igus_gfm-0608-04 | iglidur G, purchased |
| LIB-0027 | shaft-d6x22 | — | SHAFT, D6 X 22, STEEL, H6 / M6 | base/shaft_d6 | steel (silver steel / ground rod), cut, purchased |
| LIB-0028 | screw-pt-k25x8 | — | SCREW, THERMOPLASTICS, 2.5 X 8, PAN WASHER HEAD, WN 1411 | base/ejot_pt-screw-k25 | steel, zinc plated, purchased |
| LIB-0029 | screw-pt-k25x6 | — | SCREW, THERMOPLASTICS, 2.5 X 6, PAN WASHER HEAD, WN 1411 | base/ejot_pt-screw-k25 | steel, zinc plated, purchased |
| LIB-0030 | washer-large-m2-5 | — | WASHER, LARGE, M2.5, OD 8, DIN 9021 | base/din9021_washer-m2-5 | steel / A2, purchased |
| LIB-0031 | rp2350-touch-lcd-1-28 | — | BOARD, WAVESHARE RP2350-TOUCH-LCD-1.28, ROUND 240X240 TOUCH LCD, IMU, USB-C (VENDOR STEP) | base/waveshare_rp2350-touch-lcd-1-28 | purchased/vendor |
| LIB-0032 | dowel-pin-d3x14 | — | PIN, DOWEL, D3 X 14, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased (in stock 2026-12-18) |
| LIB-0033 | dowel-pin-d3x16 | — | PIN, DOWEL, D3 X 16, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d3 | steel, hardened, purchased (in stock 2026-12-18) |
| LIB-0034 | dowel-pin-d2x12 | — | PIN, DOWEL, D2 X 12, HARDENED, M6, ISO 8734 | base/iso8734_dowel-pin-d2 | steel, hardened, purchased (in stock 2026-12-18) |
| LIB-0035 | threaded-rod-m2x300 | — | ROD, THREADED, M2 X 300, STOCK LENGTH | base/m2_threaded-rod | steel, purchased 300 mm stock, cut per design (in stock 2026-12-18) |
| LIB-0036 | threaded-rod-m3x300 | — | ROD, THREADED, M3 X 300, STOCK LENGTH | base/m3_threaded-rod | steel, purchased 300 mm stock, cut per design (in stock 2026-12-18) |
| LIB-0037 | touch-lcd-1-28-module | — | DISPLAY MODULE, WAVESHARE 1.28IN TOUCH LCD SKU 24155, LENS D38.51 (VENDOR STEP; PANEL OF THE RP2350-TOUCH-LCD-1.28) | base/waveshare_1-28inch-touch-lcd | purchased/vendor (reference model only) |
| PHON-0001 | holder-se2-tripod | X1 | HOLDER, PHONE, IPHONE SE 2ND GEN, SNAP-IN, 2X 1/4-20 UNC PRINTED THREAD | phone_holder/v1_se2-clamp | PETG, FDM |
| PHON-9001 | assy-phone-holder-se2 | X1 | ASSEMBLY, PHONE HOLDER, IPHONE SE 2ND GEN, TRIPOD MOUNT | phone_holder/v1_se2-clamp | — |

Next free: GRIP-0346, GRIP-9043, SO101-0005, JTNK-0002, JTNK-9002, LIB-0038, STOR-0006, DESK-0024, DESK-9010, STOR-9003, PHON-0002, PHON-9002.
