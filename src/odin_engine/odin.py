from dataclasses import dataclass

from midgard_engine.midgard import LocationNode

@dataclass
class JudgedNode:
    judgement: bool
    node: LocationNode
    reason: list[str]

class Odin:

    def judge(self, nodes: dict[int, LocationNode]):
        judgements: list[JudgedNode] = []
        remaining = dict(nodes)
        for id, node in nodes.items():
            if "Ancestor" in node.resolution_methods:
                continue
            if node.conflicts:
                judgements.append(JudgedNode(False, node, [f"Skald person mismatch: {node.conflicts[0].prediction.name} -> {node.runatal_evidence[0].keyword}"]))
                remaining.pop(id)
                continue
            if node.runatal_evidence and not node.skald_evidence:
                judgements.append(JudgedNode(True, node, [" Warning - skald disagrees"]))
                remaining.pop(id)
                continue
            else:
                judgements.append(JudgedNode(True, node, ["Agreement"]))
                remaining.pop(id)
                continue

        for verdict in judgements:
            if not verdict.judgement:
                continue
            parent_id = verdict.node.entity.parent_location_id
            if parent_id is None or parent_id not in remaining:
                continue

            parent = remaining.pop(parent_id)
            judgements.append(JudgedNode(True, parent, [f"Implied by {verdict.node.entity.canonical_name}"]))
        return judgements