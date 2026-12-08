"""Central registry for the Game Development Crew."""

from app.crews import game_dev

CREW_MODULES = {
    "game_dev": game_dev,
}


def list_crews() -> list[dict]:
    """Return metadata for registered crews."""
    return [mod.CREW_META for mod in CREW_MODULES.values()]


def get_crew_module(crew_id: str):
    """Look up a crew module by its ID, raising KeyError if unknown."""
    if crew_id not in CREW_MODULES:
        raise KeyError(f"Unknown crew_id: {crew_id}")
    return CREW_MODULES[crew_id]
