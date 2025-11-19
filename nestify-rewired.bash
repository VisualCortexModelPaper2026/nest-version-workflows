mkdir nest-rewired
srun --pty --qos=hugemem --partition=hugemem --time=1:00:00 --cpus-per-task=24 ~/bluebrain-models/.venv/bin/python ~/format_circuit/format_circuit.py sonata/rewiring_by_mclass_NormalizedRFs/circuit_config.json 'All' --output_dir 'nest-rewired'
pushd nest-rewired
ln -s ../sonata/receptive_fields_blurred_5_degrees.parquet .
ln -s ../sonata/receptive_fields_normalized_5_degrees.parquet .
ln -s ../projections/LGd_neurons__VISp_neurons__chemical_synapse/os_2.5_sig_100/lgn_no_domains/ lgn
ln -s ../sonata/node_sets.json .
popd
srun --pty --qos=hugemem --partition=hugemem --time=4:00:00 --cpus-per-task=8 ~/bluebrain-models/.venv/bin/python structural_validations.py nest-rewired/comparison-validations sonata/rewiring_by_mclass_NormalizedRFs/circuit_config.json nest-rewired/circuit_config.json
