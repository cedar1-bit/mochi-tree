#!/bin/zsh
cd "$(dirname "$0")"
PORT=8099
while lsof -iTCP:$PORT -sTCP:LISTEN -t >/dev/null 2>&1; do
  PORT=$((PORT + 1))
done
echo "正在启动拉花麻薯圣诞树本地服务：http://127.0.0.1:${PORT}/"
(sleep 1 && open "http://127.0.0.1:${PORT}/") &
exec python3 -m http.server "$PORT" --bind 127.0.0.1
