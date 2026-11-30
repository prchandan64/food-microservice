#!/usr/bin/env bash
set -euo pipefail

# Build and push Food Microservice production images to Docker Hub
# Usage: DOCKERHUB_USERNAME=<user> IMAGE_TAG=latest ./docker-hub-publish.sh

DOCKERHUB_USERNAME="${DOCKERHUB_USERNAME:?Set DOCKERHUB_USERNAME}"
IMAGE_TAG="${IMAGE_TAG:-latest}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

echo "Building ${DOCKERHUB_USERNAME}/campus-food-backend:${IMAGE_TAG}..."
docker build -t "${DOCKERHUB_USERNAME}/campus-food-backend:${IMAGE_TAG}" "${ROOT_DIR}/services/food"

echo "Building ${DOCKERHUB_USERNAME}/campus-food-frontend:${IMAGE_TAG}..."
docker build -t "${DOCKERHUB_USERNAME}/campus-food-frontend:${IMAGE_TAG}" "${ROOT_DIR}/frontend"

echo "Pushing images to Docker Hub (ensure 'docker login' is completed)..."
docker push "${DOCKERHUB_USERNAME}/campus-food-backend:${IMAGE_TAG}"
docker push "${DOCKERHUB_USERNAME}/campus-food-frontend:${IMAGE_TAG}"

echo "Docker Hub publish complete."
