import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import nest

spiketimes = [1, 101, 201, 301, 401]
def setup(params):
    nest.ResetKernel()
    src = nest.Create('spike_train_injector')
    src.spike_times = spiketimes
    tgt = nest.Create('glif_cond')
    syn = nest.Connect(src, tgt, 'one_to_one', {'synapse_model': 'tsodyks_synapse', 'receptor_type': 1, **params}, return_synapsecollection=True)
    mm = nest.Create('multimeter', params={'interval': 0.25, 'record_from': ['g_1', 'V_m']})
    nest.Connect(mm, tgt, 'one_to_one')
    return syn, mm


def run(params, mm):
    nest.Simulate(np.max(spiketimes) + 50)
    df = pd.DataFrame(mm.get()['events'])
    plt.plot(df['times'], df['g_1'])
    plt.savefig('toy_with_synmodel.png')
    plt.clf()
    init = df[df['times'] < spiketimes[1]]['g_1'].max()
    second = df[df['times'] > spiketimes[1]]['g_1'].max()
    ppr = second/init
    print(ppr)
    return df

def rel_amps(df):
    windows = spiketimes + [100000]
    amps = np.array([
        df[np.logical_and(
            df['times'] > windows[i],
            df['times'] < windows[i+1]
        )]['g_1'].max()
        for i in range(len(spiketimes))
    ])
    return amps / amps[0]
    

# from kloc et al. 2014
exc_ratios = 1, .635, .5, .415, .367
inh_ratios = 1, .42, .299, .207, 1.74

def predict(params):
    return rel_amps(run({}, setup({'U': params[0], 'tau_rec': params[1], 'tau_fac': params[2]})[1]))

default_bounds = [(0, 1), (0.1, 2000), (0.1, 2000)]
def opt_to(targets, bounds=default_bounds):
    targets = np.array(targets)
    def meansquerr(params):
        model = predict(params)
        return ((model - targets)**2).mean()
    return optimize.differential_evolution(meansquerr, bounds=bounds)


def opt_and_check(targets, name='exc', bounds=default_bounds):
    res = opt_to(targets, bounds=bounds)
    plt.plot(targets)
    plt.plot(predict(res.x))
    plt.savefig(f'{name}-ppr.png')
    plt.clf()
    return res

exc = opt_and_check(exc_ratios, 'exc')
inh = opt_and_check(inh_ratios, 'inh')


# inh optimization failed repeatedly, had to hand-tune
inh_params = {'U': 0.75, 'tau_rec': 800, 'tau_fac': 270}
exc_params = {key: float(value) for key, value in zip(['U', 'tau_rec', 'tau_fac'], exc.x)}

import json
from pathlib import Path
Path('lgd-to-pv.json').write_text(json.dumps(inh_params))
Path('lgd-to-exc.json').write_text(json.dumps(exc_params))
