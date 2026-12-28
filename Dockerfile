FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements-api.txt .
RUN --mount=type=secret,id=ca_bundle if [ -f /run/secrets/ca_bundle ]; then export PIP_CERT=/run/secrets/ca_bundle; fi; python -m pip install --no-cache-dir -r requirements-api.txt
COPY --chown=10001:10001 api.py govrag.py respostas.py referencias_lgpd.py fontes.py lgpd.jsonl ./
COPY --chown=10001:10001 web/ web/
USER 10001:10001
EXPOSE 8000
CMD ["python","-m","uvicorn","api:create_app","--factory","--host","0.0.0.0","--port","8000"]
