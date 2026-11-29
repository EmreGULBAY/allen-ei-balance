# Excitation–inhibition balance in two Allen Institute neuron models

**Emre Gülbay**  
Neuroplasticity, Assignment 13  
29 November 2026

## Aim

This study asked how the balance of excitatory and inhibitory synaptic input changes firing in two morphologically different neurons, whether their biophysical models reproduce experimental excitability, and what the firing changes can and cannot imply about long term potentiation (LTP) and long term depression (LTD).

Two layer-5 mouse primary visual cortex (VISp) neurons were selected from the Allen Cell Types Database. Both use all active, multicompartment biophysical models:

- **Rbp4-Cre_KL100:** spiny excitatory pyramidal cell, specimen 485574832, model 497232312.
- **Pvalb-IRES-Cre:** aspiny inhibitory interneuron, specimen 396608557, model 497233271.

Matching species, cortical area, layer, model class, and reported experimental rheobase reduced unrelated differences. The main biological contrast was a spiny pyramidal cell versus an aspiny Pvalb interneuron.

## Methods

The models were run in NEURON 8.2.6 through AllenSDK 2.16.2. Simulations used the fitted temperature (34 °C), initial voltage (−90 mV), a 0.025 ms time step, and Allen's 60 µm by 1 µm axon stub. A spike was counted when somatic voltage crossed −20 mV from below. Each condition was initialized independently.

### Rheobase

Rheobase was defined as the smallest positive current producing at least one spike during a 1 s somatic square pulse. The pulse began at 100 ms and the simulation ended at 1200 ms. Coarse searches first located each transition; 1 pA steps then identified the last silent current and first spiking current.

### Recorded response comparison

Rbp4 long square sweep 54 was downloaded in NWB format and its recorded current waveform was replayed through the corresponding model. This sweep contains a 230 pA, 1 s long square pulse. The model voltage was shifted by the fitted −14 mV junction potential before comparison with the recording. Sweep 54 was used when Allen fitted this model, so this comparison measures reproduction of a fitting response.

### Excitation Inhibition protocol

Two `Exp2Syn` conductance synapses were placed at the soma of each model. Excitatory reversal was 0 mV and inhibitory reversal was −75 mV. Both inputs used a 0.2 ms rise, 2.0 ms decay, and 0.02 µS event conductance. For each seed, a Poisson draw produced approximately 100 event times during a 1 s interval. The same event times were used for both cells.

The excitatory fraction was 0%, 10%, 20%, 50%, 80%, or 100%. Increasing this fraction reassigned events from the inhibitory synapse to the excitatory synapse without changing the total event pool within a seed. Seeds 1, 2, and 3 tested whether the direction of the effect depended on one random event sequence. Because the stimulation lasted 1 s, spike count and firing rate in spikes/s have the same numerical value.

The 0.02 µS weight should be understood as an effective aggregate somatic input, not the conductance of one identified biological synapse. It was selected during a pilot because 0.0005 µS changed Rbp4 voltage by only about 1 mV and did not span the required silent to active range.

## Results and assignment questions

### 1. How did changing E/I balance affect firing in the two models?

Increasing the excitatory share increased firing in both models. All three seeds produced zero spikes at 0% excitation. At every nonzero excitatory fraction and in every seed, Pvalb produced more spikes than Rbp4.

| Excitatory events | Rbp4 mean spikes/s (range) | Pvalb mean spikes/s (range) |
|---:|---:|---:|
| 0% | 0.00 (0–0) | 0.00 (0–0) |
| 10% | 4.33 (3–5) | 7.00 (4–10) |
| 20% | 5.67 (4–7) | 15.00 (11–18) |
| 50% | 14.00 (13–15) | 39.67 (38–42) |
| 80% | 26.00 (22–30) | 64.33 (61–69) |
| 100% | 33.33 (30–36) | 76.00 (71–79) |

![Spike count across E/I balance](../docs/figures/ei_spike_count_summary.png)

The seed ranges overlap between cell types at 10% excitation, but they are separate from 20% upward. This is a descriptive three seed comparison, not an inferential statistical test. The result supports two conclusions under this protocol: shifting a fixed event pool toward excitation increases firing, and the Pvalb model sustains a much higher firing rate than the Rbp4 model under matched input.

One detail qualifies the label “inhibitory.” The models rest near −81 mV, whereas the inhibitory reversal was −75 mV. Inhibitory events therefore cause a small depolarization at rest, visible in the 0% condition, but they also increase membrane conductance and hold voltage near −75 mV. They remained non spiking and shunting in this experiment. Thus, the labels refer to reversal potential and functional effect, not simply to whether the first voltage deflection points upward or downward.

### 2. What was the approximate rheobase of each model?

The Rbp4 model was silent at 209 pA and produced one late spike at 210 pA. Its estimated rheobase was therefore **210 pA at 1 pA search resolution**.

![Rbp4 rheobase confirmation](../docs/figures/rbp4_rheobase.png)

The Pvalb model was silent at 278 pA and produced one early spike at 279 pA. Its estimated rheobase was therefore **279 pA at 1 pA search resolution**.

![Pvalb rheobase confirmation](../docs/figures/pvalb_rheobase.png)

Both recorded cells have an Allen long square rheobase of approximately 190 pA. Relative to this value, the model estimates were 20 pA higher for Rbp4 (about 10.5%) and 89 pA higher for Pvalb (about 46.8%).

The difference is consistent with imperfect reproduction of passive and spike initiation properties rather than a unit error. Allen reports input resistances of 96.9 MΩ for the recorded Rbp4 cell and 178.9 MΩ for the recorded Pvalb cell. In contrast, a 200 pA model pulse produced an approximately 16 mV subthreshold change in each model, corresponding to about 80 MΩ. The Pvalb model is therefore especially leaky relative to its recorded cell and requires more current to reach threshold. Fitted channel densities, the simplified axon stub, and fitting to selected suprathreshold responses may also contribute. The present experiment does not isolate the contribution of each simplification.

### 3. How closely did one model reproduce its Allen recording?

The Rbp4 model was given the exact current waveform from sweep 54. The recording contained 8 spikes and the model produced 7, an error of one spike (12.5% fewer than recorded). Both responses fired during the 230 pA pulse and stopped after it.

![Rbp4 sweep 54 recorded and modeled responses](../docs/figures/rbp4_sweep54_comparison.png)

The agreement was better for spike count and broad response timing than for waveform shape. Recorded spikes reached approximately +40 mV, whereas the shifted model spikes reached only about +5 mV and were much shorter. The shifted model baseline was also about −76 mV compared with approximately −72 mV in the recording. The model therefore reproduced the firing response approximately, but not the full voltage waveform. Because sweep 54 was used during model fitting, this result should not be described as independent validation.

### 4. How might changing E/I balance influence LTP or LTD?

The E/I results support a mechanistic hypothesis, not a direct measurement of plasticity. A larger excitatory share produced more spikes and therefore more postsynaptic depolarization. At glutamatergic synapses containing NMDA receptors, transmitter binding alone is insufficient for strong current because resting magnesium blocks the channel. Coincident depolarization relieves this block, allowing NMDA current and calcium entry. A sufficiently large and rapid postsynaptic calcium increase can activate signaling pathways associated with LTP.

In contrast, stronger inhibition can reduce depolarization, shorten the time spent near spike threshold, and reduce NMDA dependent calcium entry. This can make LTP induction less likely. Under an appropriate induction protocol, smaller or more prolonged calcium elevations may instead favor LTD related pathways. Therefore, the firing curves suggest that an excitation dominant state would generally favor conditions for LTP, whereas an inhibition dominant state would suppress LTP and could favor LTD. The exact outcome would still depend on presynaptic timing, receptor composition, calcium dynamics, and the plasticity rule.

The cell type difference may also matter: under matched input, Pvalb fired more than Rbp4. This indicates different transformations of input into spikes, but it does not by itself show that the two cells would undergo different synaptic plasticity. That would require cell specific calcium and plasticity mechanisms.

### 5. Why do firing changes alone not establish LTP or LTD?

LTP and LTD are persistent changes in synaptic efficacy. In this experiment, every synaptic event retained the same 0.02 µS conductance. Changing E/I balance altered immediate membrane voltage and spike count, but no synaptic weight was allowed to increase or decrease. A cell could therefore move from 0 to dozens of spikes without any learning occurring.

A direct plasticity test would add a weak, standardized test input before and after an induction barrage. A persistent increase in the resulting EPSP amplitude or slope would support LTP; a persistent decrease would support LTD. The simulation should also include an induction mechanism, such as NMDA dependent postsynaptic calcium and a calcium dependent synaptic weight rule. Recording NMDA current or dendritic calcium during induction would test the proposed causal link, while the pre/post test response would measure lasting expression of plasticity.

## Limitations

Only two cells were studied, so the findings describe these models rather than all Rbp4 and Pvalb neurons. Synapses were placed at the soma to apply a matched protocol despite different morphologies. This excludes dendritic location, attenuation, spine, and local integration effects. Excitatory and inhibitory events were given identical fast kinetics, whereas biological inhibitory currents are often slower. The chosen conductance represents aggregate drive and was tuned during a pilot. Three random seeds show that the qualitative result is repeatable, but they do not characterize biological population variability. Finally, the Allen response comparison used a fitting sweep.

## Conclusion

Under a controlled conductance based protocol, shifting a fixed event pool toward excitation increased firing in both Allen models. The Pvalb interneuron model fired substantially faster than the Rbp4 pyramidal model under matched nonzero input. Model rheobases were 210 pA and 279 pA, both above the approximately 190 pA experimental values, with the larger Pvalb discrepancy corresponding to a larger passive-resistance mismatch. The Rbp4 model reproduced the sweep-54 spike count closely (7 versus 8) but not spike height. These firing changes identify conditions that may alter NMDA/calcium recruitment, but they do not demonstrate LTP or LTD because synaptic efficacy was fixed and no persistent before/after change was measured.

## References

1. Allen Institute for Brain Science. *Allen Cell Types Database: Physiology and Morphology*. https://celltypes.brain-map.org/
2. Gouwens NW, et al. Systematic generation of biophysically detailed models for diverse cortical neuron types. *Nature Communications*. 2018;9:710.
3. Malenka RC, Bear MF. LTP and LTD: an embarrassment of riches. *Neuron*. 2004;44(1):5–21.
