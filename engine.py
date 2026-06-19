from typing import List
from models import Drone, Zone, Connection, ZoneType


class SimulationEngine:
    def __init__(self,
                 drones: List[Drone],
                 path: List[Zone],
                 connections: List[Connection]
                 ):
        self.drones = drones
        self.path = path
        self.connections = connections
        self.turn = 0
        self.finished_drones: List[Drone] = []

    def _get_connection(self, z1: Zone, z2: Zone) -> Connection:
        """Trouve l'objet Connection reliant deux zones."""
        for c in self.connections:
            if (z1 in c.zones and z2 in c.zones):
                return c
        raise ValueError(f"ERROR: pas de connection entre {z1.name} et "
                         f"{z2.name}")

    def run(self) -> None:
        # Placement initial au start_hub
        start_zone = self.path[0]
        for drone in self.drones:
            start_zone.current_drones.append(drone.id)

        while len(self.finished_drones) < len(self.drones):
            self.turn += 1
            mtt = []
            # On garde trace de qui a déjà bougé
            moved_this_turn_ids = set()

            # 1. Traitement des drones qui terminent un transit (RESTRICTED)
            for drone in self.drones:
                if drone.is_in_flight():
                    drone.turns_remaining -= 1
                    if drone.turns_remaining == 0:
                        dest = drone.target_zone
                        if (
                            dest is not None and
                            isinstance(drone.current_position, Connection)
                        ):
                            current_pos = drone.current_position
                            current_pos.current_drones.remove(drone.id)
                            drone.current_position = dest
                            dest.current_drones.append(drone.id)
                            mtt.append(
                                f"D{drone.id}-"
                                f"{dest.get_display_name()}"
                            )
                            # BLOQUER pour ce tour
                            moved_this_turn_ids.add(drone.id)

                            if dest == self.path[-1]:
                                self.finished_drones.append(drone)

            # 2. Traitement des drones qui partent d'une Zone
            # On exclut ceux qui viennent d'arriver (moved_this_turn_ids)
            active_drones = [
                d for d in self.drones
                if (
                    d not in self.finished_drones
                    and not d.is_in_flight()
                    and d.id not in moved_this_turn_ids
                )
            ]

            active_drones.sort(
                key=lambda d: (
                    self.path.index(d.current_position)
                    if isinstance(d.current_position, Zone)
                    and d.current_position in self.path
                    else -1
                ),
                reverse=True
            )

            for drone in active_drones:
                if not isinstance(drone.current_position, Zone):
                    continue
                current_zone = drone.current_position
                current_idx = self.path.index(current_zone)

                if current_idx + 1 < len(self.path):
                    next_zone = self.path[current_idx + 1]
                    co = self._get_connection(current_zone, next_zone)

                    if (
                        next_zone.has_capacity()
                        and len(co.current_drones) < co.max_link_capacity
                    ):
                        current_zone.current_drones.remove(drone.id)

                        if next_zone.zone_type == ZoneType.RESTRICTED:
                            drone.current_position = co
                            co.current_drones.append(drone.id)
                            drone.turns_remaining = 1
                            drone.target_zone = next_zone
                        else:
                            drone.current_position = next_zone
                            next_zone.current_drones.append(drone.id)
                            mtt.append(f"D{drone.id}-"
                                       f"{next_zone.get_display_name()}")
                            if next_zone == self.path[-1]:
                                self.finished_drones.append(drone)
            if mtt:
                mtt.sort(key=lambda x: int(x.split('-')[0][1:]))
                print(f"#{self.turn} {' '.join(mtt)}")

        print(f"\nSimulation completed in {self.turn} turns.")
        print(f"Drones arrived: {len(self.finished_drones)}/"
              f"{len(self.drones)}")
