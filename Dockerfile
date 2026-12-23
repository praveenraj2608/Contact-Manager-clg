FROM node:22-alpine AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
WORKDIR /app/backend
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 CONTACTS_DB_PATH=/data/contacts.db STATIC_DIR=/app/dist
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt gunicorn && mkdir -p /data
COPY backend/ ./
COPY --from=ui /ui/dist /app/dist
VOLUME /data
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "--threads", "4", "app:app"]
