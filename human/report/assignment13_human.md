# Excitation and inhibition in two human Allen neuron models

Neuroplasticity, Assignment 13  
2 December 2026

## Aim

This note repeats the assignment questions for a second pair of neurons. The pair is human, the models are perisomatic, and both cells come from one donor. It is a separate result from the mouse all active pair. It is not a comparison between mouse and human cortex.

The cells are from donor H16.06.007, a 26 year old man. The tissue is frontal lobe, layer 3, taken during tumor surgery. Allen has no biophysical model from a healthy human donor, and it has no all active human model.

- **Spiny:** specimen 531526539, perisomatic model 626170583, apical dendrite intact.
- **Aspiny:** specimen 531520637, perisomatic model 626170592, no apical dendrite.

Age, sex, region, layer, and diagnosis are the same. The contrast is the shape of the neuron.

## Methods

The models were run in NEURON 8.2.6 through AllenSDK 2.16.2. Each fit file sets the temperature to 34 °C and the starting voltage to about −89 mV. The time step was 0.025 ms. A spike was an upward crossing of −20 mV at the soma. Each condition was initialized on its own.

These are perisomatic models. Voltage gated channels are inserted at the soma. The dendrites are passive. When the morphology is loaded, Allen's perisomatic routine removes the reconstructed axon and replaces it with two sections, each 30 µm long and 1 µm in diameter. The aspiny reconstruction also prints a warning that the SWC file contains more than one tree. That warning is from the morphology file.

### Rheobase

Rheobase is the smallest positive current that produces at least one spike during a 1 s somatic square pulse. The pulse begins at 100 ms and the run ends at 1200 ms. A binary search at 1 pA resolution found the last silent current and the first current that fired.

Input resistance was estimated from a separate −100 pA step, as the change from the voltage at 50 ms to the mean voltage late in the pulse, divided by the current. This is one step. It is not Allen's published input resistance feature.

### Recorded response comparison

Each model's fit file names one sweep. Spiny sweep 47 is a 210 pA long square with 9 recorded spikes. Aspiny sweep 50 is a 410 pA long square with 64 recorded spikes. The recorded current waveform was replayed in the matching model. The fit file's junction potential is −14 mV, and that value was subtracted from the model voltage before counting spikes and plotting. Both sweeps were used to fit the models, so the match is not an independent test.

### Excitation and inhibition

The synaptic protocol is the one used for the mouse models. Two conductance synapses sit on the soma. Excitation reverses at 0 mV and inhibition at −75 mV. Both use a 0.2 ms rise, a 2.0 ms decay, and a 0.02 µS peak conductance. For each seed, one Poisson draw supplies the event times for one second, at a mean rate of 100 events per second. The excitatory share is 0, 10, 20, 50, 80, or 100 percent. Seeds 1, 2, and 3 are the same three draws. Raising the excitatory share moves events from the inhibitory synapse onto the excitatory synapse. The total count inside a seed stays fixed. The soma is used for both cells because the aspiny cell has no apical dendrite.

The 0.02 µS weight is an effective aggregate input, chosen in the mouse pilot. It was not retuned for these cells. In this run it was large enough to go from silence to sustained firing.

## Results and assignment questions

### 1. How did changing E/I balance affect firing in the two models?

More excitation produced more spikes in both models. Every seed was silent at 0% excitation. At every share from 10% through 80%, and in every seed, the aspiny model fired more than the spiny model. At 100% the seed ranges overlap.

| Excitatory share | Spiny mean spikes/s (range) | Aspiny mean spikes/s (range) |
|---:|---:|---:|
| 0% | 0.00 (0–0) | 0.00 (0–0) |
| 10% | 0.67 (0–1) | 5.00 (4–7) |
| 20% | 2.67 (2–3) | 9.67 (8–11) |
| 50% | 7.00 (6–9) | 20.00 (18–24) |
| 80% | 14.33 (10–19) | 25.00 (21–28) |
| 100% | 22.00 (19–25) | 25.33 (22–28) |

![Spike count across E/I balance](../docs/figures/ei_spike_count_summary.png)

From 10% to 80% the three seed ranges do not overlap. At 100% they do: the spiny seeds reach 19–25 spikes and the aspiny seeds reach 22–28. The aspiny rate also flattens. Its mean rises only from 25.0 at 80% to 25.3 at 100%, while the spiny mean is still climbing, from 14.3 to 22.0. This is a description of three repeated input patterns, not a statistical test on a population of neurons.

The models rest near −89 mV, and the inhibitory reversal is −75 mV. At 0% excitation the voltage does move upward, into the high −80s or high −70s, but it does not reach −20 mV. Those events are slightly depolarizing at rest and still do not fire the cell. They also add conductance, which pulls the voltage toward −75 mV. The names excitation and inhibition refer to the reversal potentials.

### 2. What was the approximate rheobase of each model?

The spiny model was silent at 128 pA and fired once at 129 pA, late in the pulse (about 709 ms). Its rheobase is **129 pA at 1 pA resolution**.

![Spiny rheobase confirmation](../docs/figures/spiny_rheobase.png)

The aspiny model was silent at 123 pA. At 124 pA it fired twice, the first spike at about 528 ms. Its rheobase is **124 pA at 1 pA resolution**.

![Aspiny rheobase confirmation](../docs/figures/aspiny_rheobase.png)

Allen's long square rheobase is 170 pA for the spiny cell and 290 pA for the aspiny cell. The recorded long square list agrees: the spiny cell is silent at 150 pA and fires at 170 pA, and the aspiny cell is silent at 270 pA and fires at 290 pA. The models reach threshold at less current than the recordings, by 41 pA (about 24%) for the spiny cell and 166 pA (about 57%) for the aspiny cell.

The −100 pA step gives the same direction. The spiny model changed by about −13 mV, which is about 130 MΩ, against a recorded input resistance of 100 MΩ. The aspiny model changed by about −20 mV, which is about 200 MΩ, against a recorded 76 MΩ. Both models are less leaky than the cells they were fit to, and the aspiny gap is the larger one. A less leaky model needs less current to move the voltage to threshold. Fitted channel densities and the replaced axon can also contribute. This run does not separate those causes. The near threshold aspiny spikes are short, peaking near +7 mV, so the spike initiation match is weaker for that cell than for the spiny cell, whose rheobase spike peaks near +25 mV.

### 3. How closely did one model reproduce its Allen recording?

Both fitting sweeps were replayed.

On spiny sweep 47, the 210 pA long square, the recording has 9 spikes and the model has 9. After the −14 mV shift, the baselines are about −75.5 mV recorded and −75.3 mV in the model. Recorded spikes reach about +44 mV and the shifted model spikes reach about +40 mV.

![Spiny sweep 47](../docs/figures/spiny_sweep47_comparison.png)

On aspiny sweep 50, the 410 pA long square, the recording has 64 spikes and the model has 63. The shifted baselines are about −75.5 mV and −75.3 mV. Recorded spikes reach about +24 mV and the shifted model spikes reach about +24 mV.

![Aspiny sweep 50](../docs/figures/aspiny_sweep50_comparison.png)

Spike count and spike height agree more closely here than they did for the mouse all active models. These sweeps were part of the fit, so the agreement shows that the released model can replay a sweep it was trained on. It is not a test on a sweep the optimizer never saw.

### 4. How might changing E/I balance influence LTP or LTD?

The firing curves are a hypothesis about plasticity, not a measurement of it. A larger excitatory share produced more spikes and held the soma depolarized for more of the second. At a glutamate synapse with NMDA receptors, the receptor needs both glutamate and depolarization: at rest, magnesium blocks the channel. Depolarization relieves that block, calcium enters, and a large enough calcium rise is the signal associated with LTP.

Stronger inhibition in this protocol cuts the number of spikes. That should make the NMDA calcium signal smaller, so LTP would be less likely. A smaller or slower calcium rise can instead favor LTD, if the induction protocol is the kind that produces LTD. The curves say that an excitation heavy barrage creates conditions that favor LTP, and an inhibition heavy barrage works against those conditions. Timing, the receptors that are actually present, and the calcium rule would still decide the outcome.

Under the same event times, the aspiny model fired more than the spiny model until the input was almost entirely excitatory. That is a difference in how the two morphologies turn this somatic barrage into spikes. It does not show that the synapses of the two cells would learn differently.

### 5. Why do firing changes alone not establish LTP or LTD?

LTP and LTD are lasting changes in the strength of a synapse. Every event in this run used the same 0.02 µS conductance. The balance changed the voltage and the spike count. It did not change a synaptic weight. A cell can go from silence to 25 spikes with nothing learned.

A direct test would measure a small test input before the barrage and again after it. A lasting increase in that test response would be LTP. A lasting decrease would be LTD. The model would also need a way for the weight to change, for example NMDA current, a calcium signal, and a rule that updates the conductance from that calcium. This simulation has none of those pieces.

## Limitations

The cells are two models from one surgical donor, not a sample of healthy human cortex. The models are perisomatic, so dendritic channels and the real axon are absent. Synapses were placed on the soma, with the same fast kinetics for excitation and inhibition. The 0.02 µS weight was carried over from the mouse pilot. Three seeds repeat the input; they are not three neurons. The sweep comparison uses fitting sweeps. The aspiny morphology file contains more than one tree.

## Conclusion

With the event pool shifted toward excitation, both human perisomatic models fired more. The aspiny model fired faster than the spiny model at every partial mix, and the two came closer only when every event was excitatory. Model rheobases were 129 pA and 124 pA, both below the recorded 170 pA and 290 pA, in line with model input resistances that were higher than the recorded values. The fitting sweep replays matched spike count closely: 9 against 9, and 63 against 64. Those firing changes say when an NMDA style calcium signal would be more or less likely. They do not show LTP or LTD, because the synaptic conductance never changed.

## References

1. Allen Institute for Brain Science. *Allen Cell Types Database: Physiology and Morphology*. https://celltypes.brain-map.org/
2. Gouwens NW, et al. Systematic generation of biophysically detailed models for diverse cortical neuron types. *Nature Communications*. 2018;9:710.
3. Malenka RC, Bear MF. LTP and LTD: an embarrassment of riches. *Neuron*. 2004;44(1):5–21.
