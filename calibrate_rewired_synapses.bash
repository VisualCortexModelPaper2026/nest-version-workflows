pushd ~/synaptic_physiology
srun --pty --qos=hugemem --partition=hugemem --time=2:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python ~/synaptic_physiology/compare.py /work/lnmc/visual_cortex/VISp/nest-rewired/fixed_circuit_config.json
popd
pushd nest-version/synapse-calibration
ln -s ../receptive_fields_blurred_5_degrees.parquet .
ln -s ../receptive_fields_normalized_5_degrees.parquet .
ln -s ../lgn .
ln -s ../node_sets.json .
popd
srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python structural_validations.py nest-rewired/synapse-calibration/comparison-validations nest-rewired/fixed_circuit_config.json nest-rewired/synapse-calibration/circuit_config.json


