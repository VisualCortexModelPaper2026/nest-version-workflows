from pathlib import Path
import bluepysnap as bp
import pandas as pd
import numpy as np

circuit_paths = [
    "/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/fully_calibrated/circuit_config.json",
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/thal-only/background-scan-new/fully_calibrated/circuit_config.json',
    "/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/ephys_sorted/fully_calibrated/circuit_config.json",
    "/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/ephys_sorted/background-scan-new/amp0.5/circuit_config.json",
    "/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/ephys_sorted/thal-only/background-scan-new/fully_calibrated/circuit_config.json",
    "/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/ephys_sorted/bkg-calibrated/circuit_config.json",
    #'/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/allenlike_nodes/ephys_sorted/fully_calibrated/circuit_config.json',
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/background-scan-new/amp0.5/circuit_config.json',
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/thal-only/background-scan-new/fully_calibrated/circuit_config.json',
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/ephys_sorted/background-scan-new/amp0.6000000000000001/circuit_config.json',
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/ephys_sorted/exp_rheobase/fully_calibrated/circuit_config.json',
    '/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/ephys_sorted/exp_rheobase/thal-only/background-scan-new/fully_calibrated/circuit_config.json',
]

def coeffvar(rates):
    rates = np.array(rates)
    #rates = rates[rates > 0]
    mad = np.mean(np.abs(rates[:, np.newaxis] - rates))
    return mad / (rates.mean() * 2)
    #return rates.max() / rates.mean()

SSIZE = 5000

def dg_cv(rates_tf4):
    maxrates = rates_tf4.groupby('gid')['firing rate (Hz)'].max()
    return coeffvar(maxrates)

coeffvars = {}
coeffvars_dg = {}
for path in circuit_paths:
    path = Path(path)
    circ = bp.Circuit(path)
    nodes = circ.nodes['VISp_neurons'].get('SM-center-300um').sample(SSIZE)
    gray_sims = list(path.parent.glob("simulations/gray/*/*/output_spikes.parquet"))
    gray_spikes = pd.concat([pd.read_parquet(sim, engine='fastparquet') for sim in gray_sims])
    gray_spikes = gray_spikes[gray_spikes['population'] == 'VISp_neurons']
    gray_spikes = gray_spikes[gray_spikes['timestamps'] > 500]
    gray_rates = gray_spikes.groupby('node_ids')['timestamps'].count().reindex(nodes.index, fill_value=0)
    coeffvars[str(path)] = coeffvar(gray_rates)
    del gray_rates
    if (path.parent / 'rates_tf4.parquet').exists():
        rates_tf4 = pd.read_parquet(path.parent / 'rates_tf4.parquet')
        rates_tf4 = rates_tf4[np.isin(rates_tf4['gid'], nodes.index)]
        coeffvars_dg[str(path)] = dg_cv(rates_tf4)
        del rates_tf4

ars = pd.read_parquet('allen_rates.parquet')
samp = np.random.choice(ars['gid'].unique(), size=SSIZE)
ars = ars[np.isin(ars['gid'], samp)]
coeffvars_dg['allen'] = dg_cv(ars)

import json
print(json.dumps(coeffvars, indent=4))
print(json.dumps(coeffvars_dg, indent=4))