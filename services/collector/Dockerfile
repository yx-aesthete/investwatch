FROM python:3.12-slim
WORKDIR /srv
ENV PYTHONPATH=/srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py ./
RUN useradd -r -u 10001 app && mkdir -p /objects && chown app /objects
USER app
CMD ["rq", "worker", "collect", "--url", "redis://redis:6379/0", "--logging_level", "WARNING"]
