"""Run a local dashboard and, unless configured separately, a private PostgreSQL server."""

import os
import secrets
import subprocess
from contextlib import contextmanager, nullcontext
from importlib.metadata import distribution
from pathlib import Path

import uvicorn

from web import create_app


@contextmanager
def local_database(directory: Path, port: int):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    data = directory / "data"
    key = directory / "password"
    binaries = distribution("pgserver").locate_file("pgserver/pginstall/bin")

    def run(program, *args, check=True):
        exe = program + ".exe" if os.name == "nt" else program
        return subprocess.run([binaries / exe, "-D", data, *args], check=check)

    # The pgserver convenience API uses trust authentication. Require SCRAM instead.
    if not (data / "PG_VERSION").exists():
        key.write_text(secrets.token_hex(24), encoding="ascii")
        run("initdb", "--no-locale", "-E", "UTF8", "-U", "postgres",
            "--auth=scram-sha-256", f"--pwfile={key}")

    def server_pid():
        try:
            with (data / "postmaster.pid").open("rb") as file:
                return file.readline().strip()
        except FileNotFoundError:
            return None

    def running():
        status = run("pg_ctl", "status", "-s", check=False)
        if status.returncode == 3:  # PostgreSQL is not running.
            return False
        status.check_returncode()
        return True

    started = not server_pid() or not running()
    if started:
        run("pg_ctl", "start", "-w", "-l", directory / "postgres.log",
            "-o", f"-h 127.0.0.1 -p {port}")
        owned_pid = server_pid()
    try:
        password = key.read_text(encoding="ascii").strip()
        yield f"postgresql://postgres:{password}@127.0.0.1:{port}/postgres"
    finally:
        # On Windows Ctrl+C can reach PostgreSQL before the web server exits.
        if started and owned_pid and server_pid() == owned_pid and running():
            try:
                run("pg_ctl", "stop", "-m", "fast", "-w")
            except subprocess.CalledProcessError:
                if server_pid() or running():
                    raise


def main():
    url = os.getenv("DATABASE_URL")
    directory = Path(__file__).parent / ".demo"
    with nullcontext(url) if url else local_database(directory, 58472) as database_url:
        uvicorn.run(create_app(database_url), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
