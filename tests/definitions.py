"""Definitions and helpers for the tests."""

from pathlib import Path

# For "La Souterraine" town
# It used in tests, these values must be changed from time to time :/
TOWN_NAME = 'La Souterraine'
TOWN_COORDS = '46.2374832,1.4857176'


def data_path(*args: str) -> str:
    """Get the path to a file in the tests data folder, e.g. data_path('overpass', 'bad_query.xml')."""
    return str(Path(__file__).parent.joinpath('data', *args))
