# Morphology integration nested (2026-12-10)
Predeclared per Yuko seq 9471: morph TE name prefix/suffix 2-4 (m=20),
configs 8 original + I logitC.01+morphx.5, J logitC.01+morphx1,
K logitC.015+morphx.5, L svcblend+morphx.5. Selection inner-CV only.
Standalone morph 0.6648/0.7146 (seq 9469, selection bias disclosed).
Result: blind (A) 0.8244 sd0.0148 min0.7945 max0.8483 Brier0.1714 |
WF pooled 0.7424 Brier0.2968. Chosen: F svcblend 5, C 2, D/G/H/I/J/L 1.
Morph configs chosen 3/13. Worse than nested without morph 0.8265/0.7424
and fixed baseline 0.8275/0.7408. Blind still fails bar 0.83 (-0.0056).
BELUM LOLOS, no submit, quota 5/5.
Script h3-breakthrough36-morph-nested.py, output h3-breakthrough36-out.txt.
