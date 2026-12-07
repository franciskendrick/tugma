"""Main Flask entry point for the TUGMA web application.

Wires the Flask app, Jinja filters, request lifecycle hooks, and routes/
to src/ (Discrete Structures engine) and services/ (business logic).
"""

import os

from flask import Flask

from routes import register_routes
from routes.helpers import close_db, inject_globals
from services.pipeline import fmt12, fmt_range

app = Flask(__name__)
app.secret_key = os.environ.get("TUGMA_SECRET_KEY", "tugma-dev-secret-key-2026")
app.jinja_env.filters["fmt_range"] = fmt_range
app.jinja_env.filters["fmt12"] = fmt12

app.teardown_appcontext(close_db)
app.context_processor(inject_globals)

register_routes(app)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
