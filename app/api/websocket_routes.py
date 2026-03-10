"""
WebSocket routes for real-time video streaming and detection
"""
import logging
import json
import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.alpr import ALPRProcessor
from app.api.dependencies import get_alpr_processor

logger = logging.getLogger(__name__)
router = APIRouter()


class ConnectionManager:
    """Manager for WebSocket connections"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and store connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")
    
    async def disconnect(self, websocket: WebSocket):
        """Remove disconnected client"""
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {str(e)}")
    
    async def send_personal(self, websocket: WebSocket, message: dict):
        """Send message to specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message: {str(e)}")


manager = ConnectionManager()


@router.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket, processor: ALPRProcessor = Depends(get_alpr_processor)):
    """
    WebSocket endpoint for real-time video stream processing.
    
    Client can send base64-encoded frames and receive detection results.
    """
    await manager.connect(websocket)
    
    try:
        await manager.send_personal(
            websocket,
            {"status": "connected", "message": "Connected to ALPR stream processing"}
        )
        
        while True:
            # Receive frame data from client
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                
                if message["type"] == "ping":
                    # Simple ping-pong for keep-alive
                    await manager.send_personal(websocket, {"type": "pong"})
                
                elif message["type"] == "frame":
                    # Process frame
                    import base64
                    frame_data = base64.b64decode(message["frame"])
                    nparr = np.frombuffer(frame_data, np.uint8)
                    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if frame is not None:
                        # Process image
                        detections = processor.process_image(frame)
                        
                        # Send results back
                        results = {
                            "type": "detections",
                            "vehicles_detected": len(detections),
                            "vehicles": [
                                {
                                    "track_id": v.track_id,
                                    "bbox": {
                                        "x1": v.bbox.x1,
                                        "y1": v.bbox.y1,
                                        "x2": v.bbox.x2,
                                        "y2": v.bbox.y2
                                    },
                                    "confidence": v.confidence,
                                    "license_plate": {
                                        "text": v.license_plate.text,
                                        "confidence": v.license_plate.confidence
                                    } if v.license_plate else None
                                }
                                for v in detections
                            ]
                        }
                        
                        await manager.send_personal(websocket, results)
                    
                    else:
                        await manager.send_personal(
                            websocket,
                            {"type": "error", "message": "Invalid frame data"}
                        )
            
            except json.JSONDecodeError:
                await manager.send_personal(
                    websocket,
                    {"type": "error", "message": "Invalid JSON format"}
                )
            except Exception as e:
                logger.error(f"Error processing frame: {str(e)}")
                await manager.send_personal(
                    websocket,
                    {"type": "error", "message": f"Processing error: {str(e)}"}
                )
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await manager.disconnect(websocket)


@router.websocket("/ws/video-stream")
async def websocket_video_stream(
    websocket: WebSocket,
    processor: ALPRProcessor = Depends(get_alpr_processor)
):
    """
    WebSocket endpoint for processing uploaded video streams.
    Client streams video data and receives real-time detection results.
    """
    await manager.connect(websocket)
    
    try:
        await manager.send_personal(
            websocket,
            {
                "status": "connected",
                "message": "Connected to video stream processor"
            }
        )
        
        frame_count = 0
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "frame":
                import base64
                
                try:
                    frame_data = base64.b64decode(message["frame"])
                    nparr = np.frombuffer(frame_data, np.uint8)
                    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if frame is not None:
                        detections = processor.process_image(frame)
                        
                        frame_count += 1
                        
                        result = {
                            "type": "frame_result",
                            "frame_number": frame_count,
                            "vehicles_detected": len(detections),
                            "vehicles": [
                                {
                                    "track_id": v.track_id,
                                    "confidence": float(v.confidence),
                                    "license_plate": {
                                        "text": v.license_plate.text,
                                        "confidence": float(v.license_plate.confidence)
                                    } if v.license_plate else None
                                }
                                for v in detections
                            ]
                        }
                        
                        await manager.send_personal(websocket, result)
                
                except Exception as e:
                    logger.error(f"Frame processing error: {str(e)}")
                    await manager.send_personal(
                        websocket,
                        {"type": "error", "message": f"Frame error: {str(e)}"}
                    )
            
            elif message["type"] == "end_stream":
                await manager.send_personal(
                    websocket,
                    {
                        "type": "stream_complete",
                        "total_frames_processed": frame_count,
                        "message": "Video stream processing complete"
                    }
                )
                break
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
        logger.info(f"Video stream client disconnected. Processed {frame_count} frames")
    
    except Exception as e:
        logger.error(f"Video stream error: {str(e)}")
        await manager.disconnect(websocket)
