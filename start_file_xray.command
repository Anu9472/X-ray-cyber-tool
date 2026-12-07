#!/bin/zsh

# Double-click this file on macOS to start File X-Ray.
set -e
cd "${0:A:h}"

if [[ ! -x .venv/bin/python ]]; then
  echo "Creating the Python environment..."
  python3 -m venv .venv
fi

if ! .venv/bin/python -c 'import flask' 2>/dev/null; then
  echo "Installing File X-Ray requirements..."
  .venv/bin/python -m pip install -r requirements.txt
fi

echo "Starting File X-Ray at http://127.0.0.1:5050"
PORT=5050 .venv/bin/python app.py &
server_pid=$!

cleanup() {
  kill "$server_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

for attempt in {1..30}; do
  if curl -fsS http://127.0.0.1:5050/api/health >/dev/null 2>&1; then
    open http://127.0.0.1:5050
    echo "File X-Ray is ready. Keep this window open while using the tool."
    wait "$server_pid"
    exit $?
  fi
  sleep 0.2
done

echo "File X-Ray could not start. Check the messages above."
exit 1
