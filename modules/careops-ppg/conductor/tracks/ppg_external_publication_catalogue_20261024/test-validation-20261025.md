# Focused external-catalogue test validation — 25 October 2026

The focused offline Python tests for the catalogue payload contract, coverage
audit, source-handoff consumer and sourcing/catalogue bridge passed: **30 tests,
0 failures**. They ran with the repo-local Python 3.15.1 environment at
`.local/external-catalogue-20261024/source-consumer-v1/.venv/bin/python`, where
the required `jsonschema` `date-time` and `uri` format checkers were present:

```sh
PYTHONPATH=. .local/external-catalogue-20261024/source-consumer-v1/.venv/bin/python \
  scripts/run_portable_tests.py \
  tests.test_external_catalogue \
  tests.test_external_coverage \
  tests.test_external_source_handoff \
  tests.test_sourcing_catalogue_bridge \
  --python-only
```

This is focused local contract evidence. It does not establish native catalogue
readback, complete source/edition coverage, integrated producer qualification,
browser acceptance, recovery over the full denominator, or clinical
applicability. The catalogue and standards-sourcing tracks remain partial under
their current acceptance gates.
