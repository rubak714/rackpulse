# Rubaiya's note: `make test` and `make lint` before every push. My safety glasses for code.

# Shortcuts for the commands I run most. `make help` lists them.

.PHONY: help install test lint format demo clean

help:
	@echo "make install  install RackPulse with dev tools"
	@echo "make test     run the tests"
	@echo "make lint     lint and check formatting"
	@echo "make format   format the code"
	@echo "make demo     run a night shift and write reports to out/"
	@echo "make clean    remove generated files"

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests
	ruff format --check src tests

format:
	ruff format src tests

demo:
	rackpulse triage
	rackpulse handover -o out/handover.md
	rackpulse rca --all -o out/rca
	rackpulse dashboard -o out/hall.html

clean:
	rm -rf out .pytest_cache .ruff_cache build dist *.egg-info
