import bluebrain_models as bbm
import analysis_neuro as an
from analysis_neuro import analyses
import analysis_neuro.io
from pathlib import Path
import sys



from analysis_neuro import analyses, io, terms
import analysis_neuro as an
from analysis_neuro.features import frequency_modulation_amplitude, g_OSI_signal
import pandas as pd
from bluebrain_models import BBPCircuit
from pathlib import Path
import numpy as np
from tqdm import tqdm

lien_no_vclamp = analyses.lien_osi_fm_2013.with_fields(
    observations=analyses.lien_osi_fm_2013.observations.drop(columns=[
        #terms.VOLTAGE_CLAMP,
        #terms.SILENCED + terms.REGION
    ]).assign(**{terms.COLUMN_RADIUS: 100, terms.POSTSYNAPTIC + terms.REGION: 'VISp', terms.POSTSYNAPTIC + terms.LAYER: 'L4', terms.POSTSYNAPTIC + terms.RESPONSE_CLASS: 'sON/tOFF', terms.POSTSYNAPTIC + terms.SYNAPSE_CLASS: 'EXC'})
)

# TODO: his ends up workin with a single temporal frequency besides stimuli
# maybe it is something like, use his stimulus but only analyze this TF
# having tf as parameter?
# no, makes more sense to subset stimuli per row of parameters.

class MockModel:

    label = 'mock'

    def osi_current_fm(self, parameters):
        out = []
        for i, row in parameters.iterrows():
            fmamps = []
            for tgid in range(100):
                oris = [0, 90, 180, 270] 
                prefori = np.random.choice(oris)
                fm = []
                for ori in oris:
                    time = np.linspace(0, 1, 100)
                    wt = 1 if ori == prefori else 0.4
                    signal = wt * np.sin(time * np.pi * 4) + np.random.uniform(0, 1, size=100) + (1-wt)
                    fmamp = frequency_modulation_amplitude(time, signal, row[terms.STIMULUS].df[an.terms.TEMPORAL_FREQUENCY].values[0])
                    fm.append(fmamp)
                ampdf = pd.DataFrame({'gid': tgid, 'ori': oris, 'fm': fm})
                fmamps.append(ampdf)

            fmamps = pd.concat(fmamps)

            osi = g_OSI_signal(fmamps['fm'], fmamps['ori'], fmamps['gid'])
            out.append(pd.DataFrame({
                an.terms.OSI_CURRENT_FM: osi.values,
                an.terms.CELL_ID: osi.index,
                **row}))

        return pd.concat(out)
            
io.save_result(lien_no_vclamp(MockModel()), 'debug_lien')

epop_name = 'LGd_neurons__VISp_neurons__chemical_synapse'
class TCSpikeModel:

    label = "TCspikes"
    
    def __init__(self, cmodel: BBPCircuit, lgn_dir, new_edges=None):
        self._cmodel = cmodel
        self.lgn = Path(lgn_dir)
        if new_edges is None:
            epop = cmodel._circuit.edges[epop_name]
            self._tc_edges = epop.get(epop.ids(), properties=epop.property_names)
        else:
            self._tc_edges = new_edges

    def _input_spikes(self, params):
        # TODO: how do we integration test this for new models
        tcs = list(self._cmodel.cells({an.terms.REGION: "LGd"}))
        TC_pop = tcs[0][0]
        allspikes = []
        #with self._cmodel.simulations.drifting_gratings as analyzer:
        #simdf = self._cmodel.simulations(params)
        simdf = []
        for _, stim in params[terms.STIMULUS].df.iterrows():
            name =  f'ori{float(stim[terms.STIM_ORIENTATION])}_sf0.04_tf{float(stim[terms.TEMPORAL_FREQUENCY])}_cont1.0_dims240x120/'
            paths = list((self.lgn / 'simulations' / 'drifting_grating' / name).glob("trial*"))
            simdf.append(pd.DataFrame({
                'path': path,
                **stim[[terms.STIM_ORIENTATION, terms.TEMPORAL_FREQUENCY]]
            } for path in paths))
        #import pdb; pdb.set_trace()
        simdf = pd.concat(simdf)
        for i, row in simdf.iterrows():
            simpath = Path(row['path'])
            spikes = pd.read_parquet(simpath / "LGd_neurons_spikes.parquet", engine='fastparquet')
            spikes = spikes.assign(**{k: v for k, v in row.items() if k not in [terms.ANGLE_AZIMUTH, terms.ANGLE_ELEVATION]})
            allspikes.append(spikes)
        return pd.concat(allspikes)


    def _get_connections(self, row):
        # TODO: things got messier to accomodate not running sims, and passing alternative edges
        #  is there a way we can address both of these within default usage
        edges = self._tc_edges
        post = [p for p in row.keys() if not p.startswith(an.terms.PRESYNAPTIC)]
        post_params = row[post].rename(
            {p: p.replace(an.terms.POSTSYNAPTIC, '') for p in post})
        print(post_params)
        tgt_cells = [id_[1] for id_ in self._cmodel.cells(row)]#post_params)]
        edges = edges.etl.q({'@target_node': tgt_cells})
        if an.terms.PRESYNAPTIC + an.terms.RESPONSE_CLASS in row:
            retpy = pd.read_csv(self.lgn / "projection_retinotopy.csv").set_index('cell_id')
            # exclude on/off
            retpy = retpy[['TF' in rsc for rsc in retpy['response_class']]]
            rs = row[an.terms.PRESYNAPTIC + an.terms.RESPONSE_CLASS]
            ids = retpy[[rs in rsc for rsc in retpy['response_class']]].index
            edges = edges.etl.q({'@source_node': ids})
        return edges

    def current_dg(self, parameters):
        parameters = parameters.copy()
        parameters[an.terms.POSTSYNAPTIC + an.terms.COLUMN_RADIUS] = 100
        bins = np.linspace(500, 2500, 50)
        centers =  (bins[1:] + bins[:-1]) / 2000
        out = []
        for i, row in parameters.iterrows():
            input_spikes = self._input_spikes(row)
            syns = self._get_connections(row)
            for tgid, synapses in tqdm(syns.groupby('@target_node'), total=len(syns['@target_node'].unique())):
                if 'weight' in synapses.columns:
                    wt = 'weight'
                else:
                    wt = 'conductance'
                sgid_weights = synapses.groupby(['@source_node'])[wt].sum()
                tgid_spikes = input_spikes.etl.q({'node_ids': sgid_weights.index})
                for simid, spikes in tgid_spikes.groupby('path'):
                    hist = 0
                    # TODO: more efficient with pd.cut
                    for sgid, sgid_spikes in spikes.groupby('node_ids'):
                        shist, _ = np.histogram(sgid_spikes['timestamps'], bins=bins)
                        hist += shist * sgid_weights[sgid]
                    out.append(pd.DataFrame({
                        'I': hist,
                        'time': centers,
                        an.terms.POSTSYNAPTIC + an.terms.CELL_ID: tgid,
                        an.terms.STIM_ORIENTATION: spikes[terms.STIM_ORIENTATION].iloc[0],
                        **row}))
        return pd.concat(out)
    
    def current_fm_amplitude(self, parameters):
        parameters = parameters.copy()
        parameters[an.terms.POSTSYNAPTIC + an.terms.COLUMN_RADIUS] = 100
        currents = self.current_dg(parameters)
        out = []
        for i, row in parameters.iterrows():
            row_currents = currents.etl.q({**row})
            for (tgid, ori), currs in row_currents.groupby([
                an.terms.POSTSYNAPTIC + an.terms.CELL_ID, an.terms.STIM_ORIENTATION]):
                tf = row[terms.STIMULUS].df.iloc[0][terms.TEMPORAL_FREQUENCY]
                fmod = frequency_modulation_amplitude(currs['time'], currs['I'], tf)
                out.append({
                    an.terms.CELL_ID: tgid,
                    an.terms.CURRENT_FM_AMPLITUDE: fmod,
                    an.terms.STIM_ORIENTATION: ori,
                    **row})
        return pd.DataFrame(out)
        
    def osi_current_fm(self, parameters):
        fm_amp = self.current_fm_amplitude(parameters)
        osi = g_OSI_signal(
            fm_amp[an.terms.CURRENT_FM_AMPLITUDE],
            fm_amp[an.terms.STIM_ORIENTATION],
            fm_amp[an.terms.CELL_ID])

        return pd.DataFrame({
            an.terms.OSI_CURRENT_FM: osi.values,
            an.terms.CELL_ID: osi.index,
            **parameters.iloc[0]})

#import sys
#cmodel = BBPCircuit(sys.argv[1], simulator='NEST')
#tcsm = TCSpikeModel(cmodel, lgn_dir='/work/lnmc/visual_cortex/VISp/projections/LGd_neurons__VISp_neurons__chemical_synapse/os_2.5_sig_100/lgn_no_domains/')
#io.save_result(lien_no_vclamp(tcsm), 'lien_spikes')
#res = lien_no_vclamp(
#    cmodel, tcsm
#)
#io.save_result(res, 'lien')
def lien_tcspikes(*models):
    tcspmodels = [
        TCSpikeModel(
            model, 
            lgn_dir='/work/lnmc/visual_cortex/VISp/projections/LGd_neurons__VISp_neurons__chemical_synapse/os_2.5_sig_100/lgn_no_domains/')
         for model in models]
    for tcspm in tcspmodels:
        tcspm.label = tcspm._cmodel.label
    return lien_no_vclamp(*tcspmodels)

lien_tcspikes.__name__ = 'lien_osi_fm_2013'
validations = [
    lien_tcspikes,
    analyses.ji_innervation_2016,
    analyses.lien_fraction_excitation_2018,
    analyses.ji_relative_2016,
    #analyses.lien_osi_fm_2013
]


outdir = Path(sys.argv[1])
confpaths = sys.argv[2:]
models = [bbm.BBPCircuit(configpath) for configpath in confpaths]
models[0].label = 'original'
models[1].label = 'adjusted'
outdir.mkdir(exist_ok=True)
for validation in validations:
    print(validation.__name__)
    result = validation(*models)
    an.io.save_result(result, outdir / validation.__name__)
    import matplotlib.pyplot as plt 
    plt.clf()