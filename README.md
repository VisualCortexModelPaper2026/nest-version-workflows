The original and NEST version of the model are side-by-side here.
In retrospect, I probably should have continued on with the luigi workflow in circuits-team-workflow.
As it is, I unfortunately have a bunch of scripts that are run manually.


sonata
-------
The sonata/ directory contains the model as it was at the time of bluebrain's closing.
Since then, I have reimplemented it with the NEST simulator.

the nest-version in here is broken, I made several mistakes in creating it.

Within sonata/ there are also two rewired versions of the model.
before_calibration refers to a rewiring that does not change the conditional probability distribution of synapses on appositions.


nest-version
------------

Contains the initial nest version of the model.
Created by running
```
bash nestify.bash
```
it is important to run structural_validation.py on it to ensure all properties are conserved between the two implementations.

(Note that there was a bug here - the atlas directory in the circuit config needed to be fixed, and I had to rerun the validations after)

nest-version/fixed_circuit_config.json
--------------------------------------
Somehow towards the end of bluebrain I overwrote the LGN model with a new random number seed.
As a consequence, the thalamocortical connectivity no longer makes any sense.
I therefore need to re-run the receptive field generation on the nestified model before I can simulate it.

```
bash impose_thalamocortical_rfs.bash
```

This also runs the structural thalamocortical validations again, to ensure the script didn't mess any of that up.


nest-version/synapse-calibration
--------------------------------

When we move to NEST from NEURON, we no longer have to concern ourselves with dendritic attenuation.
Therefore, the synaptic conductances arrived at by calibration of the biophysical model will probably be too strong in the NEST model.
That is why we scale the synapses to match synaptic conductances observed in mouse visual cortex.
The resulting model was put in this directory.

That is done with the messy script ~/synaptic_physiology/compare.py
for the thalamocortical connections, it is done with ~/calibrate_circuit/calibrate_thalamocortical.py

wrapped here in 
```
bash calibrate_local_synapses.bash
bash calibrate_thalamocortical.bash
```

The two connectomes are manually put into the circuit config file nest-version/synapse-calibration/circuit_config.json
These also re-run the thalamocortical and structural validations
calibrate_thalamocortical actually needs to be run twice, with a few hours in between, so that the result can be simulated and checked.
The resulting validation can be found in nest-version/thalamocortical-calibration/calibration_result

There was a bug, as a result of the way simulations are run the thalamocortical activity was scaled based on the old short-term plasticity parameters.
To address this, the calibration was rerun again on the calibrated circuit, the output is in thalamocortical-calibration/thalamocortical-calibration


#For the non-sorted rewired calibration, I manually increased the amount of input to L5_PVs, because these were under-active in the full simulations.
#I suspect a mutual antagonism with L4PVs.

nest-version/synapse-calibration/ephys_sorted
---------------------------------------------

Initial simulations showed unrealistic firing rate distributions.
To mitigate this, we ran ~/background-calibration/sort_rheobase_by_cond.py to assign the least excitable emodels to the cells recieveing the most input

```
bash sort_ephys.bash
```
nest-version/synapse-calibration/ephys_sorted/rheobase_scaled
-------------------------------------------------------------

```
bash scale_to_rheobase.bash nest-version/synapse-calibration/ephys_sorted/circuit_config.json
```

```
bash calibrate_background.bash nest-version/synapse-calibration/ephys_sorted/rheobase_scaled
```

nest-version/synapse-calibration/ephys_sorted/bkg-calibrated
------------------------------------------------------------

Generated using the output of simulations/run_simulated_singlecell to ephys_sorted/predict_g
Then the script bkg-calibrated/make_longrange_syns.py was run to generate the edges file.

This has a per-node background activity calibration.


simulations
-----------
sorted and unsorted background calibration

```
bash calibrate_background-thal-only.bash nest-version/synapse-calibration
bash calibrate_background.bash nest-version/synapse-calibration
```
bash calibrate_background-thal-only bash nest-version/synapse-calibration/ephys_sorted
bash calibrate_background.bash nest-version/synapse-calibration/ephys_sorted
```

Before we can run these, we need to replace all $BASE_DIR in the circuit configs with the absolute paths.

manually symlink the best result to fully-calibrated/

Then, drifting gratings can be run

```
bash validate_functional.bash
```

sorted and unsorted drifting gratings

nest-rewired
------------

This contains the nest version of the rewired model (sonata/rewiring_by_mclass_NormalizedRFs).

Follows the same directory structure as nest-version, but note that the thalamocortical did not need to be fixed anew.
Instead, the thalamocortical edge files were set manually in the configs to be the calibrated ones from nest-version

```
bash nestify-rewired.bash
```

then manually create nest-rewired/fixed_circuit_config.json
<- I am here
```
bash calibrate_rewired_synapses.bash
```
(again I need to manually make the circuit config)
creates nest-rewired/synapse-calibration

```
bash sort_ephys_rewired.bash
```

creates nest-rewired/synapse-calibration/ephys_sorted

and finally
```
bash calibrate_background_nothal.bash nest-rewired/synapse-calibration/ephys_sorted
```

uses the existing activity calibration from nest-version/synapse-calibration/ephys_sorted/thal-only/background-scan to tune the activity locally

drifting grating simulations can then be run



with-thresholds
---------------

format_circuit.py aims to reproduce the rheobase of the neurons, and adjusts their threshold potentials to do so.
However, this leads to under-estimating the true threshold potential.
Given that this approach leads to very high firing rates for some populations, we prefer instead to risk over-estimating rheobase to get the threshold potential right.

The commands used can be found in nest-rewired/synapse-calibration/ephys_sorted/with-thresholds/history.py


thalamocortical-scaled
----------------------

L4 firing rates are too high even without background stimulation.
Lien and scanziani noted that their input was an upper bound, so we must be overestimating by matching it.
The allen institute must have been able to avoid this in their optimization step.

Lien and scanziani 2013 reported (supplementary fig 3) that without cortical silencing firing rates were 80% of with.
So we scale thalamic synaptic strength by 80% to compensate.

The mis-named script upscale_thalamocortical.bash scales thalamocortical synapses by certain ratio.
