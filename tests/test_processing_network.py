"""Tests for processing algorithms using network.

Overpass is replaced by a local HTTP server, from pytest-httpserver.
"""

from urllib.parse import unquote

import processing
import pytest

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsProcessingContext,
    QgsProject,
    QgsVectorLayer,
)

from tests.definitions import TOWN_COORDS, TOWN_NAME, data_path

OUTPUTS = ('OUTPUT_POINTS', 'OUTPUT_LINES', 'OUTPUT_MULTILINESTRINGS', 'OUTPUT_MULTIPOLYGONS')


class Overpass:
    """Fake Overpass server, answering an empty OSM file."""

    def __init__(self, httpserver):
        self.httpserver = httpserver
        with open(data_path('overpass', 'empty_osm_file.xml'), encoding='utf8') as osm_file:
            self.httpserver.expect_request('/interpreter', method='POST').respond_with_data(
                osm_file.read(), content_type='text/xml'
            )
        self.url = httpserver.url_for('/interpreter')

    def query(self) -> str:
        """The single Overpass query received by the server, as QuickOSM sends it in production."""
        assert len(self.httpserver.log) == 1
        request, _ = self.httpserver.log[0]
        assert request.method == 'POST'
        assert request.query_string == b'info=QgisQuickOSMPlugin'
        body = request.get_data(as_text=True)
        assert body.startswith('data=')
        return unquote(body.removeprefix('data='))


@pytest.fixture
def overpass(httpserver) -> Overpass:
    """Fake Overpass server."""
    return Overpass(httpserver)


def oql(statement: str) -> str:
    """Expected OQL query for a statement on nodes, ways and relations."""
    lines = '\n'.join(f'    {osm_type}{statement};' for osm_type in ('node', 'way', 'relation'))
    return f'[out:xml] [timeout:25];\n(\n{lines}\n);\n(._;>;);\nout body;'


def oql_in_area(area_id: int) -> str:
    """Expected OQL query for benches in an area."""
    return oql('["amenity"="bench"](area.area_0)').replace(
        '[timeout:25];\n', f'[timeout:25];\n area({area_id}) -> .area_0;\n'
    )


def assert_layers(result: dict):
    """Check that the algorithm returned the four layers."""
    for output in OUTPUTS:
        assert isinstance(result[output], QgsVectorLayer)


def test_process_raw_query(overpass):
    """Test for the process algorithm from a raw query."""
    result = processing.run(
        'quickosm:downloadosmdatarawquery',
        {
            'QUERY': oql_in_area(3600028722),
            'TIMEOUT': 25,
            'SERVER': overpass.url,
            'EXTENT': '3.809971100,3.963647400,43.557942300,43.654612100 [EPSG:4326]',
            'AREA': '',
            'FILE': '',
        },
    )
    assert overpass.query() == oql_in_area(3600028722)
    assert_layers(result)


def test_process_not_spatial_query(overpass):
    """Test for the process algorithm from a not spatial query."""
    result = processing.run(
        'quickosm:downloadosmdatanotspatialquery',
        {'KEY': 'amenity', 'VALUE': 'foo', 'TIMEOUT': 25, 'SERVER': overpass.url},
    )
    assert overpass.query() == oql('["amenity"="foo"]')
    assert_layers(result)


def test_process_in_query(overpass):
    """Test for the process algorithm from an 'in' query, Nominatim is mocked."""
    result = processing.run(
        'quickosm:downloadosmdatainareaquery',
        {'AREA': 'La Souterraine', 'KEY': 'amenity', 'VALUE': 'bench', 'TIMEOUT': 25, 'SERVER': overpass.url},
    )
    assert overpass.query() == oql_in_area(3600118810)
    assert_layers(result)


def test_process_around_query(overpass):
    """Test for the process algorithm from an 'around' query, Nominatim is mocked."""
    result = processing.run(
        'quickosm:downloadosmdataaroundareaquery',
        {
            'AREA': TOWN_NAME,
            'DISTANCE': 1500,
            'KEY': 'amenity',
            'VALUE': 'bench',
            'TIMEOUT': 25,
            'SERVER': overpass.url,
        },
    )
    assert overpass.query() == oql(f'["amenity"="bench"](around:1500, {TOWN_COORDS})')
    assert_layers(result)


def test_process_extent_query(overpass):
    """Test for the process algorithm from an 'extent' query."""
    result = processing.run(
        'quickosm:downloadosmdataextentquery',
        {
            'EXTENT': '3.809971100,3.963647400,43.557942300,43.654612100 [EPSG:4326]',
            'KEY': 'amenity',
            'VALUE': 'bench',
            'TIMEOUT': 25,
            'SERVER': overpass.url,
        },
    )
    assert overpass.query() == oql('["amenity"="bench"]( 43.55794,3.80997,43.65461,3.96364)')
    assert_layers(result)


def test_reprojection_extent_query(overpass):
    """Test for the reprojection from the project CRS.

    The extent is given in EPSG:2154, the query must be in EPSG:4326.
    """
    project = QgsProject()
    project.setCrs(QgsCoordinateReferenceSystem('EPSG:2154'))
    context = QgsProcessingContext()
    context.setProject(project)

    result = processing.run(
        'quickosm:downloadosmdataextentquery',
        {
            'EXTENT': '433888.4776000,435466.5863000,6448484.3786000,6449771.2615000 [EPSG:2154]',
            'KEY': 'landuse',
            'VALUE': '',
            'TIMEOUT': 25,
            'SERVER': overpass.url,
        },
        context=context,
    )
    assert overpass.query() == oql('["landuse"]( 45.0843,-0.3832,45.09649,-0.36385)')
    assert_layers(result)
