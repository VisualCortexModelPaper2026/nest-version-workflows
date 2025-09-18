import json
from pathlib import Path
from minicli import command


def make_thal_only(circuit_config: Path):
    """Make a thal-only subdirectory with only thalamocortical connections"""
    thaldir = circuit_config.parent / 'thal-only'
    thaldir.mkdir(exist_ok=True)
    config = json.loads(circuit_config.read_text())
    newedges = [
        edges for edges in config['networks']['edges']
        if 'LGd_neurons__VISp_neurons__chemical_synapse' in edges['populations']
    ]
    config['networks']['edges'] = newedges
    config['manifest']['$BASE_DIR'] = '../'+config['manifest']['$BASE_DIR']
    (thaldir / 'circuit_config.json').write_text(json.dumps(config, indent=4))


command(make_thal_only)
