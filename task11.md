task52:
Ты — SQL-разработчик. Ниже схема, индексы, медленный запрос и вывод EXPLAIN QUERY PLAN из SQLite. Предложи:
1) разбор плана: какие операции дорогие и почему;
2) 2–3 индекса, которые помогут, с обоснованием;
3) переписанный запрос без функций на индексируемых колонках и без OR, если это возможно;
4) как проверить локально через sqlite3 и EXPLAIN QUERY PLAN.

Схема:
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  total_cents INTEGER NOT NULL
);
CREATE TABLE order_items (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL,
  product_id INTEGER NOT NULL,
  qty INTEGER NOT NULL,
  price_cents INTEGER NOT NULL
);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_items_order ON order_items(order_id);

Запрос:
SELECT o.id, o.created_at, o.total_cents
FROM orders o
JOIN order_items i ON i.order_id = o.id
WHERE lower(o.status) = 'paid'
  AND strftime('%Y-%m', o.created_at) = '2026-11'
  AND (o.customer_id = 42 OR i.product_id = 7)
ORDER BY o.created_at DESC;

EXPLAIN QUERY PLAN:
SCAN o
SEARCH i USING INDEX idx_items_order (order_id=?)
USE TEMP B-TREE FOR ORDER BY

Ограничения: не выдумывай синтаксис SQLite. Если индекс не поможет — скажи прямо. Не предлагай переписать схему целиком. Верни SQL и команды проверки.

task53:
Ты — DBA. Ниже схема Postgres и планируемая миграция. Оцени риски и предложи безопасный план миграции и отката. Учти блокировки, NOT NULL, DEFAULT, большой объём таблицы, добавление индекса.

Схема:
CREATE TABLE users (
  id bigserial PRIMARY KEY,
  email text NOT NULL UNIQUE,
  created_at timestamptz NOT NULL DEFAULT now()
);
-- в таблице ~50 млн строк, пик нагрузки днём

Миграция:
ALTER TABLE users ADD COLUMN phone text NOT NULL DEFAULT '';
CREATE INDEX idx_users_phone ON users(phone);
UPDATE users SET phone = '' WHERE phone IS NULL;

Что вернуть:
1) таблицу рисков: операция | риск | блокировка | как снизить;
2) безопасный план по шагам (nullable → backfill батчами → NOT NULL → индекс CONCURRENTLY);
3) план отката;
4) что проверить локально на маленькой копии в Postgres в Docker, если он есть, и что нельзя проверить без прод-объёма.
Ограничения: не выдумывай синтаксис Postgres. Если операция требует версии Postgres — укажи. Не предлагай `UPDATE` всей таблицы одним запросом без батчей.

task54:
Ты — аналитик данных. Ниже схема и несколько строк данных. Напиши SQL-запросы для проверки качества данных и укажи ожидаемый результат на этих строках:
1) дубликаты email без учёта регистра;
2) заказы без клиента;
3) позиции заказов без заказа;
4) заказы с отрицательной суммой;
5) клиенты без заказов.

Схема:
CREATE TABLE customers (id INTEGER PRIMARY KEY, email TEXT NOT NULL, name TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, total_cents INTEGER, status TEXT);
CREATE TABLE order_items (id INTEGER PRIMARY KEY, order_id INTEGER, qty INTEGER, price_cents INTEGER);

Данные:
customers: (1,'Ivan@Example.com','Ivan'), (2,'ivan@example.com','Ivan2'), (3,'maria@example.com','Maria'), (4,'nobody@example.com','Nobody')
orders: (10,1,5000,'paid'), (11,2,-100,'paid'), (12,999,3000,'new'), (13,3,0,'new')
order_items: (100,10,1,5000), (101,11,2,-50), (102,777,1,100)

Что вернуть: 1) 5 запросов; 2) ожидаемый результат по каждому на этих данных; 3) 2 запроса на исправление данных (только SELECT, без DELETE/UPDATE); 4) как запустить локально в sqlite3.
Ограничения: не выдумывай функции SQLite. Не предлагай удалять данные. Если запрос неоднозначен — поясни допущение.

task55:
Ты — SQL-разработчик. Ниже схема и задача на оконные функции. Напиши один запрос и поясни его:
- для каждого клиента показать топ-2 заказа по сумме;
- добавить Running Total по дате внутри клиента;
- добавить разницу с предыдущим заказом через LAG;
- отфильтровать только status = 'paid'.

Схема:
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  total_cents INTEGER NOT NULL
);

Данные:
(1,1,'paid','2026-11-01',1000), (2,1,'paid','2026-11-05',3000), (3,1,'paid','2026-11-10',2000),
(4,2,'paid','2026-11-02',500), (5,2,'new','2026-11-03',900), (6,2,'paid','2026-11-04',700)

Что вернуть: 1) запрос; 2) ожидаемый результат на этих данных; 3) объяснение PARTITION BY / ORDER BY / frame; 4) команду локальной проверки в sqlite3.
Ограничения: не используй конструкции, которых нет в SQLite 3.40+. Если фильтр по статусу нужно применять до или после оконной функции — объясни разницу.

task56:
Ты — AppSec-инженер и SQL-разработчик. Ниже небезопасный Python-код и схема SQLite. Найди все проблемы безопасности, перепиши код с параметризованными запросами, добавь 2 теста. Объясни, почему f-string в SQL опасен.

Код:
import sqlite3
def find_user(username):
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    query = f"SELECT id, email FROM users WHERE email = '{username}'"
    cur.execute(query)
    return cur.fetchall()

def delete_user(user_id):
    conn = sqlite3.connect("app.db")
    conn.execute(f"DELETE FROM users WHERE id = {user_id}")
    conn.commit()

Схема:
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);

Что вернуть: 1) таблицу проблем: проблема | где | риск | исправление; 2) исправленный код; 3) 2 теста с sqlite3 в памяти; 4) команды `bandit -r .` и `semgrep --config=auto .` и что они проверяют.
Ограничения: не выдумывай API sqlite3. Не используй ORM. Не предлагай отключать bandit-правила. Если тест требует фикстуры — покажи её.

task57:
Ты — AppSec-инженер. Проведи secure code review фрагмента Flask-приложения. Верни таблицу: находка | категория OWASP | доказательство в коде | исправление. Затем исправленный код и команды локальной проверки.

Код:
from flask import Flask, request, send_file
import os, sqlite3

app = Flask(__name__)
SECRET_KEY = "dev-secret-123"
DB_PATH = "app.db"

@app.route("/user")
def user():
    uid = request.args.get("id")
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(f"SELECT email FROM users WHERE id = {uid}").fetchone()
    return {"email": row[0] if row else None}

@app.route("/file")
def file():
    name = request.args.get("name")
    return send_file(os.path.join("/var/data", name))

@app.route("/debug")
def debug():
    return {"env": dict(os.environ)}

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")

Что вернуть: 1) таблицу находок (минимум 5); 2) исправленный код; 3) команды `bandit -r .`, `semgrep --config=auto .`; 4) 3 вопроса, которые нужно задать до исправления.
Ограничения: не выдумывай CVE и не ссылайся на конкретные версии Flask без уверенности. Не предлагай «просто выключить debug» как единственное исправление. Не раскрывай реальные секреты.

task58:
Ты — AppSec-инженер. Ниже список файлов репозитория и фрагменты. Определи, какие секреты и чувствительные данные могли попасть в git, что делать и как предотвратить повтор. Верни:
1) таблицу: файл | что утекло | риск | действие (ротация/удаление/игнор);
2) правила для .gitignore;
3) пример конфига gitleaks;
4) план ротации секретов;
5) что проверить локально через gitleaks, если он установлен.

Файлы:
.env: DB_PASSWORD=prod-pass-123, API_KEY=sk-live-abc123
config.py: AWS_ACCESS_KEY_ID="AKIA...", AWS_SECRET_ACCESS_KEY="..."
logs/app.log: Authorization: Bearer eyJhbGciOi...
.gitignore: (пустой)
docker-compose.yml: environment: POSTGRES_PASSWORD: postgres

Ограничения: не выдумывай реальные ключи и CVE. Не советуй просто удалить файл из последнего коммита — объясни, что секрет остаётся в истории. Не предлагай отключать gitleaks.

task59:
Ты — AppSec-инженер. Ниже описание эндпоинта и код. Сопоставь риски с OWASP Top 10 (2021) и предложи исправления. Верни таблицу: категория OWASP | применимо? | доказательство | исправление | как проверить. Затем 5 тест-кейсов на безопасность и команды semgrep/bandit.

Описание: POST /api/upload принимает файл и поле description, сохраняет в /uploads, возвращает ссылку. Авторизации нет, размер не ограничен, имя файла берётся из запроса.
Код:
@app.post("/api/upload")
def upload():
    f = request.files["file"]
    desc = request.form.get("description", "")
    path = os.path.join("/uploads", f.filename)
    f.save(path)
    return {"url": f"/uploads/{f.filename}", "desc": desc}

Что вернуть: 1) таблицу по OWASP Top 10; 2) исправленный код; 3) 5 тест-кейсов; 4) команды проверки.
Ограничения: не притягивай категории, которые не применимы. Не выдумывай CVE. Если для исправления нужна инфраструктура (антивирус, WAF) — пометь «вне локальной проверки».

task60:
Ты — AppSec-инженер. Составь threat model по STRIDE для сервиса, описанного ниже. Инфраструктуры нет, только текстовое описание. Верни:
1) активы и trust boundaries;
2) таблицу угроз: категория STRIDE | сценарий | вероятность/влияние | меры;
3) 5 вопросов владельцу;
4) что можно проверить локально статически, а что требует инфраструктуры.

Описание: веб-сервис заметок. Пользователь регистрируется по email/паролю, создаёт заметки, делится ссылкой на заметку. Есть админ-панель со списком пользователей. Данные в SQLite. Деплой на одном сервере, HTTPS терминируется на балансировщике. Логи пишутся в файл без ротации. Резервные копии делаются раз в неделю вручную.

Ограничения: не выдумывай факты о сервисе. Если данных не хватает — вынеси в вопросы. Не предлагай конкретные продукты без пометки «пример». Не утверждай, что угроза точно реализуема.

task61:
Ты — AppSec/DevOps-инженер. Ниже зависимости проекта. Проведи статический triage без интернета: что устарело, что закреплено небезопасно, где риск supply chain. Не выдумывай номера CVE — если не уверен, пиши «требует проверки в базе уязвимостей». Верни:
1) таблицу: пакет | версия | проблема | риск | рекомендация;
2) исправленные requirements.txt и package.json с пиннингом;
3) план проверки локально (pip-audit, npm audit — с оговоркой про сеть);
4) 3 вопроса команде.

requirements.txt:
flask
requests==2.19.0
pyyaml==5.1
django==2.2.0
package.json:
{"dependencies": {"lodash": "^4.17.0", "express": "latest", "axios": "0.18.0"}}

Ограничения: не выдумывай CVE и не утверждай, что версия точно уязвима, без проверки. Не предлагай удалять пакеты без альтернативы. Укажи, какие проверки требуют сети и потому не входят в локальный прогон.