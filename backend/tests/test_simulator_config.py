
from atm_fleet_monitoring.simulator.config import generate_fleet


def test_generate_default_fleet():
    fleet = generate_fleet()

    assert len(fleet) == 20
    assert fleet[0].atm_id == "ATM-001"
    assert fleet[-1].atm_id == "ATM-020"


def test_fleet_ids_are_unique():
    fleet = generate_fleet()

    atm_ids = [atm.atm_id for atm in fleet]

    assert len(atm_ids) == len(set(atm_ids))


def test_fleet_generation_is_reproducible():
    first_fleet = generate_fleet(seed=42)
    second_fleet = generate_fleet(seed=42)

    assert first_fleet == second_fleet


def test_fleet_size_can_be_customized():
    fleet = generate_fleet(size=5, seed=42)

    assert len(fleet) == 5


def test_invalid_fleet_size_is_rejected():
    import pytest

    with pytest.raises(ValueError):
        generate_fleet(size=0)
