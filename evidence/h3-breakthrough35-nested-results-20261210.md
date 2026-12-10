# Nested/train-CV pipeline selection (Yuko seq 9429 butir 2, 2026-12-10)
8 predeclared configs (logit C.01/.015, rel3w 2.5/3.5, graph on/off, +rel9 new-signal
block x0.5, nystrom, svc-blend .15, bag30, ranknet). Selection ONLY inner CV within
each outer train: blind outer = stratified 5-fold inner; WF outer = 3 expanding
date folds inner. All feature builders refit per inner fold (no transform leakage).
Outer reported once: blind (A) locked splits + WF pooled.
NESTED: blindA 0.8265 sd0.0121 min0.8107 max0.8491 Brier0.1709 | WF 0.7424 Brier0.2968
Chosen: svcblend 6/13, logitC.01r3x2.5gw0 3, ranknet 2, rel9 1, bag30 1.
Blind still FAIL bar 0.83 by -0.0035; WF above floor. Nested selection does not
beat fixed seq9425 config outer 0.8275 — gap is not closed honestly.
Exploratory rounds 32-34 (fine-tune/blends evaluated on A, best blend 0.8289)
were run before seq9429 arrived and are DISCARDED as claims per direction.
BELUM LOLOS, model not planted, no submit, quota 5/5, deadline 12 Dec 22:00 WIB.
Display standard seq9433/9436 (Evidence Court Radar seq9427 final) ACK seq9435;
applies to next deposit, v6 not claimed compliant.
Scripts: h3-breakthrough32.py, 33, 34, h3-breakthrough35-nested.py + *-out.txt.
