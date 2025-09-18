import bluebrain_models as bbm
import analysis_neuro as an
from analysis_neuro import analyses
import analysis_neuro.io
from pathlib import Path
import sys

cpr = analyses.cossell_connprob_corr_2015
cpr = cpr.with_fields(observations=cpr.observations.assign(**{an.terms.COLUMN_RADIUS: 100}))
cpr.__name__ = analyses.cossell_connprob_corr_2015.__name__
validations = [
    analyses.schneider_mizell_connprob_2024,        
    analyses.schneider_mizell_synconn_2024,
    analyses.schuz_density_1989,
    analyses.jiang_connprob_2015,
    #analyses.jiang_intersomatic_2015,
    analyses.ji_innervation_2016,
    analyses.lien_fraction_excitation_2018,
    #analyses.lien_thalamocortical_current_2013,
    analyses.ji_relative_2016,
    analyses.cossell_correlation_psp_2015,
    analyses.cossell_response_correlation_2015,
    analyses.lee_connprob_2016,
    cpr,
    #campagnola_connprob,
]

outdir = Path(sys.argv[1])
confpaths = sys.argv[2:]
models = [bbm.BBPCircuit(configpath) for configpath in confpaths]
# TODO: we need some check in analysis-neuro that models have unique labels
models[0].label = 'original'
models[1].label = 'adjusted'
outdir.mkdir(exist_ok=True)
for validation in validations:
    print(validation.__name__)
    result = validation(*models)
    an.io.save_result(result, outdir / validation.__name__)
    import matplotlib.pyplot as plt
    plt.clf()