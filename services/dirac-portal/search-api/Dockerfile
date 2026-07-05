FROM python:3.13-slim

RUN apt-get update \
  && apt-get install -y --no-install-recommends fd-find \
  && ln -s /usr/bin/fdfind /usr/local/bin/fd \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY server.py /app/server.py

EXPOSE 8091

CMD ["python", "/app/server.py"]
