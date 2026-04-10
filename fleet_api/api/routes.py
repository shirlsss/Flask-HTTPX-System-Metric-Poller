from flask import jsonify, request, response
from .. import ServerRecord, MetricsSnapshot
from . import api_bp

# /fleet/status - polls ServerRecords table
# /fleet/servers/1/metrics - polls MetricsSnapshot for server 1

@api_bp.route("/fleet/status", methods=["GET"])
def status():
    if ServerRecord.select():
        return {"status": "ok"}
    else:
        return {"status": "down"}, 204
    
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
    metrics = MetricsSnapshot.get_or_none(MetricsSnapshot.id == server.id)
    result = []
    for metric in metrics:
        result.append(metric.to_dict())

    return jsonify(result)

@api_bp.route("/fleet/servers/<int:server_id>/metrics/latest", methods=["GET"])
def get_latest_metric():
    pass


    
