# Get Job

Use the local Russian dashboard to compare [your resumes](http://127.0.0.1:8000/resumes)
against [saved openings](http://127.0.0.1:8000/jobs), prepare documents and
record a manual application. Get Job never contacts an employer. It listens
on the loopback interface and has no login. Keep it off public networks.

## Start the dashboard

Use 64-bit CPython 3.12 on Windows with PowerShell. Run the following commands
from the repository root as a regular user. Allow internet access for the
one-time dependency installation. Keep port 8000 free for the dashboard.

By default, the launcher starts PostgreSQL on 127.0.0.1:58472 from the
installed pgserver package. Keep port 58472 free for this setup. The launcher
stores data and the generated password in the ignored `.demo/` directory.
To use an existing local PostgreSQL server instead, set `$env:DATABASE_URL`
in the same PowerShell session to a connection string for an empty database
dedicated to Get Job. Reuse that database on subsequent runs. Keep the
database, its password and exported documents private. Removing the default
database erases both personal and demo records.

Create the virtual environment and install dependencies once.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the dashboard with this command on every run.

```powershell
.\.venv\Scripts\python.exe start.py
```

Wait for Uvicorn to report startup, then open [Мои резюме](http://127.0.0.1:8000/resumes).
Stop with Ctrl+C. Run the same command and refresh the page to resume your work.

## Prepare a manual application and interview

1. In **Резюме**, upload text PDFs, DOCX or UTF-8 TXT files with **Загрузить файлы**.
   Alternatively, paste each profile with a distinct name and choose **Добавить резюме**.
   Verify the extracted text for each profile. Scans require manual transcription.
   Only names and extracted text are stored in PostgreSQL.
2. In [Мои вакансии](http://127.0.0.1:8000/jobs), paste the post and enter its
   source. A Telegram post needs no URL or account connection. Choose
   **Проверить вакансию**, correct the fields against the original, leave
   unknowns blank and choose **Сохранить вакансию**. Check travel restrictions
   separately even for remote roles.
   For an optional public search, follow the [source guide](cases/job-search/docs/sources.md#start-one-manual-search).
   Only enter public filters there. The providers receive those filters.
3. Choose **Сравнить резюме**. Check the matching lines and unconfirmed terms.
   The local comparison counts shared words and can miss context or negation.
   A missing term leaves proficiency unknown. Use **Выбрать резюме** on any
   profile, including a lower-ranked one. Verify that only its experience appears.
4. Review the resume and letter. Edit both as needed, choose **Сохранить новую версию**
   and check the version number. Use **Скачать резюме** and **Скачать письмо**
   to export the saved version as two plain text files. Check each file before
   sending it yourself. A download leaves the opening unsubmitted.
5. After personally sending the latest version, choose **Проверить отправленную версию**.
   Compare both saved texts with the actual documents. Only if they match, choose
   **Я откликнулась**. Check the date and version. Each opening accepts one
   permanent record. Later drafts leave that record unchanged.
6. When the employer requests an interview, open **Мой отклик и собеседование**
   from the opening. Enter a future date, time and time zone such as
   `Europe/Moscow`. Choose **Отметить приглашение**. Check the countdown,
   priorities, predicted question, exercise and sample answer against the
   submitted evidence. One meeting is supported per opening, without rescheduling.
   The plan uses local text matching and templates. Verify claims before rehearsal.
7. Restart the dashboard. Reopen the same opening and verify the submitted
   documents and plan. A second opening has its own history. Expired feed
   listings lose their posting text, while recorded applications remain accessible.

## Try the synthetic demo

Open [Демо](http://127.0.0.1:8000/). Use synthetic text only. Telegram and
delivery are simulated locally. Resetting the demo preserves personal records.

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

Expect all checks to pass. The tests use simulated feed responses and real
local PostgreSQL. They require no browser or live search.
