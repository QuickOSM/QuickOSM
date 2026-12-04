# Tests in Docker, with a QGIS version and extra pytest arguments if needed:
# make tests QGIS_VERSION=4.4 ARGS="-k processing"
tests:
	@.docker/tests.sh $(ARGS)

# Processing documentation in docs/processing, with QGIS 4.4
processing-doc:
	@.docker/processing_doc.sh

lint:
	pre-commit run --all-files

# QGIS Desktop with the plugin of this repository enabled, in a QGIS profile stored in .qgis-profiles.
# The OSM copyright dialog is already acknowledged in this profile.
# QGIS3.ini or QGIS4.ini is used, according to the QGIS version.
QGIS_INI = $(addprefix $(CURDIR)/.qgis-profiles/profiles/dev/QGIS/,QGIS3.ini QGIS4.ini)
$(QGIS_INI):
	@mkdir -p "$(@D)"
	@printf '[PythonPlugins]\nQuickOSM=true\n\n[QuickOSM]\ncopyright_dialog=OpenStreetMap\n' > "$@"

qgis-desktop: | $(QGIS_INI)
	QGIS_PLUGINPATH="$(CURDIR)" qgis --profiles-path "$(CURDIR)/.qgis-profiles" --profile dev

# Same, with QGIS Desktop from the qgis/qgis Docker image, 4.4 by default:
# make qgis-desktop-docker QGIS_VERSION=3.44
qgis-desktop-docker: | $(QGIS_INI)
	@.docker/qgis_desktop.sh

.PHONY: tests processing-doc lint qgis-desktop qgis-desktop-docker
