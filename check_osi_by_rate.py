import pandas as pd
import analysis_neuro as an
import bluebrain_models as bbm
import numpy as np
import matplotlib.pyplot as plt

"""
allrates = bbm.BBPCircuit('fully_calibrated/circuit_config.json', simulator='NEST').simulations.firing_rate(
    an.analyses.siegle_osi_2019.parameters[[an.terms.STIMULUS]].iloc[:1], 
    num_trials=3
)

allrates['pop'] = [gid[0] for gid in allrates['gid']]
allrates['gid'] = [g[1] for g in allrates['gid']]
allrates[['gid', 'pop', an.terms.FIRING_RATE, an.terms.TEMPORAL_FREQUENCY, an.terms.STIM_ORIENTATION]].to_parquet('rates_all.parquet')
"""
allrates = pd.read_parquet("rates_all.parquet")
allrates = allrates[allrates['pop'] == 'VISp_neurons']
osi = pd.read_csv("fully_calibrated/validations/siegle_osi_2019/measurements.csv"); osi = osi.drop_duplicates(['dataset', 'gid'])
osi['gid'] = np.int32(osi['gid'])
mosi = osi[osi['dataset'] == 'original'].set_index('gid')
cosi = mosi['orientation selectivity index'] - (osi[osi['dataset'] == 'control'].set_index('gid')['orientation selectivity index'])
max_frs = allrates.groupby('gid')[an.terms.FIRING_RATE].max()
plt.scatter(max_frs.loc[mosi.index].values, mosi[an.terms.ORIENTATION_SELECTIVITY])
plt.savefig('max_rate_vs_osi.png'); plt.clf()
plt.scatter(max_frs.loc[cosi.index].values, cosi)
plt.savefig('max_rate_vs_cosi.png'); plt.clf()
grpedcosi = cosi.groupby(pd.cut(max_frs, bins=[0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0, 16.0, 24.0, 32.0, 64, 128])).mean()
plt.plot([i.left for i in grpedcosi.index], grpedcosi.values); plt.savefig('cosi_by_maxfr.png'); plt.clf()


stim = an.analyses.siegle_osi_2019.parameters[an.terms.STIMULUS].iloc[0].df
stim_pointer = stim[stim[an.terms.TEMPORAL_FREQUENCY] == 4].pointer()

allratestf4 = bbm.BBPCircuit('fully_calibrated/circuit_config.json', simulator='NEST').simulations.firing_rate(pd.DataFrame({an.terms.STIMULUS: [stim_pointer]}), num_trials=10)
allratestf4['pop'] = [gid[0] for gid in allratestf4['gid']]
allratestf4['gid'] = [g[1] for g in allratestf4['gid']]
allratestf4[an.terms.TRIAL_ID] = [int(str(p).split('trial')[1]) for p in allratestf4['path']]
allratestf4[['gid', 'pop', an.terms.FIRING_RATE, an.terms.TEMPORAL_FREQUENCY, an.terms.STIM_ORIENTATION, an.terms.TRIAL_ID]].to_parquet('rates_tf4.parquet')

#allratestf4 = pd.read_parquet("rates_tf4.parquet")
allratestf4 = allratestf4[allratestf4['pop'] == 'VISp_neurons']
mositf4 = an.features.g_OSI_signal(allratestf4[an.terms.FIRING_RATE], np.float32(allratestf4[an.terms.STIM_ORIENTATION]), allratestf4[an.terms.CELL_ID])

allratestf4shf = allratestf4.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
shositf4 = an.features.g_OSI_signal(allratestf4shf[an.terms.FIRING_RATE], np.float32(allratestf4shf[an.terms.STIM_ORIENTATION]), allratestf4shf[an.terms.CELL_ID])

cositf4 = mositf4 / (shositf4 + mositf4)

intersection = cositf4.index.intersection(max_frs.index)
plt.scatter(max_frs.loc[intersection].values, cositf4[intersection].values)
plt.savefig('max_rate_vs_cosi_tf4.png'); plt.clf()

meancosi = {}
for ntrials in range(10):
    rates = allratestf4[
        allratestf4[an.terms.TRIAL_ID] < ntrials
    ]
    ratesshf = rates.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
    mosi = an.features.g_OSI_signal(rates[an.terms.FIRING_RATE], np.float32(rates[an.terms.STIM_ORIENTATION]), rates[an.terms.CELL_ID])
    shosi = an.features.g_OSI_signal(ratesshf[an.terms.FIRING_RATE], np.float32(ratesshf[an.terms.STIM_ORIENTATION]), ratesshf[an.terms.CELL_ID])
    cosi = mosi - shosi
    meancosi[ntrials] = cosi.mean()

print(meancosi)