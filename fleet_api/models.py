from .database import BaseModel
from peewee import AutoField, CharField, DateTimeField, ForeignKeyField, IntegerField, FloatField, BigIntegerField
import datetime

class ServerRecord(BaseModel):
    class Meta:
        table_name = "ServerRecords"

    id = AutoField()
    hostname = CharField(max_length=255)
    agent_url = CharField(max_length=255)
    status = CharField(max_length=20, default="unknown")
    created_at = DateTimeField(default=datetime.datetime.now)

    def to_dict(self):
        """Convert ServerRecord to a Python Dict for Flask autoserialization"""
        return {
            "id": self.id,
            "hostname": self.hostname,
            "agent_url": self.agent_url,
            "status": self.status,
            "created_at": self.created_at
        }

class MetricsSnapshot(BaseModel):
    class Meta:
        table_name = "MetricsSnapshots"
    
    id = AutoField()
    server = ForeignKeyField(ServerRecord, backref="snapshots")
    timestamp = DateTimeField(default=datetime.datetime.now().isoformat())
    cpu_count = IntegerField()
    cpu_percent = FloatField()
    memory_total = BigIntegerField()
    memory_used = BigIntegerField()
    os_type = CharField(max_length=50)
    os_version = CharField(max_length=50)

    def to_dict(self):
        """Convert MetricsSnapshot to Python dict for Flask autoserialization"""
        return {
            "id": self.id,
            "server": self.server.to_dict(),
            "server_id": self.server_id,
            "timestamp": self.timestamp,
            "cpu_count": self.cpu_count,
            "cpu_percent": self.cpu_percent,
            "memory_total": self.memory_total,
            "memory_used": self.memory_used,
            "memory_percent": round((self.memory_used / self.memory_total) * 100, 1) if not self.memory_total == 0 else 0.0,
            "os_type": self.os_type,
            "os_version": self.os_version
        }
    
