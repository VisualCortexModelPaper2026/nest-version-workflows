srun --pty --qos=hugemem --partition=hugemem --time=2:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python ~/background-calibration/sort_rheobase_by_cond.py nest-version/synapse-calibration/circuit_config.json
pushd nest-version/synapse-calibration/ephys_sorted
ln -s ../receptive_fields_blurred_5_degrees.parquet .
ln -s ../receptive_fields_normalized_5_degrees.parquet .
ln -s ../lgn .
popd
srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python structural_validations.py nest-version/synapse-calibration/ephys_sorted/comparison-validations nest-version/circuit_config.json nest-version/synapse-calibration/circuit_config.json
