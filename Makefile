PYTHON := python3
VENV := .venv
ACTIVATE := . $(VENV)/bin/activate

.PHONY: help venv install samples run clean

help:
	@printf "Targets disponibles:\n"
	@printf "  make venv     - crea el entorno virtual\n"
	@printf "  make install  - instala dependencias\n"
	@printf "  make samples  - genera documentos de prueba\n"
	@printf "  make run      - ejecuta la PoC\n"
	@printf "  make clean    - limpia outputs y logs\n"

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(ACTIVATE) && pip install --upgrade pip && pip install -r requirements.txt

samples:
	$(ACTIVATE) && python -m poc_anon.src.generate_samples

run:
	$(ACTIVATE) && python -m poc_anon.src.main

clean:
	rm -f poc_anon/output_docs/*
	rm -f poc_anon/logs/*
