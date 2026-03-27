# PoC ETL PII

PoC pequena y enfocada para procesar documentos desde una carpeta local, detectar PII sensible, generar una version anonimizada y medir el resultado.

## Alcance

- Entrada desde carpeta local
- Soporte para `PDF` con texto seleccionable y `DOCX` simple
- Deteccion de:
  - `PERSON`
  - `EMAIL_ADDRESS`
  - `PHONE_NUMBER`
  - `ID_NUMBER`
- Salida anonimizada en otra carpeta
- Reporte JSON por documento
- Resumen de corrida con metricas basicas

## Estructura

```text
poc_anon/
├── config/
├── input_docs/
├── logs/
├── output_docs/
├── samples/
└── src/
```

## Instalacion

```bash
make install
```

## Generar muestras

```bash
make samples
```

## Ejecutar la PoC

```bash
make run
```

## Resultado esperado

Por cada documento en `poc_anon/input_docs/`:

- archivo anonimizado en `poc_anon/output_docs/`
- reporte JSON en `poc_anon/output_docs/`
- validacion y log por corrida en `poc_anon/logs/`

El resumen agregado queda en `poc_anon/logs/run_summary.json`.
