import sys
from parser_utils import Parser, ParsingError
from pathfinder import Pathfinder
from engine import SimulationEngine
from models import Drone


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3 main.py <map_file>")
        return

    map_file = sys.argv[1]

    print(f"--- Parsing {map_file} ---\n")

    parser = Parser()
    try:
        parser.parse_file(map_file)
        parser.validate_graph()
    except ParsingError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print("Parsing successful!")
    print(f"Drones: {parser.nb_drones}")
    print(f"Zones: {len(parser.zones)}")
    start_name = (
        parser.start_hub.name
        if parser.start_hub
        else "NOT FOUND"
    )
    print(f"Start: {start_name}\n")

    # After validate_graph(), start_hub and end_hub are not None
    assert parser.start_hub is not None
    assert parser.end_hub is not None

    finder = Pathfinder(parser.zones)
    path = finder.find_shortest_path(
        parser.start_hub, parser.end_hub
    )

    if not path:
        print("Error: No path found between start and end")
        sys.exit(1)

    drones = [
        Drone(i + 1, parser.start_hub) for i in range(parser.nb_drones)
    ]

    print(f"--- Simulation on {sys.argv[1]} ---\n")
    engine = SimulationEngine(drones, path, parser.connections)
    engine.run()


if __name__ == "__main__":
    main()
