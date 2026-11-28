#!/bin/bash
# Take solid prove units one at a time. One-NOT 8-vertex units: run the generator's triage; if the
# root searches fit, stop and report (lease kept). Otherwise release as out_of_time and go on.
# Any other kind of unit: stop and report (lease kept).
cd /home/user/pequalnp-proofs; export PATH=$HOME/.elan/bin:$PATH PNP_MODEL=unknown
S=SCRATCH
LOG=$S/cycle.log; TRI=$S/triage.tsv
MAX=${1:-8}
HOLD="${HOLD:-L-meta-49545}"
for it in $(seq 1 $MAX); do
  out="$(tools/pnp.sh next --another --kind prove --level solid 2>&1)"; rc=$?
  echo "== $(date -u +%H:%M:%S) next rc=$rc" >> $LOG; echo "$out" | grep -v '^[0-9]*: ' | head -c 600 >> $LOG; echo >> $LOG
  if [ $rc = 120 ] || echo "$out" | grep -q '^STOP'; then echo "STOP from desk: $out"; exit 120; fi
  unit=$(echo "$out" | sed -n 's/^UNIT  *\(L-[a-z]*-[0-9]*\) .*/\1/p' | head -1)
  if [ -z "$unit" ]; then echo "no unit ($(echo "$out" | grep -v '^[0-9]*: ' | tail -1 | head -c 200)); waiting" >> $LOG; sleep 300; continue; fi
  # units already held with a finished proof: never triage or release them here
  case " $HOLD " in *" $unit "*) echo "desk offered held unit $unit again; stopping" | tee -a $LOG; exit 3;; esac
  case "$unit" in L-meta-8063|L-meta-4704|L-meta-9945) tools/pnp.sh release $unit missing_lemma >> $LOG 2>&1; rm -f lean/PEqualNP/Outside/L_meta_${unit#L-meta-}.lean; echo "== re-released $unit" >> $LOG; sleep 6; continue;; esac
  pro=$(python3 -c "import json,sys; print(json.load(open('.pnp/$unit.json'))['gap'].get('pr_open',0))" 2>/dev/null)
  if echo "$out" | grep -q 'Table 2: for the monotone six-input'; then
    echo "TABLE2 UNIT (lease held): $unit pr_open=$pro"; echo "$out" | grep -E '^UNIT|^TERMS|^LEASE' | head -c 900; exit 0
  fi
  if ! echo "$out" | grep -q 'one NOT gate saves nothing on edges'; then
    echo "OTHER UNIT (lease held): "; echo "$out" | grep -v '^[0-9]*: ' | head -c 2500; exit 0
  fi
  num=${unit#L-meta-}
  echo "== $unit pr_open=$pro" >> $LOG
  grep -q "L_meta_$num.lean" .git/info/exclude || echo "lean/PEqualNP/Outside/L_meta_$num.lean" >> .git/info/exclude
  ( while sleep 240; do tools/pnp.sh beat $unit >> $LOG 2>&1; done ) & bp=$!
  pre=$(cd $S/gen && timeout 900 python3 sopsize.py $num 2>/dev/null | tail -1)
  echo "== $unit $pre" >> $LOG
  if [ "$pre" = "SOP15 no" ]; then
    kill $bp 2>/dev/null
    printf '%s\t%s\t%s\n' "$unit" "$(echo "$out" | sed -n 's/^UNIT .*on edges \(.*\)$/\1/p' | head -1)" "no witness of at most 15 gates in sum-of-products shape; 16-gate searches are over the time limit" >> $TRI
    tools/pnp.sh release $unit out_of_time >> $LOG 2>&1; rm -f lean/PEqualNP/Outside/L_meta_$num.lean; sed -i "/L_meta_$num.lean/d" .git/info/exclude
    echo "== released $unit: $pre" >> $LOG; sleep 5; continue
  fi
  (cd $S/gen && python3 run_unit.py $num > $S/gen/run_$num.log 2>&1)
  if grep -q '^NOT FEASIBLE' $S/gen/run_$num.log; then
    (cd $S/gen && python3 feas2.py $num >> $S/gen/run_$num.log 2>&1)
  fi
  kill $bp 2>/dev/null
  res=$(grep -E '^FEASIBLE|^NOT FEASIBLE|^s > 15' $S/gen/run_$num.log | tail -1 | cut -c1-300)
  wit=$(grep -E '^witness size' $S/gen/run_$num.log | tail -1)
  rt1=$(grep -E '^rt1 \[\[' $S/gen/run_$num.log | tail -1 | cut -c1-140)
  edges=$(echo "$out" | sed -n 's/^UNIT .*on edges \(.*\)$/\1/p' | head -1)
  printf '%s\t%s\t%s\t%s\t%s\n' "$unit" "$edges" "$wit" "$rt1" "$res" >> $TRI
  if echo "$res" | grep -q '^FEASIBLE'; then
    echo "FEASIBLE UNIT (lease held): $unit"; tail -5 $S/gen/run_$num.log | cut -c1-300; exit 0
  fi
  if [ -z "$res" ]; then echo "PIPELINE FAILED on $unit (lease held)"; tail -15 $S/gen/run_$num.log | cut -c1-300; exit 2; fi
  tools/pnp.sh release $unit out_of_time >> $LOG 2>&1
  rm -f lean/PEqualNP/Outside/L_meta_$num.lean; sed -i "/L_meta_$num.lean/d" .git/info/exclude
  echo "== released $unit: $wit; $res" >> $LOG
  sleep 5
done
echo "cycle ended after $MAX units"; cat $TRI | cut -c1-260
