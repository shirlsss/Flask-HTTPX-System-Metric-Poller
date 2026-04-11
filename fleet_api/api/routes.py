from flask import jsonify, request, Response
from .. import ServerRecord, MetricsSnapshot
from . import api_bp
from .. import poll_server, poll_all 

# /fleet/status - polls ServerRecords table
# /fleet/servers/1/metrics - polls MetricsSnapshot for server 1

@api_bp.route("/fleet/status", methods=["GET"])
def status():
    # if ServerRecord.select():
    #     return {"status": "ok"}
    # else:
    #     return {"status": "down"}, 204
    return {"status": "ok"}, 200
    
@api_bp.route("/fleet/servers", methods=["GET"])
def list_servers():
    servers = ServerRecord.select()
    result = []
    for server in servers:
        result.append(server.to_dict())
    return jsonify(result)

@api_bp.route("/fleet/servers/<int:server_id>", methods=["GET"])
def list_by_server_id(server_id):
    server = ServerRecord.get_or_none(ServerRecord.id == server_id)
    return server.to_dict() if server else {"error": "Server not found"}, 404

@api_bp.route("/fleet/servers", method=["PUT"])
def register_server():
    new_server = request.get_json()
    hostname = new_server.get("hostname")
    agent_url = new_server.get("agent_url")
    
    if not hostname and not agent_url:
        return {"error": "Missing required fields: hostname and agent_url"}, 400
    elif not hostname:
        return {"error": "Missing required field: hostname"}, 400
    elif not agent_url:
        return {"error": "Missing required field: agent_url"}, 400
    
    server = ServerRecord.create(
        hostname = hostname,
        agent_url = agent_url
    )
    
    return server.to_dict(), 201

@api_bp.route("/fleet/servers/<int:server_id>/metrics", methods=["GET"])
def get_metric_snapshot(server_id):
    server = ServerRecord.get_or_none(ServerRecord.id == server_id)
    if not server: return {"error":"Server not found"}, 404
    metrics = MetricsSnapshot.get_or_none(MetricsSnapshot.server == server.id)
    results = []
    for metric in metrics:
        results.append(metric.to_dict())
    sorted_result = sorted(results, key=lambda d: d["timestamp"])

    return jsonify(sorted_result)

@api_bp.route("/fleet/servers/<int:server_id>/metrics/latest", methods=["GET"])
def get_latest_metric(server_id):
    server = ServerRecord.get_or_none(ServerRecord.id == server_id)
    if not server: return {"error":"Server not found"}, 404
    snapshots = MetricsSnapshot.get_or_none(MetricsSnapshot.server == server.id)
    if not snapshots: return {"error":"No metrics recorded yet"}, 404
    most_recent = sorted(snapshots, key=lambda d: d["timestamp"])[0]

    return most_recent

@api_bp.route("/fleet/poll", methods=["POST"])
def poll_registered_servers():
    return poll_all()

@api_bp.route("/fleet/servers/<int:id>/poll", methods=["POST"])
def poll_single(id):
    server = ServerRecord.get_or_none(ServerRecord.id == id)
    if not server: return {"error":"Server not found"}, 404
    result = poll_server(server)
    return result 




    
