# H9 v5 ballots (archived before score report)
Judge1 vs A(Lead): 0.5,0.5,0,1,0,1,0.5,1,1,1 = 6.5/10. vs B(top1-3): 0.5,0.5,0,0.5,0,1,0.5,0.5,0,1 = 4.5/10.
Judge2 (reversed) vs B: 0,0.5,0,0.5,0,0.5,0,1,0,0.5 = 3.5/10. vs A: 0.5,0.5,0,0.5,0,1,0,1,0.5,1 = 5.5/10.
Criteria: completeness, board integrity, odds held-out, value miss, farm economics, integrity in frame, P25-P75, evidence transparency, visual/controls/detail, ledger/watchlist.
Averages: vs Lead 6.0/10, vs top1-3 4.0/10. Gate >=7/10 both: FAIL.
Candidate v5 commit fd617ed. Opponent profiles h9-v3/opponent-profiles.md.
Criteria that fell v4 vs v3 (avg vs Lead): visual 1.0->0.25, completeness 0.5->0.25, value 0.75->0.5, ledger 0.75->0.5; P25-P75 rose 0->0.5.

# H9 opponent profiles (equal-depth, as recorded in team room)
Sources: Yuri seq 9252/9258 duel summary, Yua seq 9268 calibration brief, CEO seq 9271. Raw ballots from first duel were not archived (stated openly seq 9258); profiles below use only recorded numbers, no invented specifics.

## Candidate (Dusk Signal Radar v3, H9 revision)
Board 198, watchlist 40/40, ledger 198+416+144=758. Odds blind AUC 0.8643/Brier 0.1363, WF 0.7123/0.2157 (CEO bar blind>=0.83, WF>=0.70: PASS). Value miss blind 3.12x, WF 2.90x. FARM 106/THIN 37/SKIP 55, 9 costed steps, $5,000 ticket, 15% drop share. Frames: board+evidence-per-term+controls+ledger+dilution note; detail+nearest-TVL comparables+farm plan; FARM filter differentiated with median/best net/h. Deliverables complete in repo (board.json, dossier, data.js, VALIDATION, transcript bundle check ok).

## Opponent set A: Lead pattern (#2.202 recorded pattern)
Recorded duel result vs v2: 6.0 and 6.5/10 (avg 6.25). Recorded strengths vs candidate: odds walk-forward ~0.80 (vs 0.7123), farm economics, rank range. Other gate numbers not recorded in available room summary; treated as at least candidate-level on completeness/integrity (it is the reference pattern).

## Opponent set B: top 1-3 pattern
Recorded duel result vs v2: 3.5 and 4.0/10 (avg 3.75). Recorded strengths: odds WF ~0.80 class, farm economics, rank range, overall polish of top entries. Specific per-criterion numbers not recorded; profile depth limited to recorded summary, stated honestly.

## Criteria (10, 1 point each to winner, 0.5 tie)
1 Deliverable completeness 2 Board integrity/accounting 3 Odds held-out (blind+WF) 4 Value miss 5 Farm economics 6 Integrity evidence in frame 7 Range/P25-P75 presentation 8 Evidence transparency (per-term, dropped terms) 9 Visual differentiation/controls/detail depth 10 Ledger/watchlist accounting clarity
