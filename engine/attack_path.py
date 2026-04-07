import networkx as nx
import matplotlib.pyplot as plt


def build_attack_graph(iam_misconfigs: list):
    G = nx.DiGraph()

    G.add_node("Attacker", type="threat")

    for item in iam_misconfigs:
        resource = item.get("resource_id", "unknown")
        resource_type = item.get("resource_type", "unknown")
        compliance = item.get("compliance", "NON_COMPLIANT")

        G.add_node(resource, type=resource_type, compliance=compliance)
        G.add_edge("Attacker", resource, reason="misconfiguration")

        if resource_type == "AWS::IAM::Role":
            G.add_node("PrivilegeEscalation", type="attack_step")
            G.add_edge(resource, "PrivilegeEscalation", reason="weak IAM role")
            G.add_node("LateralMovement", type="attack_step")
            G.add_edge("PrivilegeEscalation", "LateralMovement", reason="escalated access")

        if resource_type == "AWS::S3::Bucket":
            G.add_node("DataExfiltration", type="attack_step")
            G.add_edge(resource, "DataExfiltration", reason="open bucket")

    return G


def predict_attack_paths(G):
    paths = []
    attack_nodes = [n for n, d in G.nodes(data=True) if d.get("type") == "attack_step"]

    for target in attack_nodes:
        if nx.has_path(G, "Attacker", target):
            path = nx.shortest_path(G, "Attacker", target)
            paths.append({"target": target, "path": path})

    return paths


def visualize_attack_graph(G, save_path="dashboard/attack_graph.png"):
    color_map = []
    for node in G.nodes(data=True):
        t = node[1].get("type", "")
        if t == "threat":
            color_map.append("red")
        elif t == "attack_step":
            color_map.append("orange")
        else:
            color_map.append("lightblue")

    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_color=color_map,
            node_size=2000, font_size=9, arrows=True)
    edge_labels = nx.get_edge_attributes(G, "reason")
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
    plt.title("Cloud Attack Path Graph")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"[ATTACK GRAPH] Saved to {save_path}")


def run_attack_analysis(iam_misconfigs: list):
    G = build_attack_graph(iam_misconfigs)
    paths = predict_attack_paths(G)

    print("\n[ATTACK PATH PREDICTOR] Predicted Attack Paths:")
    for p in paths:
        print(f"  Target: {p['target']} | Path: {' -> '.join(p['path'])}")

    visualize_attack_graph(G)
    return paths


if __name__ == "__main__":
    sample_misconfigs = [
        {"resource_id": "role-admin-open", "resource_type": "AWS::IAM::Role", "compliance": "NON_COMPLIANT"},
        {"resource_id": "bucket-public-data", "resource_type": "AWS::S3::Bucket", "compliance": "NON_COMPLIANT"},
    ]
    run_attack_analysis(sample_misconfigs)
