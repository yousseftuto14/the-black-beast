FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# PORT est fourni par l'hébergeur (Render, Railway, Fly.io...).
ENV PORT=5001
EXPOSE 5001

CMD ["python", "server_communaute.py"]
