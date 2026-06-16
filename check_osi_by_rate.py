import pandas as pd
import analysis_neuro as an
import bluebrain_models as bbm
import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path


base_dir = Path(sys.argv[1])
output_dir = base_dir / 'osi_figures'
output_dir.mkdir(exist_ok=True)

cmodel =  bbm.BBPCircuit(str(base_dir / 'circuit_config.json'), simulator='NEST')
neurons = cmodel._circuit.nodes['VISp_neurons'].get()

stim = an.analyses.siegle_osi_2019.parameters[an.terms.STIMULUS].iloc[0].df
stim_pointer = stim[stim[an.terms.TEMPORAL_FREQUENCY] == 4].pointer()
if not (base_dir / "rates_tf4.parquet").exists():
    allratestf4 = bbm.BBPCircuit(str(base_dir / 'circuit_config.json'), simulator='NEST').simulations.firing_rate(pd.DataFrame({an.terms.STIMULUS: [stim_pointer]}), num_trials=10)
    allratestf4['pop'] = [gid[0] for gid in allratestf4['gid']]
    allratestf4['gid'] = [g[1] for g in allratestf4['gid']]
    allratestf4[an.terms.TRIAL_ID] = [int(str(p).split('trial')[1]) for p in allratestf4['path']]
    allratestf4[['gid', 'pop', an.terms.FIRING_RATE, an.terms.TEMPORAL_FREQUENCY, an.terms.STIM_ORIENTATION, an.terms.TRIAL_ID]].to_parquet(base_dir / 'rates_tf4.parquet')


if not (base_dir / "rates_all.parquet").exists():
    allrates = cmodel.simulations.firing_rate(
        an.analyses.siegle_osi_2019.parameters[[an.terms.STIMULUS]].iloc[:1], 
        num_trials=3
    )

    allrates['pop'] = [gid[0] for gid in allrates['gid']]
    allrates['gid'] = [g[1] for g in allrates['gid']]
    allrates[['gid', 'pop', an.terms.FIRING_RATE, an.terms.TEMPORAL_FREQUENCY, an.terms.STIM_ORIENTATION]].to_parquet(base_dir / 'rates_all.parquet')

allrates = pd.read_parquet(base_dir / "rates_all.parquet")
allrates = allrates[allrates['pop'] == 'VISp_neurons']
osi = pd.read_csv(base_dir / "validations/siegle_osi_2019/measurements.csv"); osi = osi.drop_duplicates(['dataset', 'gid'])
osi['gid'] = np.int32(osi['gid'])
mosi = osi[osi['dataset'] == 'original'].set_index('gid')
cosi = mosi['orientation selectivity index'] - (osi[osi['dataset'] == 'control'].set_index('gid')['orientation selectivity index'])
"""
max_frs = allrates.groupby('gid')[an.terms.FIRING_RATE].max()
col = cmodel._circuit.nodes['VISp_neurons'].get('SM-center-300um')
col['maxfr'] = 0 
col_active = max_frs.index.intersection(col.index)
col.loc[col_active, 'maxfr'] = max_frs[col_active]
col['active'] = col['maxfr'] > 0
print("Fraction active:", col['active'].mean())
print(col.groupby('mclass')['active'].mean())
plt.hist(max_frs, bins=40); plt.savefig(output_dir / 'maxrates.png'); plt.clf()

plt.scatter(max_frs.loc[mosi.index].values, mosi[an.terms.ORIENTATION_SELECTIVITY])
plt.savefig(output_dir / 'max_rate_vs_osi.png'); plt.clf()
plt.scatter(max_frs.loc[cosi.index].values, cosi)
plt.savefig(output_dir / 'max_rate_vs_cosi.png'); plt.clf()
grped = cosi.groupby(pd.cut(max_frs, bins=[0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 16.0, 24.0, 32.0, 64]))
grpedcosi = grped.mean()
plt.xlabel('max rate (Hz)')
plt.ylabel('$OSI_{model} - OSI_{control}$')

plt.errorbar([(i.left + i.right) / 2 for i in grpedcosi.index], grpedcosi.values, yerr=grped.std()/10, color='black'); plt.savefig(output_dir / 'cosi_by_maxfr.png'); plt.clf()

grpedcosi = cosi.groupby(pd.cut(neurons['V_th'], bins=30)).mean()
plt.xlabel('max rate (Hz)')
plt.ylabel('$OSI_{model} - OSI_{control}$')
plt.plot([i.left for i in grpedcosi.index], grpedcosi.values); plt.savefig(output_dir / 'cosi_by_vth.png'); plt.clf()

ok_range = np.logical_and(max_frs > 0.5, max_frs < 10)
print(ok_range.mean(), "FRACTON OK FR")
ok_fr = max_frs[ok_range].index
ok_osi = osi[np.isin(osi['gid'], ok_fr)]

query =  {'layer': 'L4', 'spiking class': 'RS'}
experiment = pd.read_csv(base_dir / "validations/siegle_osi_2019/measurements.csv").etl.q({'dataset': 'Siegle2019', **query})
plt.clf()
plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.8, density=True, label='experiment')
plt.hist(osi.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.8, density=True, label='control')
plt.hist(osi.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
plt.legend()
plt.xlabel('OSI')
plt.ylabel('density')
plt.savefig(output_dir / 'osi-all.png')

plt.clf()
plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.8, density=True, label='experiment')
plt.hist(ok_osi.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.8, density=True, label='control')
plt.hist(ok_osi.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
plt.legend()
plt.xlabel('OSI')
plt.ylabel('density')
plt.savefig(output_dir / 'ok-frs-only.png')
"""

allratestf4 = pd.read_parquet(base_dir / "rates_tf4.parquet")
allratestf4 = allratestf4[allratestf4['pop'] == 'VISp_neurons']
mositf4 = an.features.g_OSI_signal(allratestf4[an.terms.FIRING_RATE], np.float32(allratestf4[an.terms.STIM_ORIENTATION]), allratestf4[an.terms.CELL_ID])

allratestf4shf = allratestf4.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
shositf4 = an.features.g_OSI_signal(allratestf4shf[an.terms.FIRING_RATE], np.float32(allratestf4shf[an.terms.STIM_ORIENTATION]), allratestf4shf[an.terms.CELL_ID])

cositf4 = mositf4 - shositf4

plt.clf()
plt.hist(mositf4, bins=np.linspace(0, 1, 50), alpha=0.8, label='original')
plt.hist(shositf4, bins=np.linspace(0, 1, 50), alpha=0.8, label='control')
plt.savefig(output_dir / 'osi_tf4.png')
plt.clf()


max_frs = allratestf4.groupby(['gid', an.terms.STIM_ORIENTATION])[an.terms.FIRING_RATE].mean().reset_index().groupby('gid')[an.terms.FIRING_RATE].max()
intersection = cositf4.index.intersection(max_frs.index)
plt.scatter(max_frs.loc[intersection].values, cositf4[intersection].values)
plt.savefig(output_dir / 'max_rate_vs_cosi_tf4.png'); plt.clf()


plt.clf()
plt.xlabel('max rate (Hz)')
#plt.ylabel('$OSI_{model} - OSI_{control}$')
plt.xscale('log', base=10)
plt.yscale('log', base=10)
bn = np.logspace(-1, 2, num=20)#[0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0, 16.0, 24.0, 32.0, 64]
grped = cositf4.groupby(pd.cut(max_frs, bins=bn), observed=True)
grpedcosi = grped.mean()
#plt.plot([i.left for i in grpedcosi.index], grpedcosi.values); plt.savefig(output_dir / 'cositf4_by_maxfr.png'); plt.clf()
grpedosi = mositf4.groupby(pd.cut(max_frs, bins=bn), observed=True).mean()
grpedshosi = shositf4.groupby(pd.cut(max_frs, bins=bn), observed=True).mean()
plt.plot([(i.left + i.right) / 2 for i in grpedosi.index], grpedosi.values, color='tab:blue', label='model')
plt.plot([(i.left + i.right) / 2 for i in grpedshosi.index], grpedshosi.values, color='tab:gray', label='control')
plt.errorbar([(i.left + i.right) / 2 for i in grpedcosi.index], grpedcosi.values, yerr=grped.std()/10, color='black', label='difference')
plt.legend()
#plt.ylim(0, (grpedcosi.max() + grped.std()/10).max())
plt.savefig(output_dir / 'cosi_by_maxfr_tf4.png'); plt.clf()


plt.clf()
frs_ok = max_frs[(max_frs > 0) & (max_frs < 10)]
plt.hist(mositf4.loc[frs_ok.index], bins=np.linspace(0, 1, 50), alpha=0.8, label='original')
plt.hist(shositf4.loc[frs_ok.index], bins=np.linspace(0, 1, 50), alpha=0.8, label='control')
plt.savefig(output_dir / 'osi_tf4_okonly.png')
plt.clf()
"""
meancosi = {}
meanosi = {}
meanshosi = {}
for ntrials in range(10):
    rates = allratestf4[
        allratestf4[an.terms.TRIAL_ID] < ntrials
    ]
    ratesshf = rates.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
    mosi = an.features.g_OSI_signal(rates[an.terms.FIRING_RATE], np.float32(rates[an.terms.STIM_ORIENTATION]), rates[an.terms.CELL_ID])
    shosi = an.features.g_OSI_signal(ratesshf[an.terms.FIRING_RATE], np.float32(ratesshf[an.terms.STIM_ORIENTATION]), ratesshf[an.terms.CELL_ID])
    cosi = mosi - shosi
    meanosi[ntrials] = mosi.mean()
    meanshosi[ntrials] = shosi.mean()
    meancosi[ntrials] = cosi.mean()

print(meanosi)
print(meancosi)
plt.clf()
plt.plot(meanshosi.keys(), meanshosi.values())
plt.plot(meanosi.keys(), meanosi.values())
plt.savefig(output_dir / 'osi-by-nsamples.png')
plt.clf()

plt.plot(meancosi.keys(), meancosi.values())
plt.savefig(output_dir / 'cosi-by-nsamples.png')
plt.clf()
"""

ok_fr = max_frs[np.logical_and(max_frs > 1.0, max_frs < 5)].index
ositf4 = osi[np.isin(osi['gid'], mositf4.index)]
ositf4.loc[ositf4['dataset'] == 'original', an.terms.ORIENTATION_SELECTIVITY] = mositf4.loc[ositf4.loc[ositf4['dataset'] == 'original', 'gid']].values
ositf4.loc[ositf4['dataset'] == 'control', an.terms.ORIENTATION_SELECTIVITY] = shositf4.loc[ositf4.loc[ositf4['dataset'] == 'control', 'gid']].values
ok_osi = ositf4[np.isin(ositf4['gid'], ok_fr)]

for l in ['L3', 'L4', 'L5', 'L6']:
    query = {an.terms.SPIKING_CLASS: 'RS', an.terms.LAYER: l}
    experiment = pd.read_csv(base_dir / "validations/siegle_osi_2019/measurements.csv").etl.q({'dataset': 'Siegle2019', **query})
    plt.clf()
    plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=1.0, density=True, label='experiment')
    plt.hist(ositf4.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='control')
    plt.hist(ositf4.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
    plt.legend()
    plt.savefig(output_dir / f'osicomp-tf4-{l}.png')
    plt.clf()
    plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=1.0, density=True, label='experiment')
    plt.hist(ok_osi.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='control')
    plt.hist(ok_osi.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
    plt.legend()
    plt.savefig(output_dir / f'ok-frs-only-tf4-{l}.png')


sims = list((base_dir / 'simulations/gray/dims240x120/').glob('trial*/output_spikes.parquet'))
sponts = pd.concat([
    pd.read_parquet(pqf, engine='fastparquet') for pqf in 
    sims
])

sponts = sponts[sponts['timestamps'] > 500]
sponts = sponts[sponts['population'] == 'VISp_neurons']
sponts_nsp = sponts.groupby('node_ids')['timestamps'].count()
sponts_rates = sponts_nsp / (2.5 * len(sims))

sponts_rates = sponts_rates.reindex(allratestf4['gid'].unique(), fill_value=0)
allratestf4[an.terms.FIRING_RATE] -= sponts_rates[allratestf4['gid']].values
negfr = allratestf4[an.terms.FIRING_RATE] < 0

allratestf4.loc[negfr.values, an.terms.FIRING_RATE] = 0


output_dir = output_dir / 'spont-subtracted'
output_dir.mkdir(exist_ok=True)

mositf4 = an.features.g_OSI_signal(allratestf4[an.terms.FIRING_RATE], np.float32(allratestf4[an.terms.STIM_ORIENTATION]), allratestf4[an.terms.CELL_ID])

allratestf4shf = allratestf4.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
shositf4 = an.features.g_OSI_signal(allratestf4shf[an.terms.FIRING_RATE], np.float32(allratestf4shf[an.terms.STIM_ORIENTATION]), allratestf4shf[an.terms.CELL_ID])

cositf4 = mositf4 - shositf4

plt.clf()
plt.hist(mositf4, bins=np.linspace(0, 1, 50), alpha=0.8, label='original')
plt.hist(shositf4, bins=np.linspace(0, 1, 50), alpha=0.8, label='control')
plt.savefig(output_dir / 'osi_tf4.png')
plt.clf()


max_frs = allratestf4.groupby('gid')[an.terms.FIRING_RATE].max()
intersection = cositf4.index.intersection(max_frs.index)
plt.scatter(max_frs.loc[intersection].values, cositf4[intersection].values)
plt.savefig(output_dir / 'max_rate_vs_cosi_tf4.png'); plt.clf()

grpedcosi = cositf4.groupby(pd.cut(max_frs, bins=[0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0, 16.0, 24.0, 32.0, 64, 128])).mean()
plt.plot([i.left for i in grpedcosi.index], grpedcosi.values); plt.savefig(output_dir / 'cositf4_by_maxfr.png'); plt.clf()

plt.clf()
frs_ok = max_frs[(max_frs > 0) & (max_frs < 10)]
plt.hist(mositf4.loc[frs_ok.index], bins=np.linspace(0, 1, 50), alpha=0.8, label='original')
plt.hist(shositf4.loc[frs_ok.index], bins=np.linspace(0, 1, 50), alpha=0.8, label='control')
plt.savefig(output_dir / 'osi_tf4_okonly.png')
plt.clf()

meancosi = {}
meanosi = {}
meanshosi = {}
for ntrials in range(10):
    rates = allratestf4[
        allratestf4[an.terms.TRIAL_ID] < ntrials
    ]
    ratesshf = rates.groupby('gid').apply(lambda df: df.assign(**{'firing rate (Hz)': df['firing rate (Hz)'][np.random.permutation(df.index)].values}))
    mosi = an.features.g_OSI_signal(rates[an.terms.FIRING_RATE], np.float32(rates[an.terms.STIM_ORIENTATION]), rates[an.terms.CELL_ID])
    shosi = an.features.g_OSI_signal(ratesshf[an.terms.FIRING_RATE], np.float32(ratesshf[an.terms.STIM_ORIENTATION]), ratesshf[an.terms.CELL_ID])
    cosi = mosi - shosi
    meanosi[ntrials] = mosi.mean()
    meanshosi[ntrials] = shosi.mean()
    meancosi[ntrials] = cosi.mean()

print(meanosi)
print(meancosi)
plt.clf()
plt.plot(meanshosi.keys(), meanshosi.values())
plt.plot(meanosi.keys(), meanosi.values())
plt.savefig(output_dir / 'osi-by-nsamples.png')
plt.clf()

plt.plot(meancosi.keys(), meancosi.values())
plt.savefig(output_dir / 'cosi-by-nsamples.png')
plt.clf()


ok_fr = max_frs[np.logical_and(max_frs > 1.0, max_frs < 5)].index
ositf4 = osi[np.isin(osi['gid'], mositf4.index)]
ositf4.loc[ositf4['dataset'] == 'original', an.terms.ORIENTATION_SELECTIVITY] = mositf4.loc[ositf4.loc[ositf4['dataset'] == 'original', 'gid']].values
ositf4.loc[ositf4['dataset'] == 'control', an.terms.ORIENTATION_SELECTIVITY] = shositf4.loc[ositf4.loc[ositf4['dataset'] == 'control', 'gid']].values
ok_osi = ositf4[np.isin(ositf4['gid'], ok_fr)]
for l in ['L3', 'L4', 'L5', 'L6']:
    query = {an.terms.SPIKING_CLASS: 'RS', an.terms.LAYER: l}
    experiment = pd.read_csv(base_dir / "validations/siegle_osi_2019/measurements.csv").etl.q({'dataset': 'Siegle2019', **query})
    plt.clf()
    plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=1.0, density=True, label='experiment')
    plt.hist(ositf4.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='control')
    plt.hist(ositf4.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
    plt.legend()
    plt.savefig(output_dir / f'osicomp-tf4-{l}.png')
    plt.clf()
    plt.hist(experiment[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=1.0, density=True, label='experiment')
    plt.hist(ok_osi.etl.q({'dataset': 'control', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='control')
    plt.hist(ok_osi.etl.q({'dataset': 'original', **query})[an.terms.ORIENTATION_SELECTIVITY], bins=np.linspace(0, 1, 50), alpha=0.6, density=True, label='model')
    plt.legend()
    plt.savefig(output_dir / f'ok-frs-only-tf4-{l}.png')

allratestf4.to_parquet(base_dir / "rates_tf4_spont_subtracted.parquet")