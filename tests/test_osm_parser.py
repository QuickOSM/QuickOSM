"""Tests for the parser of the osm data."""

import unittest

from qgis.core import Qgis

from QuickOSM.core.parser.osm_parser import OsmParser, _geopackage_fields
from QuickOSM.definitions.format import Format
from tests.definitions import data_path


def test_geopackage_field_mapping():
    """Reserve existing suffixes and preserve the input expressions and names."""
    names = ['FID', 'fId_2', 'geom', 'GEOM_2', 'École', 'école', 'ÉCOLE', 'name']
    fields = [{'name': name, 'expression': f'"{name}"', 'type': 10} for name in names]
    expected = ['FID_3', 'fId_2', 'geom_3', 'GEOM_2', 'École', 'école', 'ÉCOLE_2', 'name']

    result = _geopackage_fields(fields)

    assert [field['name'] for field in fields] == names
    assert [field['name'] for field in result] == expected
    assert [field['expression'] for field in result] == [f'"{name}"' for name in names]


def test_geopackage_field_conflicts(tmp_path):
    """Keep distinct tag values even when GeoPackage column names collide."""
    osm = tmp_path / 'tags.osm'
    osm.write_text(
        '<osm version="0.6" generator="test"><node id="1" lat="1" lon="2">'
        '<tag k="todo" v="first"/><tag k="TODO" v="second"/>'
        '<tag k="todo_2" v="existing"/><tag k="fid" v="identifier"/>'
        '<tag k="geom" v="geometry"/><tag k="note:fr" v="bonjour"/>'
        '</node></osm>',
        encoding='utf-8',
    )
    parser = OsmParser(
        osm_file=str(osm),
        layers=['points'],
        layer_name='tags',
        output_dir=str(tmp_path),
        output_format=Format.GeoPackage,
        key=['todo'],
    )
    layer = parser.processing_parse()['points']['vector_layer']
    feature = next(layer.getFeatures())
    assert feature['todo'] == 'first'
    assert feature['TODO_3'] == 'second'
    assert feature['todo_2'] == 'existing'
    assert feature['fid_2'] == 'identifier'
    assert feature['geom_2'] == 'geometry'
    assert feature['note:fr'] == 'bonjour'
    assert feature['full_id'] == 'n1'


class TestOsmParser(unittest.TestCase):
    """Tests for the parser of the osm data."""

    def setUp(self):
        self.maxDiff = None

        self.file = data_path('osm_parser', 'map.osm')

    def test_parser(self):
        """Test if the osm parser output is as expected."""

        parser = OsmParser(
            osm_file=self.file,
            layers=['points'],
            layer_name='layer_name',
        )

        layers = parser.processing_parse()

        tags_expected = [
            'full_id',
            'osm_id',
            'osm_type',
            'osm_version',
            'osm_timestamp',
            'osm_uid',
            'osm_user',
            'osm_changeset',
            'entrance',
            'website',
            'official_name',
            'office',
            'contact:street',
            'contact:postcode',
            'contact:phone',
            'contact:housenumber',
            'contact:city',
            'recycling_type',
            'recycling:green_waste',
            'material',
            'emergency',
            'telecom:medium',
            'telecom',
            'street_cabinet',
            'ref:FR:Orange:NRO',
            'ref:FR:Orange',
            'ref',
            'owner',
            'man_made',
            'natural',
            'shelter',
            'network',
            'covered',
            'bench',
            'wheelchair',
            'stamping_machine',
            'ref:FR:LaPoste',
            'opening_hours',
            'atm',
            'recycling:paper',
            'recycling:glass',
            'motor_vehicle',
            'foot',
            'bollard',
            'bicycle',
            'ref:FR:FINESS',
            'opening_hours:covid19',
            'healthcare',
            'dispensing',
            'amenity',
            'shop',
            'operator',
            'brand:wikipedia',
            'brand:wikidata',
            'brand',
            'addr:street',
            'addr:postcode',
            'addr:city',
            'public_transport',
            'name',
            'highway',
            'bus',
            'barrier',
        ]
        features_expected = 52
        geom_type_expected = Qgis.WkbType.Point

        self.assertEqual(layers['points']['tags'], tags_expected)
        self.assertEqual(layers['points']['featureCount'], features_expected)
        self.assertEqual(layers['points']['geomType'], geom_type_expected)

    def test_subset_parser(self):
        """Test if we can select a subset of a file."""

        parser = OsmParser(
            osm_file=self.file,
            layers=['points'],
            layer_name='layer_name',
            key=['highway'],
            subset=True,
            subset_query="highway='bus_stop'",
        )

        layers = parser.processing_parse()

        tags_expected = [
            'full_id',
            'osm_id',
            'osm_type',
            'osm_version',
            'osm_timestamp',
            'osm_uid',
            'osm_user',
            'osm_changeset',
            'highway',
            'shelter',
            'covered',
            'public_transport',
            'name',
            'bus',
        ]
        features_expected = 3
        geom_type_expected = Qgis.WkbType.Point

        self.assertEqual(layers['points']['tags'], tags_expected)
        self.assertEqual(layers['points']['featureCount'], features_expected)
        self.assertEqual(layers['points']['geomType'], geom_type_expected)


if __name__ == '__main__':
    unittest.main()
