import pandas as pd
from pathlib import Path
from analysis_neuro.features import g_OSI_signal
import bluepysnap as bp
import numpy as np
from tqdm import tqdm
import sys
fp = Path(sys.argv[1])
out = []
for sim in tqdm(list((fp / 'simulations/drifting_grating/').glob('*tf4*/*/measurements.parquet'))):
    data = pd.read_parquet(sim, engine='fastparquet')
    data = data[data['times'] > 500]
    out.append(pd.DataFrame({'sim': str(sim), **data.groupby('node_id')[['g_1', 'g_2']].mean()}))
data = pd.concat(out)

data['ori'] = [float(s.split('ori')[1].split('_')[0]) for s in data['sim']]

osig1 = g_OSI_signal(data['g_1'], data['ori'], data.index)
osig2 = g_OSI_signal(data['g_2'], data['ori'], data.index)
print(osig1.mean(), osig2.mean())


nodes = bp.Circuit(fp / 'circuit_config.json').nodes['VISp_neurons'].get('SM-center-300um')
nodes
l4exc = nodes[nodes['mclass'] == 'L4_EXC'].index
datal4 = data[np.isin(data.index, l4exc)]

datal4 = data[np.isin(data.index, l4exc)]
data['l4?'] = np.isin(data.index, l4exc)
data.to_parquet(Path(sys.argv[1]) / 'conductance_data.parquet')
l4e = datal4['g_1'].mean() * 70
print(l4e, 'pA exc current at -70mV')
print(46 / l4e, 'fraction thalamocortical')