# Get Job

Run the Russian dashboard locally with synthetic job openings. The application
listens on the loopback interface and has no login. Keep it off public networks.

## Start the demo

Use 64-bit CPython 3.12 on Windows with PowerShell. Run the following commands
from the repository root as a regular user. Allow internet access for the
one-time dependency installation.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the dashboard with this command on every run.

```powershell
.\.venv\Scripts\python.exe start.py
```

Wait for Uvicorn to report startup, then open [the dashboard](http://127.0.0.1:8000/).
Choose **Начать поиск**. Expect two openings from Example Northwind Data and
Example Harbor Analytics. Choose **Повторить поиск** and verify that both
still appear once. Stop with Ctrl+C. Run the same command and refresh the page
to check that the results persist.

The launcher starts PostgreSQL on 127.0.0.1:58472 from the installed pgserver
package and stores its data and generated password in the ignored `.demo/`
directory. Keep ports 8000 and 58472 free. To use an existing local PostgreSQL
server instead, set `DATABASE_URL` to a connection string for an empty database
dedicated to this demo before starting the application.

## Run the HTTP tests

After creating the virtual environment, install test dependencies and run pytest.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Expect all checks to pass. Tests start a temporary PostgreSQL instance on
127.0.0.1:58473. For an existing local test database, set `TEST_DATABASE_URL`
to a PostgreSQL connection string with permission to create schemas. Each
test runs in its own schema, which pytest drops on completion.
