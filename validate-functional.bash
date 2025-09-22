CIRCUIT_CONFIG=$1
DIR=$(dirname "$CIRCUIT_CONFIG")

source ~/bluebrain-models/.venv/bin/activate
srun --pty --qos=bigmem --partition=bigmem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python functional_validations.py $DIR/validations $CIRCUIT_CONFIG
sleep 3m
sleep 5h

srun --pty --qos=bigmem --partition=bigmem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python functional_validations.py $DIR/validations $CIRCUIT_CONFIG
