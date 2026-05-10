#!/bin/sh

err_exit() {
  err_code=$1
  err_msg="$2"
  echo "${err_msg} [${err_code}]" 1>&2
  docker compose down # > /dev/null 2>&1
  exit $err_code
}

wait_for_service_to_be_healthy() {
  service=$1
  timer=${3:-30}

  i=0

  echo "Waiting for $service service to be healthy..."
  while [ "$i" -lt "$timer" ]; do
    docker ps --filter "health=healthy" | grep $service &>/dev/null && return 0

    # Otherwise wait
    i=$((i + 1))
    sleep 1
  done

  err_exit 124 "Could not connect to $service in $timer seconds"
}

wait_for_endpoint() {
  name=$1
  endpoint=$2
  timer=${3:-30}

  i=0
  while [ "$i" -lt "$timer" ]; do
    if curl -fsS "$endpoint" >/dev/null 2>&1; then
      return 0
    fi
    i=$((i + 1))
    sleep 1
  done

  err_exit 124 "Could not connect to $name at $endpoint in $timer seconds"
}

wait_for_server_with_model() {
  server=$1
  timer=${3:-300}

  i=0

  echo "Waiting for $server server with model... it takes awhile..."
  while [ "$i" -lt "$timer" ]; do
    docker compose logs "$server" | grep -q "Ollama server with model is ready" && return 0

    # Otherwise wait
    i=$((i + 1))
    sleep 1
  done

  err_exit 124 "Could not connect to server $server with model in $timer seconds"
}
