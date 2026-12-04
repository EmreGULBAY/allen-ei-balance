Neuroplasticity, Assignment 13

29 November 2026

Emre Gulbay, Kasjan Pietras, Abraham Wilkins

Repository link: https://github.com/EmreGULBAY/allen-ei-balance

## Aim

In this study we investigated how the balance of excitatory and
inhibitory synaptic input changes firing in four morphologically
different neurons, whether their biophysical models reproduce
experimental excitability, and what the firing changes can and cannot
imply about long term potentiation (LTP) and long term depression (LTD).

Two layer 5 mouse primary visual cortex (VISp) and two layer 3 human
frontal lobe neurons were selected from the Allen Cell Types Database:

- **Rbp4-Cre_KL100:** spiny excitatory pyramidal cell, specimen
485574832, model 497232312.

- **Pvalb-IRES-Cre:** aspiny inhibitory interneuron, specimen
396608557, model 497233271.

- **[[H16.06.007]{.underline}](https://celltypes.brain-map.org/donors?donor_id=518229880):**
spiny, specimen 531526539, perisomatic model 626170583

- **[[H16.06.007]{.underline}](https://celltypes.brain-map.org/donors?donor_id=518229880):**
aspiny, specimen 531520637, perisomatic model 626170592

Rodents: Matching species, cortical area, layer, model class, and
reported experimental rheobase reduced unrelated differences. The main
biological contrast was a spiny pyramidal cell versus an aspiny Pvalb
interneuron.

Human: Age, sex, region, layer, and diagnosis are the same. Shape and
size differ.

## Methods

The models were run in NEURON 8.2.6 through AllenSDK 2.16.2. Simulations
used the fitted temperature (34 °C), initial voltage (−90 mV), a 0.025
ms time step, and Allen's 60 µm by 1 µm axon stub. A spike was counted
when somatic voltage crossed −20 mV from below. Each condition was
initialized independently.

### Rheobase

Rheobase was defined as the smallest positive current producing at least
one spike during a 1 s somatic square pulse. The pulse began at 100 ms
and the simulation ended at 1200 ms. Using coarse search each transition
was located, which allowed for identification of the last silent current
and first spiking current with 1 pA steps.

### Excitation or Inhibition protocol

Two `Exp2Syn` conductance synapses were placed at the soma of each
model. Excitatory reversal was equal to 0 mV and inhibitory reversal to
−75 mV. Both used a 0.2 ms rise, 2.0 ms decay, and 0.02 µS event
conductance. For each seed, a Poisson draw produced approximately 100
event times during a 1 s interval. The same event times were used for
both cells.

The excitatory fraction was 0%, 10%, 20%, 50%, 80%, or 100%. Increasing
this fraction reassigned events from the inhibitory synapse to the
excitatory synapse without changing the total event pool within a seed.
Seeds 1, 2, and 3 tested whether the direction of the effect depended on
one random event sequence. Because the stimulation lasted 1 s, spike
count and firing rate in spikes/s have the same numerical value.

The 0.02 µS weight should be understood as an effective aggregate
somatic input, not the conductance of one identified biological synapse.
It was selected during a pilot because 0.0005 µS changed Rbp4 voltage by
only about 1 mV and did not span the required silent to active range.

## Results and assignment questions

### 1. How changing the balance of excitatory and inhibitory current
input affects firing in different neuron models?

Mice: At every nonzero excitatory fraction and in every seed, Pvalb
stimulation resulted in greater number of firings than Rbp4 model.

Human: At every share from 10% through 80%, and in every seed, the
aspiny model fired more than the spiny model. At 100% the seed ranges
overlap.

| Excitatory events | Rbp4 mean spikes/s (range) | Pvalb mean spikes/s (range) |
|---:|---:|---:|
| 0% | 0.00 (0–0) | 0.00 (0–0) |
| 10% | 4.33 (3–5) | 7.00 (4–10) |
| 20% | 5.67 (4–7) | 15.00 (11–18) |
| 50% | 14.00 (13–15) | 39.67 (38–42) |
| 80% | 26.00 (22–30) | 64.33 (61–69) |
| 100% | 33.33 (30–36) | 76.00 (71–79) |

![Spike count across E/I balance](../docs/figures/ei_spike_count_summary.png)

The excitatory current was increased by 20% starting from 10%

The seed ranges overlap between cell types at 10% excitation, but they
are separate from 20% upward. This is a descriptive three seed
comparison, not an inferential statistical test. The result supports two
conclusions under this protocol: shifting a fixed event pool toward
excitation increases firing, and the Pvalb model sustains a much higher
firing rate than the Rbp4 model under matched input.

One detail qualifies the label ["]{dir="rtl"}inhibitory." The models
rest near −81 mV, whereas the inhibitory reversal was −75 mV. Inhibitory
events therefore cause a small depolarization at rest, visible in the 0%
condition, but they also increase membrane conductance and hold voltage
near −75 mV. They remained non spiking and shunting in this experiment.
Thus, the labels refer to reversal potential and functional effect, not
simply to whether the first voltage deflection points upward or
downward.

### 2. What was the approximate rheobase of each model given the same pulse duration?

All rheobases of the cells were recorded with 1 pA resolution and the
pulse duration was equal to.

Rbp4: **210 pA**.

![Rbp4 rheobase confirmation](../docs/figures/rbp4_rheobase.png)

Pvalb: **279 pA**.

![Pvalb rheobase confirmation](../docs/figures/pvalb_rheobase.png)

Human spiny: **129 pA**.

![Spiny rheobase confirmation](../docs/figures/spiny_rheobase.png)

Human aspiny: **124 pA**.

![Aspiny rheobase confirmation](../docs/figures/aspiny_rheobase.png)

Model estimates were:

- 20 pA higher for Rbp4 (about 10.5%),

- 89 pA higher for Pvalb (about 46.8%),

- 41 pA higher for the spiny cell (about 24%),

- 166 pA higher for the aspiny cell (about 57%).

The pulse duration was 1 s (1000 ms) for every cell. The current started
at 100 ms and the run stopped at 1200 ms. Rheobase was the smallest
current, at 1 pA resolution, that produced at least one spike during
that pulse.

### 3. How closely was a response shown in the Allen database 
reproduced using its corresponding stimulus? How closely did simulated
trace or spike count match the displayed response? 

Rodents:

The Rbp4 model produced 1 spike less. Reproduced spike count matched the
expected response better than waveform shape did. Recorded spikes
reached approximately +40 mV, whereas the reproduced model spikes
reached only about +5 mV and were much shorter.

![Rbp4 sweep 54 recorded and modeled
responses](../docs/figures/rbp4_sweep54_comparison.png)

The Pvalb model produced ... spike ....

...

Human:

In both reproductions the number of spikes was the same, but the
waveform shape was not.

On spiny sweep 47, after the −14 mV shift, the baselines are about −75.5
mV recorded and −75.3 mV in the model. Recorded spikes reach about +44
mV and the reproduced model spikes reach about +40 mV.

![Spiny sweep 47](../docs/figures/spiny_sweep47_comparison.png)

On aspiny sweep 50 the shifted baselines are about −75.5 mV and −75.3
mV. Recorded spikes reach exact same voltage (24mV).

![Aspiny sweep 50](../docs/figures/aspiny_sweep50_comparison.png)

### 4. How do changes in the excitatory and inhibitory balance might
change LTP and LTD based on the experiments?

These experiments did not directly measure LTP or LTD, because every
synaptic weight was fixed. From these results, the predicted effect is
non monotonic. Strong inhibition should suppress plasticity,
intermediate excitation should favor LTD, and excitation dominant input
should favor LTP.

#### Firing rate.

As the excitatory share rose from 10% to 100%, Rbp4 firing increased
from about 4 to 33 spikes/s and Pvalb firing from about 7 to 76
spikes/s. In rate based rules such as the BCM model, postsynaptic
activity below a modification threshold produces LTD, activity above it
produces LTP, and zero activity produces no change (Bienenstock et al.
1982). Classic induction protocols place this crossover near 10 Hz: 1 Hz
stimulation produces LTD and 50 Hz produces LTP (Dudek & Bear 1992).
Under that mapping, Rbp4 moves from the LTD favoring range to the LTP
favoring range between 20% and 50% excitation, and Pvalb between 10% and
20%. The nonfiring 0% condition would produce neither. The mapping is
approximate for two reasons: Protocol frequencies describe presynaptic
stimulation rather than postsynaptic firing. And the BCM threshold
slides with recent activity, so its value for these cells is unknown.

#### Voltage and NMDA receptors.

Inhibition in this experiment acted mainly by shunting, holding the
membrane near its −75 mV reversal potential. This matters to our study
because NMDA receptor dependent LTP requires depolarization to relieve
the magnesium block. With 1 mM magnesium, the Jahr and Stevens (1990)
description predicts that about 3% of NMDA conductance is available at
−75 mV, compared with about 25% at −40 mV and nearly 80% at 0 mV, which
is close to the model spike peak. Inhibition dominant input should
therefore keep NMDA receptors largely blocked even when glutamate is
present. Excitation dominant input, with repeated spiking, should
relieve the block repeatedly. This model contains no NMDA conductance,
so this step is inferred from the simulated voltages, not simulated
directly.

#### Calcium.

In a model which accounted for ion influx, the calcium control
hypothesis would connect these observations to the direction of change.
A modest, prolonged rise in postsynaptic calcium favors phosphatase
activity and LTD. A large, rapid rise favors kinase activity, including
CaMKII, and LTP (Lisman 1989; Shouval et al. 2002). Inhibition dominant
input would leave calcium near baseline, intermediate excitation would
produce intermediate calcium, and strong excitation would produce high
calcium. This gives the same prediction as the firing rate: as the
excitatory share increases, plasticity should first shift toward LTD and
then toward LTP.

#### Cell type.

Under matched nonzero input, Pvalb fired about two to three times faster
than Rbp4. The same E/I shift would therefore push Pvalb past any fixed
activity threshold at a lower excitatory share. This does not show that
Pvalb synapses would potentiate more, because excitatory synapses onto
interneurons often follow different plasticity rules from those onto
pyramidal cells, including forms that do not require NMDA receptors
(Kullmann & Lamsa 2007). In a circuit, higher Pvalb output would also
increase inhibition onto pyramidal cells. An E/I shift in Pvalb input
would then indirectly change the conditions for pyramidal cell
plasticity. This fits evidence that Pvalb mediated inhibition gates
experience dependent plasticity in visual cortex (Hensch 2005).

### 5. Firing changes under different excitation/inhibition balances do
not, by themselves, establish changes in LTP or LTD. What additional
plasticity mechanism or measurement would be needed before drawing that
inference?

LTP and LTD are defined as persistent changes in synaptic efficacy. In
this experiment every event kept the same 0.02 µS conductance, so a cell
could go from 0 to dozens of spikes without any change in synaptic
strength. Two additions are needed: a mechanism that lets weights
change, and a measurement that detects a lasting change.

#### Mechanism.

Excitatory synapses would need three components:

- an NMDA conductance with voltage dependent magnesium block;

- a postsynaptic calcium pool fed mainly by that conductance;

- a rule that converts calcium into weight change, such as the calcium
control models of Shouval et al. (2002) or Graupner and Brunel (2012).

Plasticity is expressed at dendritic spines, so these synapses should be
placed on dendrites rather than at the soma.

#### Measurement.

A weak, low frequency test input that does not itself induce plasticity
would establish a baseline EPSP amplitude or initial slope. An induction
barrage at a chosen E/I fraction would follow, and the test input would
then be repeated after short term effects have decayed. A persistent
increase would indicate LTP and a persistent decrease would indicate
LTD. Recording NMDA current and dendritic calcium during induction would
link any change to the proposed mechanism.

#### Controls.

Three controls would distinguish plasticity from artifact:

- A no induction condition, to confirm a stable baseline.

- NMDA receptor blockade during induction (APV experimentally, or
removing the conductance in the model). If the change disappears, NMDA
dependence is shown causally rather than by correlation with calcium.

- An unstimulated second pathway, to confirm input specificity, a
defining property of LTP (Bliss & Collingridge 1993).

#### Application to present experiment.

Repeating the E/I sweep with plastic synaptic weights would test the
Question 4 prediction directly. The result would be the change in test
EPSP plotted against excitatory fraction. The calcium control and BCM
accounts predict no change at 0% excitation, depression at intermediate
fractions, and potentiation at high fractions. A curve that rose
monotonically or stayed flat would show that firing rate is a poor stand
in for plasticity in these cells. Inhibitory synapses could also be made
plastic, since inhibitory plasticity tends to restore E/I balance and
could partly cancel the imposed shift (Vogels et al. 2011).

## Discussion

Computational models of single-cell neurons provide valuable insight and
biological realism needed for the study of neural networks. Activation
functions in machine learning and ANN architectures do not reflect the
dynamical aspect of morphological structure mediated by past
dependencies. Information processing frameworks drawing from biological
findings remain robust to the challenges of scientific practice.

## Limitations

The neurons chosen for the study differ not only in terms of morphology
but also the species they come from and their location. Results of the
experiment remain therefore a comparative analysis of reproduced models
and do not point to differences between specific types of neurons. The
balance of introduced excitatory and inhibitory current inputs was of
identically fast kinetics, whereas biological inhibitory currents are
often slower.

## References

1. Allen Institute for Brain Science. *Allen Cell Types Database:
Physiology and Morphology*. https://celltypes.brain-map.org/

2. Gouwens NW, et al. Systematic generation of biophysically detailed
models for diverse cortical neuron types. *Nature Communications*.
2018;9:710.

3. Malenka RC, Bear MF. LTP and LTD: an embarrassment of riches.
*Neuron*. 2004;44(1):5--21.

4. Bienenstock EL, Cooper LN, Munro PW. Theory for the development of
neuron selectivity: orientation specificity and binocular interaction in
visual cortex. *Journal of Neuroscience*. 1982;2(1):32--48.

5. Dudek SM, Bear MF. Homosynaptic long-term depression in area CA1 of
hippocampus and effects of N-methyl-D-aspartate receptor blockade.
*Proceedings of the National Academy of Sciences USA*.
1992;89(10):4363--4367.

6. Jahr CE, Stevens CF. Voltage dependence of NMDA-activated
macroscopic conductances predicted by single-channel kinetics. *Journal
of Neuroscience*. 1990;10(9):3178--3182.

7. Lisman J. A mechanism for the Hebb and the anti-Hebb processes
underlying learning and memory. *Proceedings of the National Academy of
Sciences USA*. 1989;86(23):9574--9578.

8. Shouval HZ, Bear MF, Cooper LN. A unified model of NMDA
receptor-dependent bidirectional synaptic plasticity. *Proceedings of
the National Academy of Sciences USA*. 2002;99(16):10831--10836.

9. Kullmann DM, Lamsa KP. Long-term synaptic plasticity in hippocampal
interneurons. *Nature Reviews Neuroscience*. 2007;8(9):687--699.

10. Hensch TK. Critical period plasticity in local cortical circuits.
*Nature Reviews Neuroscience*. 2005;6(11):877--888.

11. Graupner M, Brunel N. Calcium-based plasticity model explains
sensitivity of synaptic changes to spike pattern, rate, and dendritic
location. *Proceedings of the National Academy of Sciences USA*.
2012;109(10):3991--3996.

12. Bliss TVP, Collingridge GL. A synaptic model of memory: long-term
potentiation in the hippocampus. *Nature*. 1993;361(6407):31--39.

13. Vogels TP, Sprekeler H, Zenke F, Clopath C, Gerstner W. Inhibitory
plasticity balances excitation and inhibition in sensory pathways and
memory networks. *Science*. 2011;334(6062):1569--1573.
