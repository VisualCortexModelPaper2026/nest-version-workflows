
srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python ~/calibrate_thalamocortical/apply_thalamocortical_stp.py nest-version/fixed_circuit_config.json

srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=16 ~/bluebrain-models/.venv/bin/python ~/calibrate_thalamocortical/calibrate_thalamocortical.py nest-version/thal_stp_circuit_config.json
# wierd
sleep 1s
pushd nest-version/thalamocortical-calibration
ln -s ../receptive_fields_blurred_5_degrees.parquet .
ln -s ../receptive_fields_normalized_5_degrees.parquet .
ln -s ../lgn .
ln -s ../node_sets.json .
popd

sleep 60m && srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=16 ~/bluebrain-models/.venv/bin/python ~/calibrate_thalamocortical/calibrate_thalamocortical.py nest-version/thal_stp_circuit_config.json


srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python thalamocortical_validations.py nest-version/thalamocortical-calibration/check nest-version/thal_stp_circuit_config.json nest-version/thalamocortical-calibration/circuit_config.json

srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=16 ~/bluebrain-models/.venv/bin/python ~/calibrate_thalamocortical/calibrate_thalamocortical.py nest-version/thalamocortical-calibration/circuit_config.json
# wierd
sleep 1s
pushd nest-version/thalamocortical-calibration/thalamocortical-calibration
ln -s ../receptive_fields_blurred_5_degrees.parquet .
ln -s ../receptive_fields_normalized_5_degrees.parquet .
ln -s ../lgn .
ln -s ../node_sets.json .
popd

#srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=16 ~/bluebrain-models/.venv/bin/python ~/calibrate_thalamocortical/calibrate_thalamocortical.py nest-version/thalamocortical-calibration/circuit_config.json


#srun --pty --qos=bigmem --partition=bigmem --time=1:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python thalamocortical_validations.py nest-rewired/synapse-calibration/ephys_sorted/fully_calibrated/validations nest-rewired/synapse-calibration/ephys_sorted/circuit_config.json
