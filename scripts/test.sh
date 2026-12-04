#!/usr/bin/env bash
# Тест: 1) приложение и связь с БД; 2) данные БД = данные веб-страницы
set -euo pipefail
: "${APP_PORT:?APP_PORT is not set}"
BASE="http://localhost:${APP_PORT}"
mkdir -p test-results

echo "1. Health check (app + database)"
curl -fsS "$BASE/health" | tee test-results/health.json
echo
grep -q '"db": "connected"' test-results/health.json

echo "2. Compare database rows with web page"
docker-compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -At -c "SELECT id, name FROM items ORDER BY id"' \
  > test-results/db.txt
curl -fsS "$BASE/" > test-results/page.html
sed -n 's:^<tr><td>\(.*\)</td><td>\(.*\)</td></tr>$:\1|\2:p' test-results/page.html > test-results/web.txt

test -s test-results/db.txt   # пустая таблица = тест не пройден
diff -u test-results/db.txt test-results/web.txt
echo "OK: $(wc -l < test-results/db.txt) rows match"
