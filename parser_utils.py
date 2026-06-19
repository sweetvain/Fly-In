from models import Zone, Connection, ZoneType
from typing import List, Optional, Dict, Any
import re

""" La class parser permet d'extraire
    les informations du fichier texte et
    les transformes en instances de 'Zone'
    et 'connection'
"""


class ParsingError(Exception):
    pass


class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.zones: Dict[str, Zone] = {}
        self.connections: List[Connection] = []
        self.start_hub: Optional[Zone] = None
        self.end_hub: Optional[Zone] = None
        self._nb_drones_set = False

    def _parse_metadata(
        self, metadata_str: str, line_num: int
    ) -> Dict[str, Any]:
        """Extract and validate metadata between brackets."""
        results: Dict[str, Any] = {}

        matches = re.findall(r'(\w+)\s*=\s*(\-?[\w\d]+)', metadata_str)
        for key, value in matches:
            if key in results:
                raise ParsingError(
                    "Metadata '{key}' defined multiple times "
                    f"at line {line_num}"
                )

            if key in ['max_drones', 'max_link_capacity']:
                try:
                    int_value = int(value)
                    if int_value <= 0:
                        raise ValueError
                    results[key] = int_value
                except ValueError:
                    raise ParsingError(
                        f"'{key}' must be a positive integer "
                        f"at line {line_num}"
                    )
            elif key == 'zone':
                try:
                    results[key] = ZoneType(value)
                except ValueError:
                    valid_types = [t.value for t in ZoneType]
                    raise ParsingError(
                        f"Unknown zone type '{value}' at line {line_num}. "
                        f"Valid types: {valid_types}"
                    )
            elif key == 'color':
                if value.isdigit():
                    raise ParsingError(
                        f"Color cannot be a number at line {line_num}"
                    )
                results[key] = value
            else:
                raise ParsingError(
                    f"Unknown metadata key '{key}' at line {line_num}"
                )

        return results

    def _create_zone(self, line: str, line_num: int) -> Zone:
        """Create a Zone object from a cleaned line."""
        metadata_match = re.search(r'\[(.*?)\]', line)
        metadata = (
            self._parse_metadata(metadata_match.group(1), line_num)
            if metadata_match
            else {}
        )

        clean_line = re.sub(r'\[.*?\]', '', line).strip()
        parts = clean_line.split()

        if len(parts) < 4:
            raise ParsingError(
                f"Invalid zone format at line {line_num}. "
                f"Expected: <type>: <name> <x> <y>"
            )

        name = parts[1]
        try:
            x, y = int(parts[2]), int(parts[3])
        except ValueError:
            raise ParsingError(
                f"Coordinates must be integers at line {line_num}"
            )

        if name in self.zones:
            msg = f"Zone '{name}' already defined at line {line_num}"
            raise ParsingError(msg)

        new_zone = Zone(
            name=name,
            x=x,
            y=y,
            zone_type=metadata.get('zone', ZoneType.NORMAL),
            max_drones=metadata.get('max_drones', 2),
            color=metadata.get('color')
        )
        return new_zone

    def parse_file(self, filename: str) -> None:
        """Parse a configuration file with zones and connections."""
        try:
            with open(filename, 'r') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    if (not self._nb_drones_set
                            and not line.startswith('nb_drones:')):
                        raise ParsingError(
                            "Syntax Error: 'nb_drones' must be defined at the "
                            f"very top of the file (line {line_num})"
                        )

                    try:
                        if line.startswith('nb_drones:'):
                            if self._nb_drones_set:
                                raise ParsingError(
                                    "nb_drones defined multiple times "
                                    f"at line {line_num}"
                                )
                            try:
                                value = int(line.split(':')[1].strip())
                                INT_MAX = 2147483647

                                if value <= 0:
                                    raise ValueError
                                if value > INT_MAX:
                                    raise ParsingError(
                                        f"nb_drones ({value}) exceeds INT_MAX "
                                        f"({INT_MAX}) at line {line_num}"
                                    )
                                self.nb_drones = value
                                self._nb_drones_set = True
                            except ValueError:
                                raise ParsingError(
                                    "nb_drones must be a positive integer "
                                    f"at line {line_num}"
                                )

                        elif line.startswith('start_hub:'):
                            if self.start_hub is not None:
                                raise ParsingError(
                                    f"start_hub already defined "
                                    f"at line {line_num}"
                                )
                            self.start_hub = self._create_zone(line, line_num)
                            self.zones[self.start_hub.name] = self.start_hub

                        elif line.startswith('end_hub:'):
                            if self.end_hub is not None:
                                raise ParsingError(
                                    f"end_hub already defined "
                                    f"at line {line_num}"
                                )
                            self.end_hub = self._create_zone(line, line_num)
                            self.zones[self.end_hub.name] = self.end_hub

                        elif line.startswith('hub:'):
                            zone = self._create_zone(line, line_num)
                            self.zones[zone.name] = zone

                        elif line.startswith('connection:'):
                            self._parse_connection(line, line_num)

                    except ParsingError:
                        raise

        except FileNotFoundError:
            raise ParsingError(f"File '{filename}' not found")
        except PermissionError:
            raise ParsingError(
                f"Permission denied reading file '{filename}'"
            )
        except ParsingError:
            raise

    def _parse_connection(self, line: str, line_num: int) -> None:
        """Parse and create a connection between two zones."""
        metadata_match = re.search(r'\[(.*?)\]', line)
        metadata = (
            self._parse_metadata(metadata_match.group(1), line_num)
            if metadata_match
            else {}
        )

        clean_line = (
            re.sub(r'\[.*?\]', '', line)
            .replace('connection:', '')
            .strip()
        )

        if '-' not in clean_line:
            raise ParsingError(
                f"Invalid connection format at line {line_num}. "
                f"Expected: zone1-zone2"
            )

        parts = clean_line.split('-')
        if len(parts) != 2:
            raise ParsingError(
                f"Connection must have exactly 2 zones at line {line_num}"
            )

        z1_name, z2_name = parts[0].strip(), parts[1].strip()

        if not z1_name or not z2_name:
            raise ParsingError(
                f"Zone names cannot be empty at line {line_num}"
            )

        if z1_name == z2_name:
            raise ParsingError(
                f"Cannot connect zone to itself at line {line_num}"
            )

        if z1_name not in self.zones or z2_name not in self.zones:
            raise ParsingError(
                f"Unknown zone at line {line_num}: '{z1_name}' or '{z2_name}'"
            )

        z1, z2 = self.zones[z1_name], self.zones[z2_name]

        if z2 in z1.neighbors:
            return

        new_conn = Connection(
            z1,
            z2,
            max_link_capacity=metadata.get('max_link_capacity', 1)
        )

        z1.neighbors.append(z2)
        z2.neighbors.append(z1)
        self.connections.append(new_conn)

    def validate_graph(self) -> None:
        """Validate that the graph is ready for simulation."""
        if not self.start_hub or not self.end_hub:
            raise ParsingError(
                "File must contain exactly one 'start_hub' and one 'end_hub'"
            )

        if not self._nb_drones_set or self.nb_drones <= 0:
            raise ParsingError(
                "nb_drones must be a positive integer"
            )
