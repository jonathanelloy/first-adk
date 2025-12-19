#!/usr/bin/env bash
set -e

echo "Please input Google API key:"
read GOOGLE_API_KEY

echo "Please input Financial Modeling Prep API key:"
read FMP_API_KEY

echo "Copying .env.sample to .env..."
cp ./fmp_agent/.env.sample ./fmp_agent/.env

echo "Updating API keys in .env..."
tmpfile=$(mktemp)

sed \
  -e "s|^GOOGLE_API_KEY=.*|GOOGLE_API_KEY=${GOOGLE_API_KEY}|" \
  -e "s|^FINANCIAL_MODELING_PREP_API_KEY=.*|FINANCIAL_MODELING_PREP_API_KEY=${FMP_API_KEY}|" \
  ./fmp_agent/.env > "$tmpfile"

mv "$tmpfile" ./fmp_agent/.env

echo "Starting ADK web server on port 8000..."
adk web --port 8000
