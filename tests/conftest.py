"""Pytest configuration.

The QGIS application, a stubbed iface and Processing are set up by pytest-qgis.

Nominatim is mocked, so the tests can run without internet, except the ones
marked with `internet`, which are not launched by default, see `pyproject.toml`.
"""

import json

from unittest import mock

import pytest
import qgis.utils

from qgis.core import QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QLocale

from QuickOSM.core.api.nominatim import Nominatim
from QuickOSM.core.exceptions import NominatimBadRequest
from QuickOSM.quick_osm_processing.provider import Provider
from tests.definitions import data_path

# Nominatim responses saved in tests/data/nominatim, by searched place.
# Any other search returns no result, as Nominatim does for an unknown place.
NOMINATIM_RESPONSES = {
    'Montpellier': 'search.json',
    'La Souterraine': 'souterraine.json',
    'CosWos': 'coswos.json',
}

# Tests are written in English, whatever the language of the computer.
QLocale.setDefault(QLocale('en_US'))
QgsSettings().setValue('locale/userLocale', 'en_US')

# QuickOSM checks that the Processing plugin is enabled.
qgis.utils.plugins.setdefault('processing', mock.MagicMock())


@pytest.fixture(autouse=True, scope='session')
def quickosm_provider(qgis_processing):
    """Register the QuickOSM Processing provider for the whole session."""
    provider = Provider()
    QgsApplication.processingRegistry().addProvider(provider)
    yield provider
    QgsApplication.processingRegistry().removeProvider(provider)


@pytest.fixture(autouse=True)
def mock_nominatim(request, monkeypatch):
    """Replace the requests to a remote Nominatim server by the saved responses.

    Requests to a local server are not mocked, to test the network errors.
    """
    if request.node.get_closest_marker('internet'):
        return

    real_query = Nominatim.query

    def query(self, query: str) -> dict:
        if self._url.host() in ('localhost', '127.0.0.1'):
            return real_query(self, query)
        response = NOMINATIM_RESPONSES.get(query)
        if not response:
            raise NominatimBadRequest(query)
        with open(data_path('nominatim', response), encoding='utf8') as json_file:
            return json.load(json_file)

    monkeypatch.setattr(Nominatim, 'query', query)
