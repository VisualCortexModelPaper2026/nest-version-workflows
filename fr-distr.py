import pandas as pd
import analysis_neuro as an
import bluebrain_models as bbm
import numpy as np
import matplotlib.pyplot as plt

plt.clf()
rates = pd.read_csv("fully_calibrated/validations/siegle_spontaneous_2019/measurements.csv")
rates_above_0 = rates[rates[an.terms.FIRING_RATE] > 0]
bins = np.linspace(0, 200, 40)#np.sort(rates.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE].unique()) #np.concatenate([[0], np.logspace(-2, 7, base=2, num=40)], axis=0)
plt.hist(rates.etl.q({'dataset': 'Siegle2019'})[an.terms.FIRING_RATE], density=True, bins=bins)
plt.hist(rates.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE], density=True, bins=bins, alpha=0.8)
#plt.xlim(0, bins.max())
#plt.ylim(0, 0.1)
plt.xlabel('rate (Hz)')
plt.ylabel('density')
plt.savefig('rates_distr.png'); plt.clf()

bins=np.arange(0, 2, 40)
plt.hist(np.log10(rates.etl.q({'dataset': 'Siegle2019'})[an.terms.FIRING_RATE]), density=True)
plt.hist(np.log10(rates_above_0.etl.q({'dataset': 'original'})[an.terms.FIRING_RATE]), density=True, alpha=0.8)
#plt.xlim(0, bins.max())
#plt.ylim(0, 0.4)
plt.xlabel('log10 rate (Hz)')
plt.ylabel('density')
plt.savefig('rates_log_distr.png'); plt.clf()
