from flask import Blueprint, request, jsonify
from monitor import Monitor

api_bp = Blueprint("api", __name__, url_prefix="/api")

# initialize Monitor object on our system
current_system = Monitor()

# GET /api/status
@api_bp.route("/status")
def status():
    return {"status": "ok"}

# GET /api/cpu_count
@api_bp.route("/cpu_count")
def cpu_count():
    cpu_count = current_system.cpu_count
    return {"cpu_count": cpu_count}

# GET /api/cpu_percent
@api_bp.route("/cpu_percent")
def cpu_percent():
    cpu_percent = current_system.cpu_percent
    return {"cpu_percent": cpu_percent}

# GET /api/memory
@api_bp.route("/memory")
def memory():
    current_memory = current_system.memory.to_dict()
    return current_memory

# GET /api/disks
@api_bp.route("/disks")
def disks():
    current_disks = current_system.disks
    list_of_dicts = {"disks": []}
    for disk in current_disks:
        list_of_dicts["disks"].append(disk)
    return list_of_dicts

# GET /api/network
@api_bp.route("/network")
def network():
    current_network = current_system.network
    list_of_networks = {"network": []}
    for n in current_network:
        list_of_networks["network"].append(n)
    return list_of_networks

#GET /api/metrics
@api_bp.route("/metrics")
def metrics():
    current_metrics = current_system.metrics.to_dict()
    return current_metrics