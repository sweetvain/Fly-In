from typing import List, Set
from collections import deque
from models import Zone, ZoneType


class Pathfinder:
    def __init__(self, zones: dict[str, Zone]):
        self.zones = zones

    def find_shortest_path(self, start: Zone, end: Zone) -> List[Zone]:
        """Algorithme BFS pour trouver le chemin le plus court."""
        if start == end:
            return [start]

        # File pour le BFS : contient des listes (chemins)
        queue = deque([[start]])
        # Ensemble des zones déjà visitées pour éviter les boucles
        visited: Set[Zone] = {start}

        while queue:
            path = queue.popleft()
            current_zone = path[-1]

            if current_zone == end:
                return path

            neighbors_sorted = sorted(
                current_zone.neighbors,
                key=lambda z: 0 if z.zone_type == ZoneType.PRIORITY else 1
            )
            for neighbor in neighbors_sorted:
                # On ignore les zones bloquées
                if (neighbor not in visited
                        and neighbor.zone_type != ZoneType.BLOCKED):
                    visited.add(neighbor)
                    new_path = list(path)
                    new_path.append(neighbor)
                    queue.append(new_path)

        return []
