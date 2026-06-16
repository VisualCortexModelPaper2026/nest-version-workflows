import h5py as h5
import pandas as pd
import bluepysnap as bp
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def load_node_data(dirpath):
    """Load node and edge info for allen institute model.
    
    Loads only L23 excitatory neurons from within column radius.
    """
    nodepath = dirpath / 'network/v1_nodes.h5'
    with h5.File(nodepath) as nf:
        all_nodes = pd.DataFrame({**nf['nodes']['v1']['0']})
        all_nodes['node_type_id'] = nf['nodes']['v1']['node_type_id']
    column = all_nodes[
        np.linalg.norm(all_nodes[['x', 'z']].values, axis=1) < 150
    ]

    node_types = pd.read_csv(dirpath / 'network/v1_node_types.csv', sep=' ', index_col=0)
    column[['ei', 'layer', 'pop_name']] = node_types[['ei', 'layer', 'pop_name']].loc[column['node_type_id']].values
    return column

def load_edges(edgefile, popname, src, tgt):
    with h5.File(edgefile) as ef:
        grp = ef['edges'][popname]
        pathway = np.logical_and(
            np.isin(grp['source_node_id'], src),
            np.isin(grp['target_node_id'], tgt))
        return pd.DataFrame({
            '@source_node': grp['source_node_id'][pathway],
            '@target_node': grp['target_node_id'][pathway],
            'weight': grp['0']['syn_weight'][pathway]
        })

path = Path('../allen_point/')

col = load_node_data(path)
local = load_edges(path / 'network' / 'v1_v1_edges.h5', 'v1_to_v1', col.index, col.index)
tc = load_edges(path / 'network' / 'lgn_v1_edges.h5', 'lgn_to_v1', np.arange(30000), col.index)


plt.hist(local.groupby('@target_node')['weight'].count(), bins=100)
plt.savefig('aibs-indegree.png')
plt.clf()
bins = np.arange(0, 1500, 20)
plt.hist(tc.groupby('@target_node')['weight'].sum(), bins=bins)


l4pc = col[np.logical_and(col['ei'] == 'e', col['layer'] == 'L4')]
l4w = tc[np.isin(tc['@target_node'], l4pc.index)].groupby('@target_node')['weight'].sum()
plt.hist(l4w, bins=bins)
plt.savefig('aibs-tc.png')
plt.clf()