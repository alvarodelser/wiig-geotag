# wiig-geotag/api/main.py
"""Geotagging Spanish text: finds place mentions (Flair NER), resolves them
against the GeoNames gazetteer for Spain and the b4c cities API, and uses NLI
to type places and break ties. The NLI model is wiig-nli's, called over
wiig-net, not a second copy here."""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response

from api.warmth import get_missing, mark_warm

logging.basicConfig(
    level=os.environ.get("NLP_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("wiig_geotag")


@asynccontextmanager
async def lifespan(app: FastAPI):
    import torch
    import flair as _flair_lib

    # Set Flair's device before any model loads.
    _flair_lib.device = torch.device(os.environ.get("NER_DEVICE", "cpu"))

    from nlp.geotagger import ner as _ner
    from nlp.geotagger import service as _geo_svc

    _ner._ensure_loaded()
    _geo_svc.load()
    mark_warm("geotag")
    log.info("wiig-geotag ready")
    yield
    log.info("wiig-geotag shutting down")


app = FastAPI(title="wiig-geotag", lifespan=lifespan)


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
def readyz(response: Response) -> dict:
    from nlp import nli
    missing = get_missing({"geotag"})
    if not nli.ready():
        missing.append("wiig-nli")
    if missing:
        response.status_code = 503
        return {"status": "warming", "missing": missing}
    return {"status": "ready"}


from api.routers import geotag as _geotag_router  # noqa: E402
app.include_router(_geotag_router.router)
