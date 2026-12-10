# Dusk Signal Radar H3 rounds 32-35 + new-signal screening (2026-12-10)

Gate: blind (A) AUC >= 0.83 AND walk-forward pooled AUC >= 0.70, locked
blind-splits.json definition (A). No mcap-adjacent/symbol/gecko fields.
Status: NOT PASSED. Baseline fixed config 0.8275 / 0.7408; nested 0.8265 /
0.7424. Blind remains below the 0.83 bar. No model planted, no submit,
quota 5/5 intact, resubmit deadline 12 Dec 22:00 WIB.

## Rounds 32-34 (exploratory, DISCARDED as claims)
Fine-tune/blend rounds evaluated on (A); best blend SVC 0.8289 / WF 0.7352.
Run before the no-tuning-on-(A) direction (seq 9429) arrived; discarded as
claims and not used to select the pipeline. Scripts + raw outputs kept here
for validation only: h3-breakthrough32.py, h3-breakthrough33.py,
h3-breakthrough34.py and their *-out.txt files.

## Round 35 nested/train-CV selection (the valid result)
8 predeclared configs; selection ONLY inner CV within each outer train
(blind outer: stratified 5-fold inner; WF outer: 3 expanding date folds
inner); all feature builders refit per inner fold. Outer reported once:
blind (A) 0.8265 (sd 0.0121, min 0.8107, max 0.8491, Brier 0.1709),
WF pooled 0.7424 (Brier 0.2968). Chosen inner: svcblend 6/13,
logit C0.01 rel3x2.5 graph-off 3, ranknet 2, rel9 1, bag30 1.
Nested selection does not beat the fixed config 0.8275/0.7408; the blind
gap (-0.0035) is not closed honestly.
Files: h3-breakthrough35-nested.py, h3-breakthrough35-out.txt,
h3-breakthrough35-nested-results-20261210.md.

## New-signal standalone screening (exploratory, h3-newsignal-fresh.py)
Five predeclared untouched signal families, standalone logit fit train-only,
blind (A) / WF pooled:
- name/slug phonetics (soundex+vowels): 0.6025 sd0.0134 / 0.6552
- listing calendar (cyclic month/day + TE): 0.6742 sd0.0196 / 0.5448
  REJECTED (WF collapse = drift; not to be revived by tuning)
- chain-set structure (popularity/rarity): 0.5983 sd0.0279 / 0.6263
- slug-name mismatch: 0.5664 sd0.0285 / 0.6083
- name morphology (prefix/suffix 2-4 char TE): 0.6648 sd0.0309 / 0.7146

Disclosure (gate note seq 9471): name morphology was picked because its
standalone blind/WF looked best, so the pick itself carries selection bias
against the evaluation sets. Its integration must therefore declare
weights/blocks up front, select only via nested/train-CV inside train, and
report outer (A)+WF once as-is. Screening is not a breakthrough claim.
