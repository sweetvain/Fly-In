from typing import List, Optional, Union
from enum import Enum


class ZoneType(Enum):
    NORMAL = "normal"
    RESTRICTED = "restricted"
    PRIORITY = "priority"
    BLOCKED = "blocked"


class Zone:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        zone_type: ZoneType = ZoneType.NORMAL,
        max_drones: int = 1,
        color: Optional[str] = None
    ):
        self.name: str = name
        self.x: int = x
        self.y: int = y
        self.zone_type: ZoneType = zone_type
        self.max_drones: int = max_drones
        self.color: Optional[str] = color

        # Liste des zones adjacentes (pour le graphe)
        self.neighbors: List['Zone'] = []

        # État actuel de la zone pendant la simulation
        # ID des drones présents
        self.current_drones: List[int] = []

    def get_display_name(self) -> str:
        ANSI_COLORS = {
            "red": "\x1b[31m",
            "green": "\x1b[32m",
            "blue": "\x1b[34m",
            "orange": "\x1b[38;5;208m",
            "purple": "\x1b[38;5;5m",
            "black": "\x1b[40m",
            "brown": "\x1b[38;5;223m",
            "maroon": "\x1b[38;5;224m",
            "gold": "\x1b[38;5;214m",
            "darkred": "\x1b[38;5;52m",
            "crimson": "\x1b[38;5;217m",
            "rainbow": "\x1b[38;5;27m",
            "yellow": "\x1b[38;5;184m",
            "reset": "\033[0m"
        }
        if self.color in ANSI_COLORS:
            return (f"{ANSI_COLORS[self.color]}"
                    f"{self.name}{ANSI_COLORS['reset']}")
        return self.name

    def get_movement_cost(self) -> int:
        """Retourne le coût en tours selon le type de zone."""
        if self.zone_type == ZoneType.RESTRICTED:
            return 2
        return 1

    def has_capacity(self) -> bool:
        """Vérifie si la zone peut accueillir un drone supplémentaire."""
        if self.name == "goal":
            return True
        return len(self.current_drones) < self.max_drones

    def __repr__(self) -> str:
        return (f"Zone({self.name}, "
                f"type={self.zone_type.value}, cap={self.max_drones})")


class Connection:
    def __init__(self,
                 zone1: 'Zone',
                 zone2: 'Zone',
                 max_link_capacity: int = 1):
        # Format requis pour l'output
        self.name: str = f"{zone1.name}-{zone2.name}"
        self.zones: tuple['Zone', 'Zone'] = (zone1, zone2)
        self.max_link_capacity: int = max_link_capacity
        # Ids des drones en transit
        self.current_drones: List[int] = []

    def get_other_side(self, zone: 'Zone') -> 'Zone':
        """Retourne la zone à l'autre extrémité de la connexion."""
        return self.zones[1] if zone == self.zones[0] else self.zones[0]


class Drone:
    def __init__(self, drone_id: int, start_zone: 'Zone'):
        self.id: int = drone_id
        self.current_position: Union['Zone', 'Connection'] = start_zone
        self.target_zone: Optional['Zone'] = None
        # pour gerer les zones restricted
        self.turns_remaining: int = 0

    def is_in_flight(self) -> bool:
        return self.turns_remaining > 0
