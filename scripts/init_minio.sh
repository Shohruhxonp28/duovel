#!/usr/bin/env sh
# Create MinIO bucket on first run
set -e

MINIO_ALIAS="local"
BUCKET="${MINIO_BUCKET_NAME:-duovel}"
ENDPOINT="http://minio:9000"
USER="${MINIO_ROOT_USER:-minioadmin}"
PASS="${MINIO_ROOT_PASSWORD:-minio_secret}"

echo "Waiting for MinIO to be ready..."
until curl -sf "${ENDPOINT}/minio/health/live"; do
  sleep 2
done

echo "MinIO is ready. Configuring..."
mc alias set ${MINIO_ALIAS} ${ENDPOINT} ${USER} ${PASS}

# Create bucket if it doesn't exist
if ! mc ls ${MINIO_ALIAS}/${BUCKET} > /dev/null 2>&1; then
  mc mb ${MINIO_ALIAS}/${BUCKET}
  mc anonymous set public ${MINIO_ALIAS}/${BUCKET}
  echo "Bucket '${BUCKET}' created and set to public."
else
  echo "Bucket '${BUCKET}' already exists."
fi
