"""Tier A: answers assembled from retrieved facts, with no model involved."""
from .provider import Answer

CLINICAL = ("dose", "dosage", "prescription", "antibiotic", "inject", "diagnose",
            "should i take", "is it safe", "how many tablets")

REFUSAL = ("I cannot answer medical questions. Nearest facility that can: {name}, {distance}.")


class TemplateProvider:
    name = "template"

    def answer(self, question: str, facts: list[dict], lang: str = "en") -> Answer:
        lowered = (question or "").lower()
        if any(word in lowered for word in CLINICAL):
            nearest = facts[0] if facts else None
            if nearest is None:
                return Answer("I cannot answer medical questions, and no facility was found nearby.",
                              [], self.name, not_recorded=True)
            distance = f"{nearest['distanceKm']} km" if nearest.get("distanceKm") is not None else "distance unknown"
            return Answer(REFUSAL.format(name=nearest["name"], distance=distance),
                          [nearest["id"]], self.name)

        if not facts:
            return Answer("No facility matching that was found nearby.", [], self.name, not_recorded=True)

        f = facts[0]
        parts = [f["name"]]
        if f.get("distanceKm") is not None:
            parts.append(f"{f['distanceKm']} km")
        if f.get("closesAt"):
            parts.append(f"open until {f['closesAt']}")
        elif f.get("openNow") is None:
            parts.append("hours not recorded")
        if not f.get("services"):
            parts.append("services not recorded")

        return Answer(" · ".join(parts), [f["id"]], self.name, not_recorded=not f.get("services"))
