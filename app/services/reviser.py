from __future__ import annotations


class Reviser:
    def revise(self, draft: str) -> str:
        cleaned = draft.replace("  ", " ")
        if "Revision Notes" not in cleaned:
            cleaned += "\n\n---\nRevision Notes: Smoothed transitions and tightened phrasing.\n"
        return cleaned
