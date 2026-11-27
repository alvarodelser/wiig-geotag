# wiig-geotag

Places in Spanish text: regions, cities and streets, with GeoNames ids and
coordinates. Taken from nlp_service (its `geotagger` module). FastAPI on port
8000, Flair NER on GPU 0 (`NER_DEVICE=cuda`, ~2-3 GB; `cpu` to run it on the CPU).

| Step | With |
|---|---|
| Find place mentions | `flair/ner-spanish-large` (loaded here) |
| Resolve regions and cities | GeoNames gazetteer for Spain (built into the image) |
| Resolve cities and streets on the b4c platform | b4c cities API (`B4C_API_BASE`, over the internet) |
| Type places, break ties between candidates | **wiig-nli** (`/nli/classify`), over wiig-net. Not a second copy of that model |

**It needs `wiig-nli` up:** `/readyz` says `wiig-nli` is missing until it
answers. It is specific to Spain and to the b4c platform.

| From | URL |
|---|---|
| A container on `wiig-net` | `http://wiig-geotag:8000` |
| The host | None by default. `docker-compose.debug.yml` publishes `127.0.0.1:9909` while you debug |

| Endpoint | What it does |
|---|---|
| `POST /geotag` | `{"text": "...", "headline": "..."}` → `places`. `debug: true` adds a per-stage `trace` |
| `GET /healthz`, `GET /readyz` | Liveness; readiness (models loaded here and wiig-nli reachable) |

## Deploying

Part of the shared AI services on `wiig-net`. Create the network once on the
server, as an internal network, if it doesn't exist:

```sh
docker network create --internal --label org.wiig.role=shared-ai wiig-net
```

```sh
cp .env.example .env    # adjust
docker compose up -d --build
```
