
CIRCUIT_CONFIG=$1
THALDIR=/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/thal-only
echo $THALDIR/background-scan/optimal_per_type.json
source ~/bluebrain-models/.venv/bin/activate

srun --pty --time=30:00 --qos=bigmem --partition=bigmem python ~/background-calibration/scan_compensation.py evaluate $THALDIR/circuit_config.json $THALDIR/background-scan-new/optimal_per_type.json

sleep 1s
python ~/background-calibration/scan_compensation.py create $CIRCUIT_CONFIG $THALDIR/background-scan-new/optimal_per_type.json

echo "time to sleep"
sleep 3m
sleep 1h

srun --pty --time=30:00 --qos=bigmem --partition=bigmem  python ~/background-calibration/scan_compensation.py evaluate $CIRCUIT_CONFIG $(dirname "$CIRCUIT_CONFIG")/background-scan-new/optimal_per_type.json

