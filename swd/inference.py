import pysmile
import pysmile_license


def load_model(model_path):
    network = pysmile.Network()
    network.read_file(str(model_path))
    return network

def set_evidence(network, evidence):
    network.clear_all_evidence()

    for node, state in evidence.items():
        network.set_evidence(node, state)

def evaluate_yarn(network, evidence, utility_node="Overall"):
    set_evidence(network, evidence)
    network.update_beliefs()

    score = network.get_node_value(utility_node)[0]

    return score

def get_probabilities(network, node):
    states = network.get_outcome_ids(node)
    probabilities = network.get_node_value(node)

    return dict(zip(states, probabilities))