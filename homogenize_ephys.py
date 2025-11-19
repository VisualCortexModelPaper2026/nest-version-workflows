import bluepysnap as bp
from sonata_writer import write_sonata
from pathlib import path
from minicli import command


def homogenize_ephys(circuit_config: Path):
    new = circuit_config.parent / 'homogenized'
    nodes = bp.Circuit(circuit_config).nodes['VISp_neurons'].get()
    ephysparams = ['E_L', 'V_th', 'g_m', 'C_m', 'V_reset', 't_ref']
    
    mean_per_mclass = nodes.groupby('mclass')[ephysparams].mean()
    nodes[ephysparams] = mean_per_mclass.loc[nodes['mclass']].values
    nodepath = new / 'VISp_neurons.h5'
    write_sonata.write_nodes({'VISp_neurons': nodes}, nodepath)
    config = json.loads(circuit_config.read_text())
    for ns in config['network']['nodes']:
        if 'VISp_neurons' in ns['populations']:
            ns['nodes_file'] = str(nodepath.absolute())
    (new / 'circuit_config.json').write_text(config)
    (new / 'node_sets.json').symlink_to(circuit_config.parent / 'node_sets.json')
    (new / 'lgn').symlink_to(circuit_config.parent / 'lgn', target_is_dir=True)

command(homogenize_ephys)