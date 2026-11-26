# wiig-geotag/api/models.py
from typing import Literal

from pydantic import BaseModel, Field


class GeotagRequest(BaseModel):
    request_id: str | None = None
    text:       str
    headline:   str = ""
    debug:      bool = False        # include per-stage `trace` in the response


class GeoEntity(BaseModel):
    text:        str
    type:        Literal["region", "city", "street", "location"]
    name:        str | None = None
    geonames_id: int | None = None
    admin1_code: str | None = None
    city_id:     int | None = None
    city_name:   str | None = None
    edge_ids:    list[int] = []
    lat:         float | None = None
    lon:         float | None = None
    confidence:  float = Field(default=1.0, ge=0.0, le=1.0)


class GeotagResponse(BaseModel):
    request_id: str | None = None
    places:     list[GeoEntity]
    trace:      dict | None = None      # per-stage internals when debug=True
