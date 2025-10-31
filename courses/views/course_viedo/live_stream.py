# Live Stream - Handle live streaming functionality
from fastapi import HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from bson import ObjectId
from core.database import courses_collection
from typing import List, Dict
import json
import uuid

class LiveStreamModel(BaseModel):
    course_id: str
    title: str
    description: str
    stream_key: str = None  # Optional, will auto-generate if not provided

class StreamStatusModel(BaseModel):
    stream_id: str
    is_active: bool

# WebSocket connection manager for live chat
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, stream_id: str):
        await websocket.accept()
        if stream_id not in self.active_connections:
            self.active_connections[stream_id] = []
        self.active_connections[stream_id].append(websocket)
 
    def disconnect(self, websocket: WebSocket, stream_id: str):
        if stream_id in self.active_connections:
            self.active_connections[stream_id].remove(websocket)

    async def send_message(self, message: str, stream_id: str):
        if stream_id in self.active_connections:
            for connection in self.active_connections[stream_id]:
                await connection.send_text(message)

    def get_viewer_count(self, stream_id: str) -> int:
        return len(self.active_connections.get(stream_id, []))

manager = ConnectionManager()

async def create_live_stream(stream_data: LiveStreamModel):
    """Create new live stream for course"""
    try:
        course = await courses_collection.find_one({"_id": ObjectId(stream_data.course_id)})
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        # Auto-generate stream key if not provided
        if not stream_data.stream_key:
            stream_data.stream_key = f"sk_{uuid.uuid4().hex[:16]}"
        
        stream_url = f"rtmp://live.skillobal.com/live/{stream_data.stream_key}"
        
        live_stream = {
            "stream_id": str(uuid.uuid4()),
            "title": stream_data.title,
            "description": stream_data.description,
            "stream_key": stream_data.stream_key,
            "stream_url": stream_url,
            "is_active": False,
            "viewers": 0
        }

        await courses_collection.update_one(
            {"_id": ObjectId(stream_data.course_id)},
            {"$push": {"live_streams": live_stream}}
        )

        return {
            "success": True,
            "message": "Live stream created successfully",
            "data": live_stream
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_stream_status(status_data: StreamStatusModel):
    """Start/stop live stream"""
    try:
        result = await courses_collection.update_one(
            {"live_streams.stream_id": status_data.stream_id},
            {"$set": {"live_streams.$.is_active": status_data.is_active}}
        )

        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Stream not found")

        return {
            "success": True,
            "message": f"Stream {'started' if status_data.is_active else 'stopped'}"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_active_streams():
    """Get all active live streams"""
    try:
        pipeline = [
            {"$unwind": "$live_streams"},
            {"$match": {"live_streams.is_active": True}},
            {"$project": {
                "course_title": "$title",
                "stream": "$live_streams"
            }}
        ]

        streams = []
        async for doc in courses_collection.aggregate(pipeline):
            stream = doc["stream"]
            stream["course_title"] = doc["course_title"]
            stream["viewers"] = manager.get_viewer_count(stream["stream_id"])
            streams.append(stream)

        return {
            "success": True,
            "data": streams
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def websocket_endpoint(websocket: WebSocket, stream_id: str):
    """WebSocket for live chat during streams"""
    await manager.connect(websocket, stream_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "chat":
                chat_message = {
                    "type": "chat",
                    "user": message.get("user", "Anonymous"),
                    "message": message.get("message", ""),
                    "timestamp": message.get("timestamp")
                }
                await manager.send_message(json.dumps(chat_message), stream_id)

    except WebSocketDisconnect:
        manager.disconnect(websocket, stream_id)