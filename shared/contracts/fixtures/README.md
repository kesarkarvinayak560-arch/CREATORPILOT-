# Contract fixtures

Valid example payloads, one per contract model, named `<Model>.json`. Contract
tests (`shared/tests`, `tests/contract`) load every fixture and validate it
against its model, so a breaking contract change fails CI before it reaches
another service.
