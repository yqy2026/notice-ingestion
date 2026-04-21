PYTHON ?= python3
PYTEST ?= pytest

.PHONY: test

test:
	$(PYTEST) -q
