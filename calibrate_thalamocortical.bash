
srun --pty --qos=hugemem --partition=hugemem --time=1:00:00 --cpus-per-task=2 ~/bluebrain-models/.venv/bin/python ~/calibrate_circuit/calibrate_thalamocortical.py nest-version/fixed_circuit_config.json
pushd nest-version/thalamocortical-calibration
ln -s ../receptive_fields_blurred_5_degrees.parquet .
ln -s ../receptive_fields_normalized_5_degrees.parquet .
ln -s ../node_sets.json .
popd

sleep 2h && srun --pty --qos=hugemem --partition=hugemem --time=1:00:00 --cpus-per-task=2 ~/bluebrain-models/.venv/bin/python ~/calibrate_circuit/calibrate_thalamocortical.py nest-version/fixed_circuit_config.json


srun --pty --qos=hugemem --partition=hugemem --time=1:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python thalamocortical_validations.py nest-version/thalamocortical-calibration/check nest-version/fixed_circuit_config.json nest-version/thalamocortical-calibration/circuit_config.json
