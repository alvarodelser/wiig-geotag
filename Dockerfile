FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Flair Spanish large (XLM-R + character LM, F1=90.54) finds the place
# mentions. Pulled at build time so the first request is fast.
RUN python -c "from flair.models import SequenceTagger; SequenceTagger.load('flair/ner-spanish-large')"

COPY scripts ./scripts
COPY api ./api
COPY nlp ./nlp

# The GeoNames gazetteer for Spain (HTTPS download from geonames.org, no DB).
RUN python scripts/build_geonames_es.py --out nlp/geotagger/data/geonames_es.tsv \
 && test -f nlp/geotagger/data/geonames_es.tsv

EXPOSE 8000

# /readyz needs the models loaded here and wiig-nli up.
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/readyz', timeout=4).status == 200 else 1)"

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
