import pandas as pd
import matplotlib.pyplot as plt
import sys
from pathlib import Path
from tqdm import tqdm

circdir = Path(sys.argv[1])
spont = circdir / 'simulations' / 'gray' / 'dims240x120' / 'trial0' / 'output_spikes.parquet'
spontsp = pd.read_parquet(spont, engine='fastparquet')
spontsp = spontsp[spontsp['timestamps'] > 500]
visp_spont = spontsp[spontsp['population'] == 'VISp_neurons']


# THIS WILL BE USEFUL https://stackoverflow.com/questions/20057260/how-to-remove-gaps-between-subplots
for spf in tqdm(list((circdir / 'simulations' / 'drifting_grating').glob('*/*/output_spikes.parquet'))):
    spf = Path(spf)
    spikes = pd.read_parquet(spf, engine='fastparquet')
    spikes = spikes[spikes['timestamps'] > 500]
    visp_spikes = spikes[spikes['population'] == 'VISp_neurons']

    plt.hist(visp_spikes['timestamps'], bins=60, color='tab:green', label='grating')
    plt.hist(visp_spont['timestamps'], bins=60, color='tab:gray', alpha=0.9, label='spontaneous')
    plt.xlabel('time (ms)')
    plt.ylabel('num spikes')
    plt.legend()
    plt.tight_layout()
    plt.savefig(spf.parent / 'psth.png')
    plt.clf()
    print(len(visp_spikes), len(visp_spont))


