import bluepysnap as bp
from sonata_writer import write_sonata
from pathlib import Path
from minicli import command
import json


def homogenize_ephys(circuit_config: Path):
    new = circuit_config.parent / 'homogenized'
    nodes = bp.Circuit(circuit_config).nodes['VISp_neurons'].get()
    ephysparams = ['E_L', 'V_th', 'g_m', 'C_m', 'V_reset', 't_ref', 'rheobase']
    
    mean_per_mclass = nodes.groupby('mclass')[ephysparams].mean()
    nodes[ephysparams] = mean_per_mclass.loc[nodes['mclass']].values
    #nodes['rheobase'] = (nodes['V_th'] - nodes['E_L']) * nodes['g_m']
    nodepath = new / 'VISp_neurons.h5'
    new.mkdir(exist_ok=True)
    write_sonata.write_nodes({'VISp_neurons': nodes}, nodepath)
    config = json.loads(circuit_config.read_text())
    for ns in config['networks']['nodes']:
        if 'VISp_neurons' in ns['populations']:
            ns['nodes_file'] = str(nodepath.absolute())
    (new / 'circuit_config.json').write_text(json.dumps(config, indent=4))
    (new / 'node_sets.json').symlink_to((circuit_config.parent / 'node_sets.json').absolute())
    (new / 'lgn').symlink_to((circuit_config.parent / 'lgn').absolute(), target_is_directory=True)

command(homogenize_ephys)