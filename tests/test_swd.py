from pathlib import Path

import pytest

pytest.importorskip("pysmile")
pytest.importorskip("pysmile_license")

from swd.inference import load_model, set_evidence, evaluate_yarn, get_probabilities


MODEL_PATH = Path(__file__).resolve().parents[1] / "swd" / "models" / "yarn_model_newnew.xdsl"


@pytest.fixture
def network():
    if not MODEL_PATH.is_file():
        pytest.skip("GeNIe model file is missing")

    return load_model(MODEL_PATH)

def test_load_model(network):
    assert "Overall" in network.get_all_node_ids()


def test_set_evidence(network):
    set_evidence(network, {"WeightFit": "match"})
    assert network.is_evidence("WeightFit")


def test_evaluate_yarn(network):
    score = evaluate_yarn(network, {"WeightFit": "match"})
    assert 0 <= score <= 100


def test_clear_evidence(network):
    initial_score = evaluate_yarn(network, {})
    evaluate_yarn(network, {"WeightFit": "match"})
    final_score = evaluate_yarn(network, {})

    assert initial_score == pytest.approx(final_score)
    assert not network.is_evidence("WeightFit")


@pytest.mark.parametrize("node", ["PillingRisk", "SeasonFit"])
def test_get_probabilities(network, node):
    evaluate_yarn(network, {})
    probabilities = get_probabilities(network, node)

    assert sum(probabilities.values()) == pytest.approx(1.0)
    assert all(0 <= p <= 1 for p in probabilities.values())