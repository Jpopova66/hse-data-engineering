#!/bin/sh
echo "args: $*"
trap 'echo "SIGTERM received: clean exit"; exit 0' TERM INT
while :; do
  sleep 1 &
  wait $!
done
