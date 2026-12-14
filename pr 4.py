from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    premises: tuple[str, ...]
    conclusion: str


class ExpertSystem:
    def __init__(self, rules: list[Rule]) -> None:
        self.rules = rules

    def forward_chain(self, facts: set[str]) -> set[str]:
        known = set(facts)
        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                if rule.conclusion not in known and all(p in known for p in rule.premises):
                    known.add(rule.conclusion)
                    changed = True
        return known

    def backward_chain(self, goal: str, facts: set[str], seen: set[str] | None = None) -> bool:
        if goal in facts:
            return True
        seen = seen or set()
        if goal in seen:
            return False
        seen.add(goal)

        for rule in self.rules:
            if rule.conclusion == goal and all(
                self.backward_chain(p, facts, seen) for p in rule.premises
            ):
                seen.remove(goal)
                return True

        seen.remove(goal)
        return False


if __name__ == "__main__":
    rules = [
        Rule(("no_internet", "lights_off"), "power_issue"),
        Rule(("power_issue",), "check_breaker"),
        Rule(("no_internet", "lights_on"), "wan_issue"),
        Rule(("wan_issue", "packet_loss"), "call_isp"),
    ]
    engine = ExpertSystem(rules)
    facts = {"no_internet", "lights_off", "packet_loss"}

    print("Inferred:", sorted(engine.forward_chain(facts)))
    print("Prove 'check_breaker':", engine.backward_chain("check_breaker", facts))
    print("Prove 'call_isp':", engine.backward_chain("call_isp", facts))
