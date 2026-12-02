"""Load one compiled Allen model into NEURON.

The manifest says whether the model is perisomatic or all-active. AllenSDK
uses that to replace the axon: two 30 µm sections for a perisomatic model, and
a 60 µm stub for an all-active model. Temperature and the starting voltage are
then taken from the fit file. The perisomatic parameter routine does not apply
those two values itself.
"""

from __future__ import annotations

import os

from project_config import load_config, model_dir


def prepare(name: str):
    directory = model_dir(name)
    os.chdir(directory)

    from allensdk.model.biophys_sim.config import Config
    from allensdk.model.biophysical.utils import create_utils

    description = Config().load(str(directory / "manifest.json"))
    # create_utils reads this second entry. All-active models use it as the
    # axon stub. Perisomatic models read it and then ignore it.
    description.update_data({"axon_type": "stub"}, "biophys")
    description.fix_unary_sections(
        ["passive", "axon_morph,", "conditions", "fitting"]
    )
    utils = create_utils(description)
    neuron = utils.h
    utils.generate_morphology(description.manifest.get_path("MORPHOLOGY"))
    utils.load_cell_parameters()

    conditions = description.data["conditions"][0]
    neuron.celsius = float(conditions["celsius"])
    neuron.v_init = float(conditions["v_init"])
    dt_ms = load_config()["firing_check"].get("dt_ms")
    if dt_ms is not None:
        neuron.dt = float(dt_ms)
    return description, utils, neuron
