CIRCUIT_CONFIG=$1

~/bluebrain-models/.venv/bin/python make_thal_only.py $CIRCUIT_CONFIG
THALDIR=$(dirname "$CIRCUIT_CONFIG")/thal-only
pushd $THALDIR
ln -s ../lgn lgn
ln -s ../node_sets.json .
popd
~/background-calibration/.venv/bin/python ~/background-calibration/scan_compensation.py create $THALDIR/circuit_config.json "background_all_ones.json"
sleep 30m
~/background-calibration/.venv/bin/python ~/background-calibration/scan_compensation.py evaluate $THALDIR/circuit_config.json $THALDIR/background-compensation/optimal_per_type.json

~/background-calibration/.venv/bin/python ~/background-calibration/scan_compensation.py create $CIRCUIT_CONFIG/ $THALDIR/background-compensation/optimal_per_type.json
sleep 5h
~/background-calibration/.venv/bin/python ~/background-calibration/scan_compensation.py evaluate $CIRCUIT_CONFIG/ $CIRCUIT_CONFIG/../background-compensation/optimal_per_type.json

