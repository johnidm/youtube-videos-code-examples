FROM python:3.12.3-alpine3.19

WORKDIR /app

RUN pip install --no-cache-dir Flask

COPY . /app

CMD ["python", "-m", "http.server"]