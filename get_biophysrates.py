import bluebrain_models as bbm
import pandas as pd
from pathlib import Path

cpath = Path('/work/lnmc/visual_cortex/VISp/projections/LGd_neurons__VISp_neurons__chemical_synapse/os_2.5_sig_100/adjusted/conductance_scaled/conductance_scaled/allen-like/')#'sonata/rewiring_by_mclass_NormalizedRFs_before_recalibration')
cmodel = bbm.BBPCircuit(cpath / 'circuit_config.json', simulator='NEURON')
rates = cmodel.simulations.firing_rate('drifting-gratings')
rates = rates[rates['window'] == 'stimulus']


pqc = pd.read_parquet('nest-rewired/synapse-calibration/ephys_sorted/exp_rheobase/fully_calibrated/rates_tf4.parquet').columns

rates.rename(columns={'neuron_class': 'pop', 'Trial_num': 'trial id', 'Grating Orientation (degrees)': 'stimulus orientation (degrees)'})[pqc].to_parquet(cpath / 'rates_tf4.parquet')
