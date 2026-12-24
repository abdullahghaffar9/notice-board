"""Start-up entry point: create the table, then serve the application."""
from app import app, init_db

init_db()

__all__ = ["app"]
