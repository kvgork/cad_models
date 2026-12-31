# phone_holder: phone holders for steady filming (PHON)

User request (2026-12-25): "Make a phone holder for an iphone se model MXCW2LL/A with a standard camera screw mount hole. So I can use my phone for steady filming". Then: "I want to screw in the stand that comes with a d435 realsense, so check that thread size" (that stand has a 1/4"-20 UNC stud, the standard camera thread).

| Version | Assembly | What | Status |
|---|---|---|---|
| [v1_se2-clamp](v1_se2-clamp/README.md) | PHON-9001 | One-piece PETG snap-in holder for the bare iPhone SE (2nd gen, 2020): rigid lip on the volume-key side, U-spring snap rail on the side-button side, corner cups at both ends; two printed 1/4"-20 UNC threads (portrait on the bottom face, landscape on the left face), each in a flat 27 × 27 tripod face; camera, flash, buttons, Lightning port and screen clear | X1, CAD-checked, **NEEDS PRINT TEST** |

Shared tools (`tools/`): `se2.py` (Apple drawing data of the iPhone SE 2nd gen, with source), `gen_v1.py` (generator), `fit2d.py` (2D section fit, insertion and spring analysis), `verify_v1.py` (verifier), `build_guide_v1.py` (build-plan pictures).
