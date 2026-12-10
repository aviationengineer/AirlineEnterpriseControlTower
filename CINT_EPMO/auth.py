"""Dummy demo authentication — username == password for every user.

DEMO ONLY. Replace with SSO/OIDC before any real deployment.
"""
from __future__ import annotations

from models import User

ALL_SCREENS = ["1 · Portfolio Registry & Dashboard", "2 · LSS Project Intake",
               "3 · Benefit & Business Case", "4 · Evaluation & Stage-Gate",
               "5 · Sponsor Acknowledgement", "6 · Project Management"]

USERS: dict[str, User] = {
    "admin": User("admin", "admin", "EPMO Administrator", "A. Admin",
                  ALL_SCREENS),
    "manager": User("manager", "manager", "EPMO Manager", "M. Manager",
                    ALL_SCREENS),
    "sponsor": User("sponsor", "sponsor", "Executive Sponsor", "S. Sponsor",
                    [ALL_SCREENS[0], ALL_SCREENS[4], ALL_SCREENS[5]]),
    "lead": User("lead", "lead", "Black Belt Project Lead", "L. Lead",
                 [ALL_SCREENS[0], ALL_SCREENS[1], ALL_SCREENS[2],
                  ALL_SCREENS[5]]),
    "specialist": User("specialist", "specialist", "CI Specialist",
                       "C. Specialist",
                       [ALL_SCREENS[0], ALL_SCREENS[1], ALL_SCREENS[2]]),
}


class AuthService:
    @staticmethod
    def authenticate(username: str, password: str) -> User | None:
        user = USERS.get((username or "").strip().lower())
        if user and user.password == password:
            return user
        return None

    @staticmethod
    def demo_credentials() -> list[tuple[str, str, str]]:
        return [(u.username, u.password, u.role) for u in USERS.values()]
