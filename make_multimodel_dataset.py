from pathlib import Path
import bluepysnap as bp
import pandas as pd
from tqdm import tqdm


models = {
    'original': 'nest-rewired/synapse-calibration/ephys_sorted/fully_calibrated/circuit_config.json',
    'per-cell': 'nest-rewired/synapse-calibration/ephys_sorted/bkg-calibrated/circuit_config.json',
    'thal-only': 'nest-rewired/synapse-calibration/ephys_sorted/thal-only/fully_calibrated/circuit_config.json',
    'no-thal': 'nest-rewired/synapse-calibration/ephys_sorted/no-thal/background-scan-new/amp0.8/circuit_config.json',
    'no-conns': 'nest-rewired/synapse-calibration/ephys_sorted/no-thal/thal-only/background-scan-new/fully_calibrated/circuit_config.json',
    'homothal': 'nest-rewired/synapse-calibration/ephys_sorted/TC-even/fully_calibrated/circuit_config.json',
    'homogenized': 'nest-rewired/synapse-calibration/ephys_sorted/TC-even/homogenized/fully_calibrated/circuit_config.json'
}

simpath = "simulations/gray/dims240x120/trial0/"
nodes = bp.Circuit(models['original']).nodes['VISp_neurons'].get('SM-center-300um')
data = []
for name, path in tqdm(models.items()):
    path = Path(path)
    sim = path.parent / simpath
    spikes = pd.read_parquet(sim / 'output_spikes.parquet', engine='fastparquet')
    spikes = spikes[spikes['population'] == 'VISp_neurons']
    spikes = spikes[spikes['timestamps'] > 500]
    thisdata = nodes.assign(
        rate=0,
    )
    nsp = spikes.groupby('node_ids')['timestamps'].count()
    nsp = nsp[nsp.index.intersection(thisdata.index)]
    thisdata.loc[nsp.index, 'rate'] += nsp / 2.5
    thisdata['active'] = thisdata['rate'] > 0
    thisdata['model'] = name
    data.append(thisdata)

data = pd.concat(data)
