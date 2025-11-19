import pandas as pd 
import bluepysnap as bp

circ_bef = bp.Circuit("nest-version/thal_stp_circuit_config.json")
circ_aft = bp.Circuit("nest-version/thalamocortical-calibration/circuit_config.json")

# TODO: clarity and simplicity of this operation rather than the layers of abstraction in the validation framework
#  is an argument against its usefulness... How do I respond to this? How do I allow the model to be clear and transparent?
#  better measuremetn I think
g_bef = pd.read_parquet("nest-version/simulations/vclamp-70mV/drifting_grating/ori0.0_sf0.04_tf2.0_cont1.0_dims240x120/trial0/measurements.parquet", engine='fastparquet')
g_aft = pd.read_parquet("nest-version/simulations/vclamp-70mV/drifting_grating/ori0.0_sf0.04_tf2.0_cont1.0_dims240x120/trial0/measurements.parquet", engine='fastparquet')

nds = circ_bef.nodes['VISp_neurons'].get({'mclass': 'L4_EXC'}).index.intersection(g_bef['node_id'])

epop = 'LGd_neurons__VISp_neurons__chemical_synapse'
weights_bef = circ_bef.edges[epop].afferent_edges(nds, ['@target_node', 'weight']).groupby('@target_node')['weight'].sum()
weights_aft = circ_aft.edges[epop].afferent_edges(nds, ['@target_node', 'weight']).groupby('@target_node')['weight'].sum()

import matplotlib.pyplot as plt

plt.scatter(weights_bef.loc[nds], g_bef.groupby('node_id')['g_1'].mean().loc[nds])
plt.scatter(weights_aft.loc[nds], g_aft.groupby('node_id')['g_1'].mean().loc[nds])
plt.savefig('scatter_conds.png')

v_bef = circ_bef.edges[epop].afferent_edges(nds, ['@target_node', 'weight', 'U', 'u'])
v_aft = circ_aft.edges[epop].afferent_edges(nds, ['@target_node', 'weight', 'U', 'u'])
