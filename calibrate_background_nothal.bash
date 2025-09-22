
CIRCUIT_CONFIG=$1
THALDIR=/work/lnmc/visual_cortex/VISp/nest-version/synapse-calibration/thal-only
echo $THALDIR/background-scan/optimal_per_type.json
python ~/background-calibration/scan_compensation.py create $CIRCUIT_CONFIG $THALDIR/background-scan/optimal_per_type.json

echo "time to sleep"
sleep 3m
sleep 5h

python ~/background-calibration/scan_compensation.py evaluate $CIRCUIT_CONFIG $(dirname "$CIRCUIT_CONFIG")/background-scan/optimal_per_type.json

