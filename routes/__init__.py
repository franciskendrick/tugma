"""Flask route registration for the TUGMA web application."""

from routes.admin import register_admin_routes
from routes.auth import register_auth_routes
from routes.portal import register_portal_routes


def register_routes(app):
    """Attach all auth, member portal, and admin routes to the Flask app."""
    register_auth_routes(app)
    register_portal_routes(app)
    register_admin_routes(app)
