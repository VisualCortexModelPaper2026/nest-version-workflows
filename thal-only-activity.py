import pandas as pd
from pathlib import Path
import json
import bluepysnap as bp
import sonata_writer
import sys
from tqdm import tqdm

uncalibrated = Path(sys.argv[1])
scan = uncalibrated.parent / 'background-scan-new'
opts = json.loads((scan / 'optimal_per_type.json').read_text())

popname = 'longrange_neurons__VISp_neurons__chemical_synapse'

edges = []
for typ, opt in tqdm(opts.items()):
    circ = bp.Circuit(
        scan / f'amp{opt}' / 'circuit_config.json'
    )
    epop = circ.edges[popname]
    layer, spcl = typ.split("_")
    cells = epop.target.get()
    cells['fs'] = ['Pvalb' in mc for mc in cells['mclass']]
    cells['islayer'] = [layer in mc for mc in cells['mclass']]
    if spcl == 'FS':
        ok = cells['fs']
    else:
        ok = ~cells['fs']

    tgids = cells[ok & cells['islayer']].index
    edges.append(epop.afferent_edges(tgids, properties=epop.property_names))

fully_calibrated = uncalibrated.parent / 'fully_calibrated'
fully_calibrated.mkdir(exist_ok=True)

sonata_writer.write_edges({popname: pd.concat(edges)}, fully_calibrated / f'{popname}.h5')
