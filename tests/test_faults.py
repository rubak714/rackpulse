# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: The guard rails: every fault needs a repair, hazards and five whys, or the build
# fails.

import pytest

from rackpulse import faults
from rackpulse.models import BASELINE_TELEMETRY


def test_catalog_has_component_and_rack_faults():
    kinds = {f.kind for f in faults.CATALOG.values()}
    assert None in kinds  # rack-level faults exist
    assert len(kinds) >= 6


@pytest.mark.parametrize("fault", list(faults.CATALOG.values()), ids=lambda f: f.code)
def test_every_fault_is_fully_documented(fault):
    assert fault.repair, "a fault without a repair is just a complaint"
    assert fault.hazards, "every hands-on job has a hazard worth naming"
    assert len(fault.five_whys) == 5
    assert fault.fishbone
    assert fault.prevention


@pytest.mark.parametrize("fault", list(faults.CATALOG.values()), ids=lambda f: f.code)
def test_symptoms_use_real_telemetry_keys(fault):
    if fault.kind is None:
        return
    baseline = BASELINE_TELEMETRY[fault.kind]
    assert set(fault.symptoms) <= set(baseline)


def test_unknown_code_lists_the_known_ones():
    with pytest.raises(KeyError, match="Known codes"):
        faults.get("NOPE")
