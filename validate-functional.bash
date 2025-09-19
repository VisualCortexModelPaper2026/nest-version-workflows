CIRCUIT_CONFIG=$1

source ~/bluebrain-models/.venv/bin/activate
srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python functional_validations.py $CIRCUIT_CONFIG
sleep 3m
sleep 8h

srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python functional_validations.py $CIRCUIT_CONFIG
