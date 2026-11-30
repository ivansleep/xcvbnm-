# Architecture

## Services

- **api-gateway** (port 8000): external entrypoint. Validates requests, orchestrates calls to storage.
- **storage** (port 8001): owns domain data (items). In-memory repository.

## Interaction scheme


## Layers and dependencies

Both services follow the same rule: `api -> domain <- storage`.
- `api` knows about `domain` and translates HTTP to domain calls.
- `storage` implements `domain` ports (Protocols).
- `domain` does not import `api`, `storage` or any framework.

## Service boundaries

- **api-gateway** exists to be the single external entrypoint: validation, orchestration, resilience (timeouts, 503).
- **storage** exists to own the data: it is the only place where items are persisted.
- Contracts are agreed via Pydantic schemas (`ItemCreate`, `ItemResponse`) duplicated in both services.

## Resilience

`HttpStorageClient` uses an explicit timeout from settings. On `TimeoutException`,
`ConnectError` or `HTTPStatusError` it raises `StorageUnavailable`; `api` layer
returns HTTP 503 with a stable JSON body and logs an ERROR line. No traceback leaks.
