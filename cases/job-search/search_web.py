from fastapi import FastAPI
from fastapi.responses import RedirectResponse

import messages
from cases import search


def register_routes(
    app: FastAPI, connect, source: search.OpeningSource, channel: messages.MessageChannel,
):
    @app.post("/search")
    def start_search():
        with connect() as conn:
            search.run_search(conn, source)
            channel(conn, messages.Message("search"))
        return RedirectResponse("/", status_code=303)
