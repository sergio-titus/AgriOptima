import pytest

from project import (
    validate_fertilizer,
    calculate_fertilizer_cost,
    calculate_nutrient_requirements,
    optimize_fertilizers
)


def test_validate_fertilizer_valid():
    assert validate_fertilizer("Urea", 46, 0, 0, 50, 4000) is True


def test_validate_fertilizer_invalid_nitrogen():
    with pytest.raises(ValueError):
        validate_fertilizer("Urea", 120, 0, 0, 50, 4000)


def test_validate_fertilizer_invalid_weight():
    with pytest.raises(ValueError):
        validate_fertilizer("Urea", 46, 0, 0, 0, 4000)


def test_calculate_fertilizer_cost():
    assert calculate_fertilizer_cost(50, 4000) == 80


def test_calculate_fertilizer_cost_invalid_weight():
    with pytest.raises(ValueError):
        calculate_fertilizer_cost(0, 4000)


def test_calculate_nutrient_requirements():
    result = calculate_nutrient_requirements(2, 90, 65, 60)

    assert result == {
        "N": 180,
        "P2O5": 130,
        "K2O": 120
    }


def test_calculate_nutrient_requirements_invalid_area():
    with pytest.raises(ValueError):
        calculate_nutrient_requirements(0, 90, 65, 60)


def test_optimize_exact_quantity():
    fertilizers = [
        {
            "name": "NPK 10-10-10",
            "N": 10,
            "P2O5": 10,
            "K2O": 10,
            "bag_weight": 10,
            "bag_price": 100
        }
    ]

    requirements = {
        "N": 1,
        "P2O5": 1,
        "K2O": 1
    }

    maximum_requirements = {
        "N": 1,
        "P2O5": 1,
        "K2O": 1
    }

    result = optimize_fertilizers(fertilizers, requirements, maximum_requirements, 1)

    assert result["quantities"]["NPK 10-10-10"] == pytest.approx(10)
    assert result["total_cost"] == pytest.approx(100)
    assert result["bags"] is None


def test_optimize_whole_bags():
    fertilizers = [
        {
            "name": "NPK 10-10-10",
            "N": 10,
            "P2O5": 10,
            "K2O": 10,
            "bag_weight": 10,
            "bag_price": 100
        }
    ]

    requirements = {
        "N": 1,
        "P2O5": 1,
        "K2O": 1
    }

    maximum_requirements = {
        "N": 1,
        "P2O5": 1,
        "K2O": 1
    }

    result = optimize_fertilizers(fertilizers, requirements, maximum_requirements, 2)

    assert result["bags"]["NPK 10-10-10"] == 1
    assert result["quantities"]["NPK 10-10-10"] == pytest.approx(10)
    assert result["total_cost"] == pytest.approx(100)


def test_optimize_fertilizers_empty_list():
    with pytest.raises(ValueError):
        optimize_fertilizers([], {"N": 1, "P2O5": 1, "K2O": 1}, {"N": 2, "P2O5": 2, "K2O": 2}, 1)


def test_optimize_fertilizers_infeasible():
    fertilizers = [
        {
            "name": "Urea",
            "N": 46,
            "P2O5": 0,
            "K2O": 0,
            "bag_weight": 50,
            "bag_price": 4000
        }
    ]

    requirements = {
        "N": 10,
        "P2O5": 5,
        "K2O": 5
    }

    maximum_requirements = {
        "N": 20,
        "P2O5": 10,
        "K2O": 10
    }

    with pytest.raises(ValueError):
        optimize_fertilizers(fertilizers, requirements, maximum_requirements, 1)
