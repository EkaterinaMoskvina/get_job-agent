# Get Job

Run the Russian dashboard locally with synthetic job openings. The application
listens on the loopback interface and has no login. Keep it off public networks.

## Start the demo

Use 64-bit CPython 3.12 on Windows with PowerShell. Run the following commands
from the repository root as a regular user. Allow internet access for the
one-time dependency installation. Keep port 8000 free for the dashboard.

By default, the launcher starts PostgreSQL on 127.0.0.1:58472 from the
installed pgserver package. Keep port 58472 free for this setup. The launcher
stores data and the generated password in the ignored `.demo/` directory.
To use an existing local PostgreSQL server instead, set `$env:DATABASE_URL`
in the same PowerShell session to a connection string for an empty database
dedicated to this demo. Reuse that database on subsequent runs.

Create the virtual environment and install dependencies once.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the dashboard with this command on every run.

```powershell
.\.venv\Scripts\python.exe start.py
```

Wait for Uvicorn to report startup, then open [the dashboard](http://127.0.0.1:8000/).
Stop with Ctrl+C. Run the same command and refresh the page to resume your work.

## Try the full walkthrough

Use synthetic text only. Telegram and delivery are simulated locally.

1. To start over, expand **Сбросить демо** and choose **Подтвердить сброс**.
   This permanently clears demo progress. Choose **Начать поиск**. Expect
   Example Northwind Data above Example Harbor Analytics by hourly earnings.
   Harbor has no stated travel policy.
2. Choose **Подготовить отклик** for Northwind. The draft cites pipeline
   design experience and marks implementation as a skill gap.
3. Choose **Проверить в Telegram**, then **Изменить**. Edit the cover letter
   and choose **Сохранить версию 2**. The revision awaits approval.
4. Scroll to version 1 and choose **Одобрить и отправить**. Expect no
   submission. Follow the notice link to version 2.
5. Choose **Одобрить и отправить** on version 2. Check that the single
   simulated receipt names Northwind and includes your edit.
6. Choose **Перейти к собеседованию**. Enter a future date, time and time
   zone, then choose **Отметить приглашение**. Verify the Northwind plan
   shows the version 2 resume, time remaining, a predicted question, an
   implementation exercise and an answer that acknowledges the gap.
7. Scroll to Harbor. Expect **Подготовить отклик** and no draft, submission
   or plan. Repeat from step 1 to verify the reset.

## Run the HTTP tests

By default, tests start temporary PostgreSQL on 127.0.0.1:58473. Keep port
58473 free or set `$env:TEST_DATABASE_URL` to a connection string for an
existing local test database with permission to create schemas. Each test
runs in its own schema, which pytest drops on completion.

After creating the virtual environment, install test dependencies and run pytest.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Expect all checks to pass.
