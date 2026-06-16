import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

out = Path("rate_plots")
out.mkdir(exist_ok=True)
for i in range(1, 100):
    rates = pd.read_parquet(f"rates_by_iter/{i}.parquet", engine='fastparquet')
    print(rates)
    for mclass, l5pc in rates.groupby('mclass'):
        plt.clf()
        plt.hist(l5pc['rate'], bins=10, color='tab:orange', alpha=0.5)
        plt.xlabel('rate (Hz)')
        plt.ylabel('frequency')
        #plt.title(f'{mclass}, mean: {l5pc["rate"].mean()}')
        plt.savefig(out / f'{mclass}-{i}.png')

    #l5pc = rates[rates['mclass'] == 'L5_EXC']
    
