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
sleep 50m


srun --pty --time=30:00 --qos=bigmem --partition=bigmem python ~/background-calibration/scan_compensation.py evaluate $THALDIR/circuit_config.json $THALDIR/background-scan-new/optimal_per_type.json

sleep 1s
python ~/background-calibration/scan_compensation.py create $CIRCUIT_CONFIG $THALDIR/background-scan-new/optimal_per_type.json

echo "time to sleep"
sleep 3m
sleep 1h

srun --pty --time=30:00 --qos=bigmem --partition=bigmem  python ~/background-calibration/scan_compensation.py evaluate $CIRCUIT_CONFIG $(dirname "$CIRCUIT_CONFIG")/background-scan-new/optimal_per_type.json

