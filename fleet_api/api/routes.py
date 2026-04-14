from flask import jsonify, request
from .. import ServerRecord, MetricsSnapshot
from . import api_bp
from poller import poll_server, poll_all 

# /fleet/status - polls ServerRecords table
# /fleet/servers/1/metrics - polls MetricsSnapshot for server 1

@api_bp.route("/fleet/status", methods=["GET"])
def status():
    return {"status": "ok"}
    
@api_bp.route("/fleet/servers", methods=["GET"])
def list_servers():
    servers = ServerRecord.select()
    result = []
    known_hosts = set()
    for server in servers:
        server = server.to_dict()
        if server["hostname"] not in known_hosts:
            result.append(server)
            known_hosts.add(server["hostname"])
        else:
            continue
    return result

@api_bp.route("/fleet/servers/<int:server_id>", methods=["GET"])
def list_by_server_id(server_id):
    server = ServerRecord.get_or_none(ServerRecord.id == server_id)
    if server:
        return server.to_dict(), 200 
    else:
        return {"error": "Server not found"}, 404

@api_bp.route("/fleet/servers", methods=["POST"])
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
    if server == None:
        return {"error": "Server not found"}, 404
    all_snaps = MetricsSnapshot.select().where(MetricsSnapshot.server == server_id).order_by(MetricsSnapshot.timestamp)
    sorted_snaps = []
    for snap in all_snaps:
        snap = snap.to_dict()
        sorted_snaps.append(snap)
    return jsonify(sorted_snaps)

@api_bp.route("/fleet/servers/<int:server_id>/metrics/latest", methods=["GET"])
def get_latest_metric(server_id):
    server = ServerRecord.get_or_none(ServerRecord.id == server_id)
    if server == None:
        return {"error": "Server not found"}, 404
    all_snaps = MetricsSnapshot.select().where(MetricsSnapshot.server == server_id).order_by(MetricsSnapshot.timestamp)
    sorted_snaps = []
    for snap in all_snaps:
        snap = snap.to_dict()
        sorted_snaps.append(snap)
    if len(sorted_snaps) == 0:
        return {"error": "No metrics recorded yet"}, 404
    else: 
        return jsonify(sorted_snaps[0])

@api_bp.route("/fleet/poll", methods=["POST"])
def poll_registered_servers():
    return poll_all()

@api_bp.route("/fleet/servers/<int:id>/poll", methods=["POST"])
def poll_single(id):
    server = ServerRecord.get_or_none(ServerRecord.id == id)
    if not server:
        return {"error":"Server not found"}, 404
    result = poll_server(server)
    return result 




    
