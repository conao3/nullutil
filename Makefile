PYTHON ?= python3

.PHONY: all build test clean

all: build

build:
	$(PYTHON) -m compileall -q src

test: build
	PYTHONPATH=src $(PYTHON) -B -m unittest discover -s tests -v

clean:
	find src -type d -name __pycache__ -prune -exec rm -r {} +
