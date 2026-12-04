# Tests in Docker, with a QGIS version and extra pytest arguments if needed:
# make tests QGIS_VERSION=4.4 ARGS="-k processing"
tests:
	@.docker/tests.sh $(ARGS)

# Processing documentation in docs/processing, with QGIS 4.4
processing-doc:
	@.docker/processing_doc.sh

lint:
	pre-commit run --all-files

.PHONY: tests processing-doc lint
