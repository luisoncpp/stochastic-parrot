"""H4's crowd in the square and the avenue, thousands of instances, who kneel together and hold up their forms. Public interface: Crowd, paving, and where they are."""

from .Private import crowd, plan

__all__ = ["Crowd", "FORM", "paving", "people", "tick_share", "raised"]

Crowd, paving = crowd.Crowd, crowd.paving
FORM, people, tick_share, raised = plan.FORM, plan.people, plan.tick_share, plan.raised
