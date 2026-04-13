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
        to_poll = server.to_dict()
        agent_url = to_poll["agent_url"]
        response = httpx.get(f"{agent_url}/api/metrics", timeout=10)
        response.raise_for_status()
        server.status = "online"
        monitor = response.json()

        server_id = server
        timestamp = monitor["timestamp"]
        cpu_count = monitor["cpu_count"]
        cpu_percent = monitor["cpu_percent"]
        memory_total = monitor["memory"]["total"]
        memory_used = monitor["memory"]["used"]
        os_type = monitor["os_type"]
        os_version = monitor["os_version"]

        newSnapshot = MetricsSnapshot.create(
            server = server_id,
            timestamp = timestamp,
            cpu_count = cpu_count,
            cpu_percent = cpu_percent,
            memory_total = memory_total,
            memory_used = memory_used,
            os_type = os_type,
            os_version = os_version
        )
        newSnapshot.save()
        server.save()
        return {
            "server_id": server.id, 
            "hostname": server.hostname, 
            "status": server.status
            }
    
    except httpx.RequestError as exc:
        print(f"    x {server.hostname} - {exc}")
        server.status = "offline"
        server.save()
        return {
            "server_id": server.id, 
            "hostname": server.hostname, 
            "status": server.status
            }
        
    except httpx.ConnectError as exc:
        server.status = "offline"
        server.save()
        return {
            "server_id": server.id, 
            "hostname": server.hostname, 
            "status": server.status
            }
    except Exception as exc:
        print(f" x {server.hostname} - {exc}")
        server.status = "offline"
        server.save()
        return {
            "server_id": server.id, 
            "hostname": server.hostname, 
            "status": server.status
            }

def poll_all():
    """Poll all registered servers
    
    Returns:
        dict: summary with keys "polled", "online", "offline", "results"
    """
    server_records = ServerRecord.select()
    summary = {
        "polled": 0,
        "online": 0,
        "offline": 0,
        "results": []
    }
    if not server_records:
        return summary
    else:
        for server in server_records:
            poll_one = poll_server(server)
            summary["polled"] += 1
            if poll_one["status"] == "online":
                summary["online"] += 1
                summary["results"].append(poll_one)
            else:
                summary["offline"] += 1
    return summary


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