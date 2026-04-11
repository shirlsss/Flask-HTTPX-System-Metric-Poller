import time

import httpx

from fleet_api.config import DATABASE_PATH
from fleet_api.database import db
from fleet_api.models import MetricsSnapshot, ServerRecord

POLL_INTERVAL = 30

def poll_server(server):
    """Poll a single server and record a metrics snapshot.
    
    Args:
        server: a ServerRecord instance to poll
        
    Returns:
        dict: Result with keys "server_id", "hostname", "status"
    """
    try: 
        response = httpx.get(f"{server.agent_url}/api/metrics", timeout=5.0)
        if response:
            new_snapshot = MetricsSnapshot.create()
            server.status = "online"
        else:
            server.status = "offline"
        
        return {"server_id": server.id, "hostname": server.hostname, "status": server.status}
    except httpx.RequestError as exc:
        print(f"    x {server.hostname} - {exc}")
    except Exception as exc:
        print(f" x {server.hostname} - {exc}")

def poll_all():
    """Poll all registered servers
    
    Returns:
        dict: summary with keys "polled", "online", "offline", "results"
    """
    server_records = ServerRecord.get_or_none()
    if not server_records:
        result = {"polled": 0, "online": 0, "offline": 0, "results": 0}
    else:
        polled = 0
        online = 0
        offline = 0
        results = []
        for server in server_records:
            poll = poll_server(server)
            polled += 1
            results.append(poll)
            if poll.status == "offline":
                offline += 1
            else: online += 1
    return {"polled": polled, "online": online, "offline": offline, "results": results}


def main():
    """Initialize the database and run the poll loop"""
    db.init(DATABASE_PATH)

    print(f"Poller started. Polling every {POLL_INTERVAL} seconds.")
    print("Press CTRL+C to stop.\n")

    try:
        while True:
            db.connect(reuse_if_open=True)
            poll_all()
            if not db.is_closed():
                db.close()
            time.sleep(POLL_INTERVAL)
    except KeyboardInterrupt:
        print("\nPoller stopped.")

if __name__ == "__main__":
    main()