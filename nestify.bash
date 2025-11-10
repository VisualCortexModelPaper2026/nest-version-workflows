mkdir nest-version
srun --pty --qos=hugemem --partition=hugemem --time=1:00:00 --cpus-per-task=24 ~/bluebrain-models/.venv/bin/python ~/format_circuit/format_circuit.py sonata/circuit_config.json 'All' --output_dir 'nest-version'
pushd nest-version
ln -s ../sonata/receptive_fields_blurred_5_degrees.parquet .
ln -s ../sonata/receptive_fields_normalized_5_degrees.parquet .
popd
srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python structural_validations.py nest-version/comparison-validations sonata/circuit_config.json nest-version/circuit_config.json
