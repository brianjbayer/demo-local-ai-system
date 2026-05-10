#!/bin/sh
set -e

if [ -z "$MODEL" ] ; then
  echo "MODEL must be set" 1>&2
  exit 1
fi

echo "Starting Ollama server..."
ollama serve &

echo "Waiting for Ollama server..."
until curl -s http://127.0.0.1:11434 > /dev/null; do
  sleep 1
done

echo "Ollama server up"

echo "Verifying model $MODEL..."
# Pull if model not already present
if ! ollama list | grep -q "$MODEL"; then
  echo "Pulling model: $MODEL"
  ollama pull "$MODEL"
fi

if ! ollama list | grep -q "$MODEL"; then
  echo "Model '$MODEL' NOT present" 1>&2
  exit 1
fi

echo "Model '$MODEL' is present"

echo "Ollama server with model is ready"

# Keep container running in foreground
tail -f /dev/null
