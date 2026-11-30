FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# PORT peut être défini localement (par défaut 5001) ; aucun hébergeur cloud requis.
ENV PORT=5001
EXPOSE 5001

CMD gunicorn "wsgi:app" --bind 0.0.0.0:${PORT:-5001}
