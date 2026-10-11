# test_logic.py

from agent import SearchAgent
from logic_engine import KnowledgeBase


def test_logic_engine():
    kb = KnowledgeBase()
    kb.tell_rule(["TargetVisible", "HasDust"], "SafeToEngage")
    kb.tell_rule(["SafeToEngage", "BloodseekerMissing"], "Retreat")

    # TargetVisible + HasDust infer SafeToEngage but not Retreat
    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.forward_chain()
    assert "SafeToEngage" in kb.facts, "SafeToEngage should be inferred"
    assert "Retreat" not in kb.facts, "Retreat should not be inferred"

    # After clearing facts, TargetVisible + HasDust + BloodseekerMissing infer Retreat
    kb.clear_facts()
    kb.tell_fact("TargetVisible")
    kb.tell_fact("HasDust")
    kb.tell_fact("BloodseekerMissing")
    kb.forward_chain()
    assert "Retreat" in kb.facts, "Retreat should be inferred"

    print("All Logic Engine Test Cases Passed!")


def test_astar_integration():
    agent = SearchAgent()
    tile_facts = {
        (1, 0): ["TargetVisible", "HasDust", "BloodseekerMissing"]
    }

    # With unsafe tile facts: assert path is ['Up', 'Right', 'Right', 'Down']
    path_with_facts = agent.astar_search(
        start_pos=(0, 0),
        goal_pos=(2, 0),
        walls=set(),
        grid_size=(3, 3),
        heuristic_type="manhattan",
        tile_facts=tile_facts
    )
    assert path_with_facts == ["Up", "Right", "Right", "Down"], (
        f"Expected ['Up', 'Right', 'Right', 'Down'], got {path_with_facts}"
    )

    # Without tile facts: assert path is ['Right', 'Right']
    path_without_facts = agent.astar_search(
        start_pos=(0, 0),
        goal_pos=(2, 0),
        walls=set(),
        grid_size=(3, 3),
        heuristic_type="manhattan"
    )
    assert path_without_facts == ["Right", "Right"], (
        f"Expected ['Right', 'Right'], got {path_without_facts}"
    )

    print("All A* Integration Test Cases Passed!")


if __name__ == "__main__":
    test_logic_engine()
    test_astar_integration()

