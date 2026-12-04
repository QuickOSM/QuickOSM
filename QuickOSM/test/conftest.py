"""Pytest configuration.

The QGIS application, a stubbed iface and Processing are set up by pytest-qgis.
"""

from unittest import mock

import pytest
import qgis.utils

from qgis.core import QgsApplication

from QuickOSM.quick_osm_processing.provider import Provider

# QuickOSM checks that the Processing plugin is enabled.
qgis.utils.plugins.setdefault('processing', mock.MagicMock())


@pytest.fixture(autouse=True, scope='session')
def quickosm_provider(qgis_processing):
    """Register the QuickOSM Processing provider for the whole session."""
    provider = Provider()
    QgsApplication.processingRegistry().addProvider(provider)
    yield provider
    QgsApplication.processingRegistry().removeProvider(provider)
