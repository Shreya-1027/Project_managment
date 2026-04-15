from fastapi import WebSocket, APIRouter
from typing import List, Dict
import json
from datetime import datetime

router = APIRouter(prefix="/ws", tags=["websocket"])

# Store active connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def broadcast_to_user(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending message: {e}")

    async def broadcast_to_project(self, message: dict, project_id: str):
        """Broadcast to all users in a project (you'd need to query DB for this)"""
        for user_connections in self.active_connections.values():
            for connection in user_connections:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending message: {e}")


manager = ConnectionManager()


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time notifications"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.utcnow().isoformat()})
            elif message.get("type") == "project_update":
                await manager.broadcast_to_project(
                    {
                        "type": "project_updated",
                        "data": message.get("data"),
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    message.get("project_id")
                )
            elif message.get("type") == "task_update":
                await manager.broadcast_to_user(
                    {
                        "type": "task_updated",
                        "data": message.get("data"),
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    user_id
                )
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        manager.disconnect(user_id, websocket)


def notify_user(user_id: str, event_type: str, data: dict):
    """Helper function to notify users (call this from routes)"""
    import asyncio
    message = {
        "type": event_type,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }
    asyncio.create_task(manager.broadcast_to_user(message, user_id))
