import pandas as pd
import bluepysnap as bp
import sys
from pathlib import Path
import numpy as np

l4pc = bp.Circuit('nest-rewired/circuit_config.json').nodes['VISp_neurons'].get('SM-center-300um')
l4pc = l4pc[l4pc['layer'] == '4']
l4pc = l4pc[l4pc['synapse_class'] == 'EXC']

for sim in sys.argv[1:]:
    msr = pd.read_parquet(Path(sim) / 'measurements.parquet', engine='fastparquet')
    msr = msr[np.isin(msr['node_id'], l4pc.index)]
    msr = msr[msr['times'] > 500]
    expi = msr['g_1'].mean() * -70
    print("TC fraction:", 46 / expi)