import pandas as pd
import bluepysnap as bp
from pathlib import Path
import sonata_writer
circuit_config = Path("nest-rewired/synapse-calibration/ephys_sorted/circuit_config.json")
tc = bp.Circuit(circuit_config).edges['LGd_neurons__VISp_neurons__chemical_synapse']

outsyns = []
for _, mclass in tc.target.get().groupby('mclass'):
    tgids = mclass.index
    syns = tc.afferent_edges(tgids, properties=list(tc.property_names))
    if len(syns) == 0:
        continue
    amp_per_node = syns.groupby('@target_node')['weight'].sum()
    mean = amp_per_node.mean()
    syns['weight'] /= amp_per_node.loc[syns['@target_node']].values
    syns['weight'] *= mean
    outsyns.append(syns)
outsyns = pd.concat(outsyns)
#outsyns['@source_node'] = outsyns['@source_node'].astype(int) # why is it neccessary?
newdir = circuit_config.parent / 'TC-even'
newdir.mkdir(exist_ok=True)
sonata_writer.write_edges(
    {'LGd_neurons__VISp_neurons__chemical_synapse': outsyns}, 
    newdir / 'LGd_neurons__VISp_neurons__chemical_synapse.h5')

