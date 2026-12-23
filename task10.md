task42:
Ты — DevOps-инженер. Ниже Dockerfile для Python-сервиса. Он собирается, но образ весит 1.1 ГБ, содержит компилятор и запускается от root. Перепиши Dockerfile: multi-stage, non-root пользователь, фиксированные версии, .dockerignore, кэш зависимостей. Объясни каждое изменение одной фразой.

Dockerfile:
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["python", "app.py"]

requirements.txt: fastapi==0.110.0, uvicorn==0.29.0, psycopg2-binary==2.9.9

Что вернуть: 1) список проблем; 2) исправленный Dockerfile; 3) .dockerignore; 4) 3 команды локальной проверки (docker build, размер образа, проверка пользователя).
Ограничения: не используй секреты и не меняй базовый образ на alpine без пояснения, почему это совместимо с psycopg2. Не выдумывай флаги pip и docker.

task43:
Ты — DevOps-инженер. Ниже docker-compose.yml. Сервис api не стартует, потому что db ещё не готов, и сервис worker не видит api по имени. Исправь compose: healthcheck для db, depends_on с condition, сеть, переменные окружения через .env, restart-политика. Ничего не добавляй сверх нужного.

docker-compose.yml:
version: "3"
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: postgres
  api:
    build: ./api
    ports:
      - "8000:8000"
    depends_on:
      - db
  worker:
    build: ./worker
    depends_on:
      - api

Что вернуть: 1) список проблем; 2) исправленный docker-compose.yml; 3) пример .env; 4) команду локальной проверки `docker compose config` и объяснение, что она проверяет.
Ограничения: не используй `version` выше 3.8. Не выдумывай ключи compose. Если для condition нужна версия compose — укажи.

task44:
Ты — DevOps-инженер. Ниже GitHub Actions workflow. Он падает: нет кэша, матрица не запускается, секрет используется в PR из форка, артефакт не сохраняется. Исправь workflow и объясни правки.

.github/workflows/ci.yml:
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: 3.11
      - run: pip install -r requirements.txt
      - run: pytest
      - run: echo "${{ secrets.DEPLOY_TOKEN }}" > token.txt

Что вернуть: 1) список проблем; 2) исправленный workflow; 3) команду `actionlint .github/workflows/ci.yml` и что она проверяет; 4) как проверить локально через `act` без реального деплоя.
Ограничения: не выдумывай названия actions. Секреты не должны попадать в артефакты и в логи PR из форков. Не используй `pull_request_target` без обоснования.

task45:
Ты — DevOps-инженер. Ниже .gitlab-ci.yml. Пайплайн запускает тесты на каждом коммите, но не собирает образ и не деплоит на stage. Нужно: стадии test, build, deploy; кэш pip; артефакты тестов; сборка Docker-образа с тегом по commit SHA; деплой только вручную на stage. Исправь и объясни.

.gitlab-ci.yml:
stages:
  - test
test:
  image: python:3.11
  script:
    - pip install -r requirements.txt
    - pytest

Что вернуть: 1) список проблем; 2) исправленный .gitlab-ci.yml; 3) как проверить синтаксис локально (например, через gitlab-ci-lint или yq); 4) чек-лист, что секреты не попадают в артефакты.
Ограничения: не выдумывай ключевые слова GitLab CI. Не используй `only: main` без пояснения. DOCKER_HOST и registry — только как переменные, без хардкода.

task46:
Ты — DevOps-инженер. Ниже Terraform-конфиг для S3-бакета. Нужно: версия провайдера, бакет с versioning и шифрованием, запрет публичного доступа, теги, output с ARN. Проверь конфиг на типичные ошибки и перепиши. Объясни, что можно проверить без AWS-аккаунта.

main.tf:
provider "aws" {
  region = "eu-central-1"
}
resource "aws_s3_bucket" "logs" {
  bucket = "my-logs"
}
resource "aws_s3_bucket_acl" "logs" {
  bucket = aws_s3_bucket.logs.id
  acl    = "public-read"
}

Что вернуть: 1) список проблем и рисков; 2) исправленный main.tf; 3) команды `terraform init -backend=false`, `terraform validate`, `tflint`, `checkov -d .` и что каждая проверяет; 4) объяснение, почему `terraform plan` без аккаунта не сработает.
Ограничения: не выдумывай аргументы ресурсов AWS-провайдера. Не используй реальные имена бакетов и ключи. Если аргумент устарел — пометь.

task47:
Ты — DevOps-инженер. Ниже Ansible-playbook для установки nginx и копирования конфига. Он не идемпотентен и падает при повторном запуске. Исправь: handlers, notify, become, проверка конфига перед reload, теги. Объясни, как проверить локально без удалённого хоста.

playbook.yml:
- hosts: web
  tasks:
    - apt: name=nginx state=present
    - copy: src=nginx.conf dest=/etc/nginx/nginx.conf
    - shell: systemctl restart nginx

Что вернуть: 1) список проблем; 2) исправленный playbook; 3) команды `ansible-lint`, `ansible-playbook --check --diff -i localhost, -c local playbook.yml`; 4) что означает `--check` и почему `shell` мешает идемпотентности.
Ограничения: не выдумывай модули Ansible. Не используй `shell` там, где есть модуль. Не хардкодь пароли.

task48:
Ты — DevOps-инженер. Ниже Kubernetes Deployment и Service. Под не проходит readiness, потому что healthcheck на неверном порту, а Service не находит поды из-за несовпадения labels. Исправь YAML, добавь resources requests/limits, liveness/readiness, securityContext. Объясни, как проверить локально без кластера.

deployment.yaml:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api-v1
    spec:
      containers:
        - name: api
          image: myapi:latest
          ports:
            - containerPort: 8000
          readinessProbe:
            httpGet:
              path: /health
              port: 8080

service.yaml:
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api
  ports:
    - port: 80
      targetPort: 8000

Что вернуть: 1) список проблем; 2) исправленные YAML; 3) команды локальной проверки `kubeconform -strict`, `kubectl apply --dry-run=client -f .` и что они проверяют; 4) почему `latest` — плохой тег.
Ограничения: не выдумывай поля Kubernetes API. Не добавляй Ingress, если не просили. Если поле требует версии API — укажи.

task49:
Ты — SRE. Ниже фрагмент инцидента и метрики. Составь постмортем без обвинений: таймлайн, влияние, корневая причина, что сработало, что нет, 5 action items с владельцем и сроком, 3 метрики для предотвращения повторения. Не выдумывай факты, которых нет в данных.

Данные:
- 10:02 алерт: error rate 15% на checkout;
- 10:05 дежурный начал разбор;
- 10:12 обнаружен рост latency БД после миграции в 09:50;
- 10:20 откат миграции;
- 10:28 error rate вернулся к норме;
- SLO: 99.9% доступности за 30 дней; сожжено 20% бюджета ошибок.

Что вернуть: 1) постмортем по разделам; 2) action items в таблице; 3) 3 метрики; 4) 3 вопроса, на которые в данных нет ответа.
Ограничения: не назначай виновных. Не придумывай причину миграции. Если данных мало для root cause — напиши «требует уточнения».

task50:
Ты — DevOps-инженер. Ниже конфиг nginx как reverse proxy. Он не проходит `nginx -t` и не проксирует WebSocket. Исправь: upstream, proxy_http_version, Upgrade/Connection, таймауты, TLS-заглушка, логи. Объясни, как проверить локально.

nginx.conf:
http {
  upstream backend {
    server 127.0.0.1:8000;
  }
  server {
    listen 80;
    location / {
      proxy_pass http://backend;
      proxy_set_header Host $host;
    }
  }
}

Что вернуть: 1) список проблем; 2) исправленный конфиг; 3) команды `nginx -t -c ./nginx.conf` и `curl -i -H "Upgrade: websocket" -H "Connection: Upgrade" http://localhost/ws`; 4) чем опасен открытый proxy без ограничений.
Ограничения: не выдумывай директивы nginx. Не используй самоподписанные сертификаты в примере без пометки «только для локальной проверки». Не открывай proxy на 0.0.0.0 без пояснения.

task51:
Ты — DevOps-инженер. Ниже Bash-скрипт деплоя. Он небезопасен: `set -e` отсутствует, переменные без кавычек, `rm -rf` без проверки, пароль в аргументе. Исправь, добавь `set -euo pipefail`, проверку переменных, безопасное удаление, логирование. Объясни, что проверяет `shellcheck`.

deploy.sh:
#!/bin/bash
TARGET=$1
rm -rf /opt/app/$TARGET
cp -r ./build/* /opt/app/$TARGET
systemctl restart myapp
echo "deployed $TARGET with password $DB_PASS"

Что вернуть: 1) список проблем; 2) исправленный скрипт; 3) команду `shellcheck deploy.sh` и типичные предупреждения; 4) как проверить скрипт локально без реального деплоя (dry-run, тестовая директория).
Ограничения: не выдумывай флаги bash. Пароль не должен передаваться аргументом или попадать в лог. Не используй `eval`.