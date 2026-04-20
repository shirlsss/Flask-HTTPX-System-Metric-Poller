# Server Monitor & Poller (Flask, HTTPX)

This repository contains my system monitoring solution for the 2515 Term Project at BCIT, utilizing Flask to create a web server to poll system specs using `psutil` (already implemented for us). Then, implemented a HTTPX API client to poll the original server and stored polled metrics in a SQLite database, practicing object relational mapping with Peewee ORM.

## My Implemented Code

- Agent API
  - Flask web server, Postman/Bruno polls system using RESTful API calls to the server
  - Implemented routes/views and Flask app creation
  - Metric collection via `psutil` provided
- Fleet Poller
  - Built HTTPX poller client to serve as a centralized poller for metric snapshots and server records
  - Saved raw API data as table entries in SQLite database
- Peewee ORM
  - Mapped HTTP JSON objects to SQLite table entries stored in a single `.db` file in `instance/` for data persistence

## Project Structure

```
server_fleet_monitor/
├── run_agent.py                 # PROVIDED
├── run_server.py                # PROVIDED — Part 2 entry script
├── poller.py                    # Part 2 - Implemented
├── pyproject.toml               # Updated (uv add peewee httpx)
├── monitor/                     // PROVIDED — Part 1 — do not modify
│   ├── __init__.py                /
│   ├── base.py                    /
│   └── metric_models.py           /
├── agent_api/                   # Part 1 - Implemented
│   ├── __init__.py                 #
│   └── api/                        #
│       ├── __init__.py             #
│       └── routes.py               #
├── fleet_api/                   # Part 2 - Implemented
│   ├── __init__.py                 #
│   ├── config.py                   #
│   ├── database.py                 #
│   ├── models.py                   #
│   └── api/                        #
│       ├── __init__.py             #
│       └── routes.py               #
├── instance/
│   └── fleet.db                 # Created automatically at runtime - Implemented
└── tests/
    ├── __init__.py
    ├── conftest.py              # PROVIDED — updated for Part 2
    ├── test_monitor.py          # PROVIDED — Part 1
    ├── test_agent_api.py        # PROVIDED — Part 1
    ├── test_fleet_api.py        # PROVIDED — do not modify
    └── test_poller.py           # PROVIDED — do not modify
```
