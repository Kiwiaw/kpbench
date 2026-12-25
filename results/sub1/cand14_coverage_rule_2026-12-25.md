# Candidate 14: addendum 5, coverage across pickers (written 2026-12-25 before the run; dispatch 18:25 SUB1, T95)

Why: the seed retest of 24 Dec scored 507 of 530 frames, for grid only. If the metric (log of the smallest pose-Hessian eigenvalue per
inlier) is undefined on many frames of one picker, rules 1-3 of the one-shot read (8.3 GPU-h per map setting) would compare different frames.

Run (clean worktree, committed code only): hospital/P041, 530 queries, K100, LightGlue, PnP seed 0, map setting `same`
(the setting of the held item; `ret10` / `past4` not run here), pickers grid, sd, dpp0.5, `--save-picks --save-inliers`, scratch results folder.
Script `tools/cand14_coverage.py` prints ONLY counts: frames scored per picker, frames scored under all three, unscored frames split
flat / not flat (flat = plane_frac >= 0.85). No value of the metric; nothing that relates the metric or its missingness to pose failure.
A frame is scored exactly as in `tools/sub1_cand14_score.py`: pose found, >= 4 inliers with depth, P > 0.

Missing-value rule (added to addenda 1-4, fixed now):
- unscored frames are dropped per run and counted per run id (as addendum 3);
- every rule that compares two or three pickers uses only the frames scored under ALL pickers of that comparison, and prints that count;
- no fill-in value for an unscored frame in any rule (the B = 0 fill of addendum 1 stays a labelled sensitivity line only).

KILL: any picker scored on < 90 % of the 530 frames (< 477), or frames scored under all three < 85 % (< 451) -> the K100 item is
NOT releasable until the missing-value handling is redesigned in a further addendum, before any real row.
