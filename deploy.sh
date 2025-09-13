#!/bin/bash

set -e

# Configuration
PROJECT_ID=$(gcloud config get-value project)
REPO="cv-creator"
LOCATION="us-central1"
IMAGE="cv-creator-agent"
SERVICE_NAME="cv-creator-agent"
VERSION="1.0.0"
GAR_TAG=$LOCATION-docker.pkg.dev/$PROJECT_ID/$REPO/$IMAGE:$VERSION

echo "🚀 Deploying CV Creator Agent to Google Cloud Run..."
echo "📝 Project: $PROJECT_ID"
echo "📍 Location: $LOCATION"
echo "🏷️  Tag: $GAR_TAG"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Make sure to set environment variables manually in Cloud Run."
    echo "You can copy .env.example to .env and fill in your values."
fi

# Create repository if it doesn't exist
echo "📦 Creating Docker repository..."
gcloud artifacts repositories create $REPO \
    --repository-format=docker \
    --location=$LOCATION \
    --description="CV Creator Agent Docker repository" \
    --project=$PROJECT_ID 2>/dev/null || echo "Repository already exists"

# Build and push image
echo "🔨 Building Docker image..."
gcloud builds submit --tag $GAR_TAG

# Create service account if it doesn't exist
echo "👤 Setting up service account..."
gcloud iam service-accounts create cv-creator \
    --description="CV Creator Agent service account" \
    --display-name="CV Creator" 2>/dev/null || echo "Service account already exists"

# Deploy to Cloud Run
echo "🚢 Deploying to Cloud Run..."

# Build env vars from .env file if it exists
ENV_VARS=""
if [ -f ".env" ]; then
    ENV_VARS=$(awk '!/^#/ && NF && !/^PORT=/ {printf "--set-env-vars %s ", $0}' .env | sed 's/--set-env-vars //' | sed 's/ $//')
    if [ ! -z "$ENV_VARS" ]; then
        ENV_VARS="--set-env-vars $ENV_VARS"
    fi
fi

gcloud run deploy $SERVICE_NAME \
    --image=$GAR_TAG \
    --max-instances=10 \
    --min-instances=0 \
    --allow-unauthenticated \
    --region=$LOCATION \
    --memory=4Gi \
    --cpu=2 \
    --timeout=300 \
    --concurrency=80 \
    --session-affinity \
    --service-account=cv-creator@$PROJECT_ID.iam.gserviceaccount.com \
    $ENV_VARS \
    --quiet

echo "✅ Deployment complete!"
echo "🌐 Your CV Creator Agent is now live!"

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$LOCATION --format='value(status.url)')
echo "🔗 Service URL: $SERVICE_URL"
echo ""
echo "📋 Next steps:"
echo "1. Visit $SERVICE_URL to access your CV Creator Agent"
echo "2. Upload a resume and job description to test the application"
echo "3. Monitor logs with: gcloud logs tail /projects/$PROJECT_ID/logs/run.googleapis.com%2Fstdout --limit=50"
echo ""
echo "🔧 To update the deployment:"
echo "1. Make your changes to the code"
echo "2. Run ./deploy.sh again"