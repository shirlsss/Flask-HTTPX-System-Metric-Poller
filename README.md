[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/hC37POJ_)
# Fleet Monitor Agent

The Fleet Monitor Agent is a small web server that reports information about the computer it is running on. It uses **Flask** (a Python web framework) to create a REST API — a set of URLs you can visit to get data back in JSON format. Behind the scenes it uses a library called **psutil** to read live system metrics such as CPU usage, memory, disk space, and network activity.

When the server is running you can request any of its endpoints with a web browser, **curl** (a command-line tool), or **Bruno** (a graphical API client). The response is always JSON, which makes it easy to read and process programmatically.

---

## Project Structure

```
fleet_monitor_agent/
├── run_agent.py              # Entry point – starts the Flask server
├── pyproject.toml            # Project metadata and dependencies
├── agent_api/
│   ├── __init__.py           # App factory – creates the Flask app
│   └── api/
│       ├── __init__.py       # Registers the /api blueprint
│       └── routes.py         # All API endpoint functions
├── monitor/
│   ├── __init__.py           # Package init
│   ├── base.py               # Monitor class – collects system metrics
│   └── metric_models.py      # Dataclasses for metric objects
└── tests/
    ├── __init__.py
    ├── conftest.py            # Shared test fixtures (fake psutil data)
    ├── test_monitor.py        # Tests for the Monitor class
    └── test_agent_api.py      # Tests for the API endpoints
```

### How the pieces fit together

1. **`run_agent.py`** imports a *factory function* called `create_app()` from `agent_api`. That function builds a Flask application, creates a `Monitor` object, and registers all the API routes.
2. **`Monitor`** (in `monitor/base.py`) uses `psutil` to query the operating system for CPU, memory, disk, and network data. Each piece of data is returned as a Python **dataclass** defined in `monitor/metric_models.py`.
3. **`routes.py`** defines the URL endpoints. When a request comes in, the route function asks the `Monitor` for the relevant data and returns it as a JSON dictionary.

---

## API Endpoints

All endpoints use the **GET** method. The base URL when running locally is `http://127.0.0.1:5000`.

| Endpoint | Description | Example Response |
|---|---|---|
| `/api/status` | Health check – confirms the server is running | `{"status": "ok"}` |
| `/api/cpu_count` | Number of physical CPU cores | `{"cpu_count": 4}` |
| `/api/cpu_percent` | Current system-wide CPU usage (%) | `{"cpu_percent": 12.5}` |
| `/api/memory` | RAM usage statistics | `{"total": 8000, "used": 4000, "percent": 50.0}` |
| `/api/disks` | List of disk partitions with usage | `{"disks": [{"device": "sda1", "mountpoint": "/", ...}]}` |
| `/api/network` | List of network interfaces with traffic | `{"network": [{"name": "eth0", "ips": ["192.168.1.2"], ...}]}` |
| `/api/metrics` | Full system report (all of the above combined) | `{"timestamp": "...", "cpu_count": 4, "disks": [...], ...}` |

---

## Getting Started

### Prerequisites

- **Python 3.14** or newer
- **uv** 

### Install Dependencies

```bash
uv sync
```

### Start the Server

```bash
python run_agent.py
```

The server starts on **http://127.0.0.1:5000** with debug mode enabled.  
You should see output similar to:

```
 * Running on http://127.0.0.1:5000
 * Restarting with stat
 * Debugger is active!
```

Leave this terminal open while you test the API.

---

## Testing the API

Once the server is running in one terminal, open a **second** terminal to send requests.

### Using curl

`curl` is a command-line tool that sends HTTP requests. It comes pre-installed on macOS and Linux. On Windows you can use it in PowerShell or Git Bash.

**Check the server is running:**

```bash
curl http://127.0.0.1:5000/api/status
```

Expected output:

```json
{"status":"ok"}
```

**Get CPU count:**

```bash
curl http://127.0.0.1:5000/api/cpu_count
```

**Get memory usage:**

```bash
curl http://127.0.0.1:5000/api/memory
```

**Get all disks:**

```bash
curl http://127.0.0.1:5000/api/disks
```

**Get all network interfaces:**

```bash
curl http://127.0.0.1:5000/api/network
```

**Get the full metrics report:**

```bash
curl http://127.0.0.1:5000/api/metrics
```

> **Tip:** Pipe the output through `python -m json.tool` to pretty-print the JSON:
>
> ```bash
> curl http://127.0.0.1:5000/api/metrics | python -m json.tool
> ```

### Using Bruno

[Bruno](https://www.usebruno.com/) is a free, open-source API client with a graphical interface — a good alternative if you prefer clicking over typing commands.

1. **Download and install** Bruno from <https://www.usebruno.com/>.
2. Open Bruno and create a **New Collection** (for example, name it *Fleet Monitor*).
3. Inside the collection, create a **New Request** for each endpoint you want to test:
   - Set the method to **GET**.
   - Enter the URL, for example `http://127.0.0.1:5000/api/status`.
   - Click **Send**.
4. The response panel will show the JSON returned by the server.

Repeat step 3 for each endpoint listed in the table above. You can save all the requests in the collection so you can re-run them easily later.

---

## Running the Tests

The project includes automated tests that verify both the `Monitor` class and the API endpoints. The tests use **pytest** and do *not* require the server to be running — they mock (fake) all system calls so the results are predictable and repeatable.

### Run all tests

```bash
uv run pytest
```

Or, if you are not using uv:

```bash
pytest
```

### Run tests with a coverage report

```bash
uv run pytest --cov
```

### Run only the Monitor tests

```bash
uv run pytest tests/test_monitor.py
```

### Run only the API tests

```bash
uv run pytest tests/test_agent_api.py
```

### Run a single test by name

```bash
uv run pytest -k "test_api_status"
```

A successful run looks like:

```
========================= test session starts =========================
collected 22 items

tests/test_monitor.py ......                                     [ 27%]
tests/test_agent_api.py ................                          [ 100%]

========================= 22 passed in 0.42s ==========================
```

---

## Data Models

The system metrics are represented by Python **dataclasses** in `monitor/metric_models.py`. A dataclass is a convenient way to group related data together — similar to a class, but Python automatically generates the `__init__` method for you.

### MemoryMetrics

| Field | Type | Description |
|---|---|---|
| `total` | `int` | Total RAM in bytes |
| `used` | `int` | RAM currently in use in bytes |
| `percent` | `float` | Percentage of RAM in use |

### DiskMetrics

| Field | Type | Description |
|---|---|---|
| `device` | `str` | Device name (e.g. `"sda1"`) |
| `mountpoint` | `str` | Where the disk is mounted (e.g. `"/"`) |
| `fstype` | `str` | File system type (e.g. `"ext4"`) |
| `total` | `int` | Total disk space in bytes |
| `used` | `int` | Used disk space in bytes |
| `free` | `int` | Free disk space in bytes |
| `percent` | `float` | Percentage of disk used |

### NetworkDeviceMetrics

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Interface name (e.g. `"eth0"`) |
| `ips` | `list[str]` | IP addresses assigned to the interface |
| `bytes_sent_since_last` | `int` | Bytes sent since the last report |
| `bytes_recv_since_last` | `int` | Bytes received since the last report |

### MonitorMetrics

| Field | Type | Description |
|---|---|---|
| `timestamp` | `datetime` | When the report was generated |
| `os_type` | `str` | Operating system (e.g. `"Windows"`, `"Linux"`) |
| `os_version` | `str` | OS release version string |
| `cpu_count` | `int` | Number of physical CPU cores |
| `cpu_percent` | `float` | System-wide CPU usage percentage |
| `memory` | `MemoryMetrics` | Memory usage details |
| `disks` | `list[DiskMetrics]` | All disk partitions |
| `network` | `list[NetworkDeviceMetrics]` | All network interfaces |