# logic_engine.py


class KnowledgeBase:
    """A Propositional Logic Knowledge Base supporting Forward Chaining."""

    def __init__(self):
        self.facts = set()
        self.rules = []

    def tell_fact(self, fact_string: str):
        """Add a fact to the knowledge base."""
        self.facts.add(fact_string)

    def tell_rule(self, premise_list, conclusion_string: str):
        """Append (list(premise_list), conclusion_string) to rules."""
        self.rules.append((list(premise_list), conclusion_string))

    def clear_facts(self):
        """Clear facts only; keep rules."""
        self.facts.clear()

    def forward_chain(self):
        """
        Repeatedly scan rules using a while loop.
        If all premises exist and the conclusion is absent, add it.
        Stop when a full pass produces no new facts.
        """
        while True:
            new_fact_added = False
            for premises, conclusion in self.rules:
                if conclusion not in self.facts:
                    if all(p in self.facts for p in premises):
                        self.facts.add(conclusion)
                        new_fact_added = True
            if not new_fact_added:
                break

