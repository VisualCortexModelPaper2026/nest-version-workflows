"""
Make a version of the model with static synapses instead of short-term plasticity
"""
import bluepysnap as bp

import sonata_writer
from pathlib import Path
import json

basedir = Path("/work/lnmc/visual_cortex/VISp/nest-rewired/synapse-calibration/ephys_sorted/exp_rheobase/fully_calibrated")
circuit = bp.Circuit(basedir / "circuit_config.json")
outdir = basedir / 'no_stp'
outdir.mkdir(exist_ok=True)
conftext = (basedir / "circuit_config.json").read_text()
for epopname in circuit.edges:
    epop = circuit.edges[epopname]
    edges = epop.get(epop.ids(), properties=epop.property_names)
    if edges['synapse_model'].iloc[0] == 'static_synapse':
        continue
    edges['synapse_model'] = 'static_synapse'
    edges['weight'] *= edges['U']
    sonata_writer.write_edges(
        {epopname: edges},
        basedir / f'{epopname}.h5'
    )

(outdir / 'circuit_config.json').write_text((basedir / "circuit_config.json").read_text())
