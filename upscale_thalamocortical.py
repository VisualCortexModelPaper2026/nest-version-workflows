from sonata_writer.write_sonata import write_edges
import bluepysnap as bp
import sys
from pathlib import Path
from minicli import command

def scale(input_path: Path, scale: float=0.5):
    epo = bp.Circuit(input_path).edges['LGd_neurons__VISp_neurons__chemical_synapse']
    edges = epo.get(epo.ids(), properties=epo.property_names)
    edges['weight'] *= scale
    out_path = input_path.parent / f'thalamocortical-scaled-{scale}'
    print("making", out_path)
    out_path.mkdir(exist_ok=True)
    out_file = out_path / 'LGd_neurons__VISp_neurons__chemical_synapse.h5'
    write_edges({'LGd_neurons__VISp_neurons__chemical_synapse': edges}, out_file)

command(scale)