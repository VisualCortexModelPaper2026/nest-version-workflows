import bluebrain_models as bbm
import analysis_neuro as an
from analysis_neuro import analyses
import analysis_neuro.io
from pathlib import Path
import sys

validations = [
    analyses.ji_innervation_2016,
    analyses.lien_fraction_excitation_2018,
    analyses.ji_relative_2016,
    analyses.lien_osi_fm_2013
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