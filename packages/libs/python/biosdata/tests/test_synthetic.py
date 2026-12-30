import numpy as np

from biosdata.manifest import bios_sparc_vns_manifest
from biosdata.synthetic import generate_demo_trials


def test_manifest() -> None:
    manifest = bios_sparc_vns_manifest()
    assert manifest.license == "CC-BY-4.0"
    assert manifest.subjects == 2
    assert "ecg" in manifest.modalities


def test_generate_demo_trials_deterministic() -> None:
    first = generate_demo_trials()
    second = generate_demo_trials()
    assert len(first) == 24
    assert first is second
    trial = first[0]
    assert trial.ecg.shape == trial.neural.shape
    assert np.isfinite(trial.ecg).all()
    assert np.isfinite(trial.neural).all()
