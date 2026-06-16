import pandas as pd
from pathlib import Path
from minicli import command
import bluepysnap as bp
import analysis_neuro as an
from analysis_neuro import features
import matplotlib.pyplot as plt
import h5py as h5
import seaborn as sns
import numpy as np
import blueetl_core
from tqdm import tqdm

siegle_osi = pd.read_parquet("~/analysis-neuro/siegle_tf4.parquet", engine='fastparquet')
siegle_osi = siegle_osi[siegle_osi[an.terms.REGION] == 'VISp']
siegle_osi = siegle_osi[~siegle_osi[an.terms.LAYER].isna()]
siegle_osi[an.terms.LAYER] = ['L6' if 'L6' in l else l for l in siegle_osi[an.terms.LAYER]]
siegle_osi[an.terms.LAYER] = ['L23' if l in ['L2', 'L3'] else l for l in siegle_osi[an.terms.LAYER]]


def load_billeh_data(dirpath):
    """Load node and edge info for allen institute model.
    
    Loads only L23 excitatory neurons from within column radius.
    """
    nodepath = dirpath / 'network/v1_nodes.h5'
    with h5.File(nodepath) as nf:
        all_nodes = pd.DataFrame({**nf['nodes']['v1']['0']})
        all_nodes['node_type_id'] = nf['nodes']['v1']['node_type_id']
    column = all_nodes[
        np.linalg.norm(all_nodes[['x', 'z']].values, axis=1) < 300
    ]

    node_types = pd.read_csv(dirpath / 'network/v1_node_types.csv', sep=' ', index_col=0)
    column[['ei', 'layer', 'pop_name']] = node_types[['ei', 'layer', 'pop_name']].loc[column['node_type_id']].values
    return column

allen_nodes = load_billeh_data(Path("/work/lnmc/visual_cortex/allen_point"))
allen_nodes[an.terms.SPIKING_CLASS] = ['FS' if 'Pvalb' in pn else 'RS' for pn in allen_nodes['pop_name']]
allen_nodes[an.terms.REGION] = 'VISp'
if not Path("allen_rates.parquet").exists():
    allen_rates = []
    for ratefile in tqdm(list(Path("/work/lnmc/visual_cortex/allen_point/simulations").glob("*driftingGratings*.txt"))):
        spikes = pd.read_csv(ratefile, sep=' ', header=None)
        spikes = spikes[spikes[0] > 500]
        rate = spikes.groupby(1)[0].count().reindex(allen_nodes.index, fill_value=0.) / 2.5
        allen_rates.append(pd.DataFrame({
            an.terms.FIRING_RATE: rate.fillna(0),
            an.terms.SPIKING_CLASS: allen_nodes[an.terms.SPIKING_CLASS],
            an.terms.LAYER: allen_nodes[an.terms.LAYER],
            an.terms.CELL_ID: allen_nodes.index,
            an.terms.REGION: 'VISp',
            an.terms.STIM_ORIENTATION: float(str(ratefile).split("_ori")[1].split('_')[0])
        }))
    allen_rates = pd.concat(allen_rates)
    allen_rates.to_parquet('allen_rates.parquet')
allen_rates = pd.read_parquet('allen_rates.parquet')

print(allen_rates)

# in retrospect, should I have left these as average firing rates?

def multihist(thalamocortical: Path, full: Path, output: Path):
    """Create histogram plots comparing two models to the data"""
    output.mkdir(exist_ok=True)
    tc_rates = pd.read_parquet(thalamocortical / 'rates_tf4.parquet')
    tc_rates = tc_rates[tc_rates['temporal frequency (Hz)'] == 4]
    tc_rates = tc_rates[tc_rates['pop'] == 'VISp_neurons']
    full_rates = pd.read_parquet(full / 'rates_tf4.parquet')
    full_rates = full_rates[full_rates['pop'] == 'VISp_neurons']
    (output / 'paths.txt').write_text(f'"thalamocortical": {str(thalamocortical)}\n, "full": {str(full)}')
    tc_relrates = _group_and_relativize(tc_rates).reset_index()
    full_relrates = _group_and_relativize(full_rates).reset_index()
    shuffled = _shuffle(full_rates)
    shf_relrates = _group_and_relativize(shuffled).reset_index()
    node_props = bp.Circuit(thalamocortical / 'circuit_config.json').nodes['VISp_neurons'].get()
    node_props[an.terms.LAYER] = [f'L{layer}' for layer in node_props['layer']]
    node_props[an.terms.LAYER] = ['L23' if l in ['L2', 'L3'] else l for l in node_props[an.terms.LAYER]]
    node_props[an.terms.SPIKING_CLASS] = ['FS' if 'Pvalb' in mc else 'RS' for mc in node_props['mclass']]
    tc_osi = _osi(tc_relrates, node_props).assign(**{an.terms.DATASET: 'thalamocortical'})
    full_osi = _osi(full_relrates, node_props).assign(**{an.terms.DATASET: 'full'})
    shf_osi = _osi(shf_relrates, node_props).assign(**{an.terms.DATASET: 'control'})
    allen_relrates = _group_and_relativize(allen_rates).reset_index()
    allen_osi = _osi(allen_relrates, allen_nodes).assign(**{an.terms.DATASET: 'Billeh2020'})
    combined = pd.concat([siegle_osi, tc_osi, full_osi, shf_osi, allen_osi])
    compare = [
        ('thalamocortical', 'full'), 
        ('Siegle2021', 'full'),
        ('control', 'full'),
        ('Siegle2021', 'Billeh2020'),
        ('Billeh2020', 'full'),
        ('Siegle2021', 'control', 'thalamocortical'),
        ('Siegle2021', 'control', 'full'),
        ('Siegle2021', 'control', 'thalamocortical', 'full')
    ]
    palette = {
        'Siegle2021': 'tab:blue',
        'control': 'tab:gray',
        'thalamocortical': 'tab:orange',
        'Billeh2020': 'tab:orange',
        'full': 'tab:green',
    }
    zorder = {ds: i for i, ds in enumerate(palette)}
    bins = {
        'RS': np.linspace(0, 1, 20),
        'FS': np.linspace(0, 1, 10)
    }
    for dsets in compare:
        twodsets = combined.etl.q({an.terms.DATASET: dsets})
        #print((twodsets[an.terms.DATASET] == dset1).mean())
        #print((twodsets[an.terms.DATASET] == dset2).mean())
        #plt.clf()
        #plt.hist(twodsets[twodsets[an.terms.DATASET] == dset1][an.terms.ORIENTATION_SELECTIVITY], alpha=0.5, density=True)
        #plt.hist(twodsets[twodsets[an.terms.DATASET] == dset2][an.terms.ORIENTATION_SELECTIVITY], alpha=0.5, density=True)
        #plt.savefig(output / f'{dset1}-{dset2}-hist.png')
        #import pdb; pdb.set_trace()
        
        twodsets = twodsets[twodsets[an.terms.LAYER] != 'L1']
        spcls_to_ax = {'RS': 0, 'FS': 1}
        l_to_ax = {'L23': 0, 'L4': 1, 'L5': 2, 'L6': 3}
        fig, axes = plt.subplots(len(l_to_ax), 2, sharex=True, figsize=(12.8, 4.8))
        for spclass, data in twodsets.groupby(an.terms.SPIKING_CLASS):
            for layer, ldata in data.groupby(an.terms.LAYER):
                ax = axes[l_to_ax[layer], spcls_to_ax[spclass]]
                ax.set_yticks([])
                if spclass == 'RS':
                    ax.set_ylabel(layer)
                for dset, ldsd in ldata.groupby(an.terms.DATASET):
                    ax.hist(ldsd[an.terms.ORIENTATION_SELECTIVITY].values, alpha=0.5, color=palette[dset], density=True, bins=bins[spclass], zorder=zorder[dset])
                if layer == 'L23':
                    ax.set_title(spclass)
            axes[3, spcls_to_ax[spclass]].set_xlabel('OSI')
            #sns.violinplot(ax=ax, data=data, x=an.terms.LAYER, y=an.terms.ORIENTATION_SELECTIVITY, hue=an.terms.DATASET, split=True, palette=palette)
        plt.tight_layout()
        plt.savefig(output / f'{"-".join(dsets)}.png')

def _shuffle(data):
    return data.groupby('gid').apply(lambda df: df.assign(**{an.terms.FIRING_RATE: df[an.terms.FIRING_RATE][np.random.permutation(df.index)].values})).reset_index(drop=True)

def _group_and_relativize(tc_rates):
    """get mean firing rates per orientation and subtract the minimum-mean rate from them"""
    tc_means = tc_rates.groupby([an.terms.CELL_ID, an.terms.STIM_ORIENTATION])[an.terms.FIRING_RATE].mean()
    tc_mins = tc_means.reset_index().groupby(an.terms.CELL_ID)[an.terms.FIRING_RATE].min()
    return tc_means - tc_mins.loc[tc_means.index.get_level_values(0)].values


def _osi(rates, node_props):
    rates = rates.groupby([an.terms.CELL_ID, an.terms.STIM_ORIENTATION])[an.terms.FIRING_RATE].mean().reset_index()
    values = features.g_OSI_signal(rates[an.terms.FIRING_RATE], rates[an.terms.STIM_ORIENTATION], rates[an.terms.CELL_ID])
    celldata = node_props.loc[values.index, [an.terms.LAYER, an.terms.SPIKING_CLASS, an.terms.REGION]]
    celldata[an.terms.ORIENTATION_SELECTIVITY] = values
    return celldata


command(multihist)