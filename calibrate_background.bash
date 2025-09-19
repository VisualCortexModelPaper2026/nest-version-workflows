CIRCUIT_CONFIG=$1

~/bluebrain-models/.venv/bin/python make_thal_only.py $CIRCUIT_CONFIG
THALDIR=$(dirname "$CIRCUIT_CONFIG")/thal-only

pushd $THALDIR
ln -s ../lgn lgn
ln -s ../node_sets.json .
popd

source ~/background-calibration/.venv/bin/activate

python ~/background-calibration/scan_compensation.py create $THALDIR/circuit_config.json background_all_ones.json

echo "Time to sleep"
sleep 3m
sleep 30m


python ~/background-calibration/scan_compensation.py evaluate $THALDIR/circuit_config.json $THALDIR/background-scan/optimal_per_type.json


python ~/background-calibration/scan_compensation.py create $CIRCUIT_CONFIG $THALDIR/background-scan/optimal_per_type.json

echo "time to sleep"
sleep 3m
sleep 5h

python ~/background-calibration/scan_compensation.py evaluate $CIRCUIT_CONFIG $(dirname "$CIRCUIT_CONFIG")/background-scan/optimal_per_type.json

