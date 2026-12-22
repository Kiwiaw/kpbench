#!/bin/bash
# laptop side, one command for the SUB1 candidate-14 read (T95): fetch the inlier rows from Euler into a scratch results dir
# (never into results/runs) and score them with the frozen scorer. Needs the ETH VPN. Usage: bash euler/fetch_cand14.sh [100|400|all]
# Row files the read needs (31 flight files each, from kpbench.run --save-picks --save-inliers --tag inl):
#   K100 (held item Qx-sub1-cand14-k100, 8.3 GPU-h [P]):  raco_dpp0.5_K100_same_lg_inl  raco_grid_K100_same_lg_inl  raco_sd_K100_same_lg_inl
#   K400 (held item Qx-sub1-cand14-k400, 20.7 GPU-h [P]): raco_dpp0.5_K400_same_lg_inl  raco_grid_K400_same_lg_inl  raco_sd_K400_same_lg_inl
#   K200 (Qx-sub1-cand14-k200) is information only and is not fetched here.
# Labels: results/labels/<flight>.json (already on the laptop for the 31 board flights).
set -euo pipefail
cd "$(dirname "$0")/.."
ssh -o ConnectTimeout=5 -o BatchMode=yes euler true || { echo "VPN off: nothing fetched"; exit 1; }
OUT=results/sub1/cand14_rows; LEG=${1:-all}
for K in 100 400; do
  [ "$LEG" = all ] || [ "$LEG" = "$K" ] || continue
  ids=""
  for p in dpp0.5 grid sd; do
    rid=raco_${p}_K${K}_same_lg_inl
    n=$(ssh euler "ls ~/kpbench/results/runs/$rid/*.json.gz 2>/dev/null | wc -l")
    [ "$n" = 31 ] || { echo "$rid: $n of 31 flight files on Euler -> K$K leg not scored"; ids=""; break; }
    rm -rf "$OUT/runs/$rid"; mkdir -p "$OUT/runs/$rid"
    ssh euler "cd ~/kpbench/results/runs/$rid && tar czf - ." | tar xzf - -C "$OUT/runs/$rid"; ids="$ids $rid"
  done
  [ -n "$ids" ] || continue
  python tools/sub1_cand14_score.py --res "$OUT" --K "$K" $ids | tee "$OUT/score_K$K.txt"
done
