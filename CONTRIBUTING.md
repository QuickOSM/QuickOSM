# Contributing

This project is hosted on GitHub.

[Visit GitHub](https://github.com/QuickOSM/QuickOSM/){: .md-button .md-button--primary }

## Scripts

We provide a Makefile which helps the developers to:

* run tests,
* build the documentation (Processing algorithms)

## Translation

The UI is available on [Transifex](https://www.transifex.com/quickosm/gui/), no development
knowledge is required. [![Transifex 🗺](https://github.com/QuickOSM/QuickOSM/actions/workflows/transifex.yml/badge.svg)](https://github.com/QuickOSM/QuickOSM/actions/workflows/transifex.yml)

## Code

SQL and Python are covered by unittests with Docker.

[![Tests 🎳](https://github.com/QuickOSM/QuickOSM/actions/workflows/ci.yml/badge.svg)](https://github.com/QuickOSM/QuickOSM/actions/workflows/ci.yml)

```bash
pip install -r requirements/dev.txt
pre-commit install
make lint
make tests
```

* For panels, you can find a quick diagram in the `doc` folder.
* For tests, they are launched with `pytest`, with the [pytest-qgis](https://github.com/osgeosuomi/pytest-qgis)
  and [pytest-qt](https://pytest-qt.readthedocs.io) plugins (`requirements/test.txt`).
  pytest-qgis sets up the QGIS application and a stubbed `iface`, the QuickOSM Processing provider is registered
  in `tests/conftest.py`. New tests should be written as pytest functions, using fixtures such as
  `qtbot` or `qgis_iface`. Older tests are still `unittest` classes.
  * They are launched on GitHub Actions, you can check the [CI status](https://github.com/QuickOSM/QuickOSM/actions/workflows/ci.yml) on each commits and pull requests.
  * You can launch them locally:
     * `make tests` using Docker, with QGIS 3.44 by default.
        * Another QGIS version can be used, with any `qgis/qgis` tag available on [Docker Hub](https://hub.docker.com/r/qgis/qgis/tags): `make tests QGIS_VERSION=4.2`.
        * Or step by step: `make start_tests`, then `make run_tests` as many times as needed, then `make stop_tests`.
        * Extra pytest arguments can be given: `cd .docker && ./exec.sh -k processing`.
        * If you are using docker, do not forget to update your image from time to time `docker pull qgis/qgis:latest`.
     * With `python3 -m pytest`, from a Python environment where `qgis` can be imported,
       after `pip install -r requirements/test.txt`.

  * Tests don't need internet: Nominatim responses are saved in `tests/data/nominatim` and Overpass is replaced
    by a local server. A few tests checking the real servers are marked with `internet` and are not launched by
    default, use `-m internet` to launch them, e.g. `cd .docker && ./exec.sh -m internet`.

## Documentation

[![Documentation 📚](https://github.com/QuickOSM/QuickOSM/actions/workflows/publish-doc.yml/badge.svg)](https://github.com/QuickOSM/QuickOSM/actions/workflows/publish-doc.yml)

The documentation is using [MkDocs](https://www.mkdocs.org/) with [Material](https://squidfunk.github.io/mkdocs-material/) :

```bash
pip install -r requirements/doc.txt
mkdocs serve
```

* Processing algorithms documentation can be generated with:

```bash
make processing-doc
```
