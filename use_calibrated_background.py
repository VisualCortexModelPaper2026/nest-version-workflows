import pandas as pd
from sonata_writer.write_sonata import write_edges, write_nodes
import json
from pathlib import Path
import h5py as h5
import numpy as np


CONDUCTANCE_COEFFICIENT = json.loads(
    Path('/home/dictus/background-calibration/conductance_coefficient.json').read_text())['cond/weight']
subdir = Path("nest-rewired/synapse-calibration/ephys_sorted/bkg-calibrated")
subdir.mkdir(exist_ok=True)
with h5.File("nest-rewired/synapse-calibration/ephys_sorted/per-cell-calibration/VISp_neurons.h5") as hf:
    g_by_node = np.array(hf['nodes']['VISp_neurons']['0']['f_b'])
    node_ids = np.array(hf['nodes']['VISp_neurons']['node_id'])
    
weight = pd.Series(g_by_node, index=node_ids) / CONDUCTANCE_COEFFICIENT

nf = subdir / 'longrange_neurons.h5'
ef = subdir / 'longrange_neurons__VISp_neurons__chemical_synapse.h5'
longrange_syns = pd.DataFrame(
    {'synapse_model': 'static_synapse', 'delay': 1, '@source_node': 0, '@target_node': weight.index, 'weight': weight, 'receptor_type': 1}
)

longrange_node = pd.DataFrame({
    'model_type': ['poisson_generator'],
    'rate': 1000,
})
write_nodes({'longrange_neurons': longrange_node}, nf)
write_edges({'longrange_neurons__VISp_neurons__chemical_synapse': longrange_syns}, ef)