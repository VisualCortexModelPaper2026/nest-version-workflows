import bluepysnap as bp
from sonata_writer import write_nodes
from pathlib import Path
import sys
import json

path = Path(sys.argv[1])

circ = bp.Circuit(path / 'circuit_config.json')
popname = 'VISp_neurons'
nodes = circ.nodes[popname].get()

# I_th = (V_th - V_l) * g_m
# V_th = (I_th / g_m) + V_l
before = nodes['V_th']
nodes['V_th'] = nodes['E_L'] + (nodes['rheobase'] / nodes['g_m'])
ratio = nodes['V_th'] / before
print('mean, max, min ratios', ratio.mean(), ratio.min(), ratio.max())
newdir = path / 'exp_rheobase'
newdir.mkdir(exist_ok=True)
nodespath = newdir / f'{popname}.h5'
write_nodes({popname: nodes}, nodespath)
config = json.loads((path / 'circuit_config.json').read_text())
for pop in config['networks']['nodes']:
    if popname in pop['populations']:
        pop['nodes_file'] = str(nodespath.absolute())

(newdir / 'circuit_config.json').write_text(json.dumps(config, indent=4))
(newdir / 'node_sets.json').symlink_to((path / 'node_sets.json').absolute())
(newdir / 'lgn').symlink_to((path / 'lgn').absolute(), target_is_directory=True)