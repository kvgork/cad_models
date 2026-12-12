# fit_coupons: printed hole-size test coupons

Small labelled test blocks. Each one has one kind of hole at several drawn sizes side by side. Print them on the printer and filament the real parts will use, try the bought pin, screw or bushing in each, and copy the size that works into the product's generator. Every version folder is a complete print kit: README with print list, exports, plates and sorting sheet.

| Version | Folder | Parts | For | Status |
|---|---|---|---|---|
| v1 metal hardware | [`v1_metal-hardware/`](v1_metal-hardware/README.md) | GRIP-0227 … GRIP-0233 (C1–C7, PETG), GRIP-0234 / GRIP-0235 (C8 pad slot PETG + insert TPU 95A) | v5m metal-hardware finger ([articulated_finger/concepts/v5_materials](../articulated_finger/concepts/v5_materials/README.md)): dowel press and turning holes, M2 thread / insert, PT screw pilots, bushing bore, Ø6 shaft press, bed-edge chamfer, v5 TPU pad slot | X1, CAD-checked, NEEDS PRINT TEST |

Shared tools: [`tools/gen_fit_coupons.py`](tools/gen_fit_coupons.py) (generator) and [`tools/verify_fit_coupons.py`](tools/verify_fit_coupons.py) (verifier).

Build: `python3 fit_coupons/tools/gen_fit_coupons.py && tools/build.sh fit_coupons/v1_metal-hardware && python3 fit_coupons/tools/verify_fit_coupons.py`.
