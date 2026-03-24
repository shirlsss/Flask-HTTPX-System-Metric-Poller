"""Entry script for the agent API Flask application."""

from agent_api import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
