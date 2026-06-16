import bluebrain_models as bbm
import analysis_neuro as an
from analysis_neuro import analyses
import analysis_neuro.io
from pathlib import Path
import sys

cpr = analyses.cossell_connprob_corr_2015
cpr = cpr.with_fields(observations=cpr.observations.assign(**{an.terms.COLUMN_RADIUS: 100}))
cpr.__name__ = analyses.cossell_connprob_corr_2015.__name__
#.drop(columns=an.terms.TEMPORAL_FREQUENCY)
import seaborn as sns
obsonly = analyses.siegle_osi_2019.observations.etl.q({an.terms.REGION: 'VISp'}).dropna()
obsonly[an.terms.STIMULUS] = obsonly[an.terms.STIMULUS].iloc[0].df.etl.q({an.terms.TEMPORAL_FREQUENCY: 4}).pointer()
siegle = analyses.siegle_osi_2019.with_fields(
    observations=obsonly,
    plotter=sns.boxplot
)
siegle.__name__ = analyses.siegle_osi_2019.__name__
spont = analyses.siegle_spontaneous_2019.with_fields(observations=analyses.siegle_spontaneous_2019.observations.etl.q({an.terms.REGION: ['VISp', 'LGd', 'LGd-co', 'LGd-sh']}))
spont.__name__ = analyses.siegle_spontaneous_2019.__name__
validations = [
    analyses.ma_spontaneous_2010,
    spont,
    siegle,
]

outdir = Path(sys.argv[1])
confpaths = sys.argv[2:]
models = [bbm.BBPCircuit(configpath, simulator='NEST') for configpath in confpaths]
# TODO: we need some check in analysis-neuro that models have unique labels
models[0].label = 'original'
model = models[0]
shuffled = bbm.BBPCircuit(confpaths[0], simulator='NEST', shuffle=True)
shuffled.label = 'control'
outdir.mkdir(exist_ok=True)
for validation in validations:
    print(validation.__name__)
    result = validation(shuffled, model)
    an.io.save_result(result, outdir / validation.__name__)
    import matplotlib.pyplot as plt
    plt.clf()