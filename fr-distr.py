import pandas as pd
import analysis_neuro as an
import bluebrain_models as bbm
import numpy as np
import matplotlib.pyplot as plt

rates = pd.read_csv("fully_calibrated/validations/siegle_spontaneous_2019/measurements.csv")
rates_above_0 = rates[rates[an.terms.FIRING_RATE] > 0]
bins = np.sort(rates.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE].unique()) #np.concatenate([[0], np.logspace(-2, 7, base=2, num=40)], axis=0)
plt.hist(rates.etl.q({'dataset': 'Siegle2019'})[an.terms.FIRING_RATE], density=True, bins=bins)
plt.hist(rates.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE], density=True, bins=bins, alpha=0.8)
plt.xlim(0, bins.max())
plt.ylim(0, 0.4)
plt.savefig('rates_distr.png'); plt.clf()

bins=np.arange(0, 2, 30)
plt.hist(np.log(rates.etl.q({'dataset': 'Siegle2019'})[an.terms.FIRING_RATE]), density=True)
plt.hist(np.log(rates_above_0.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE]), density=True, alpha=0.8)
#plt.xlim(0, bins.max())
#plt.ylim(0, 0.4)
plt.savefig('rates_log_distr.png'); plt.clf()
