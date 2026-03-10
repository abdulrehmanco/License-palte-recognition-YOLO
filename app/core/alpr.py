"""
Core ALPR (Automatic License Plate Recognition) processing logic
Extracted from main.py for reusability and modularity
"""
import logging
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import time
from app.core.models_loader import models_manager
from app.models import Vehicle, LicensePlate, BoundingBox, FrameDetections
from app.utils.util import read_license_plate, get_car
from sort.sort import Sort

logger = logging.getLogger(__name__)


class ALPRProcessor:
    """Main ALPR processor class"""
    
    VEHICLE_CLASSES = [2, 3, 5, 7]  # COCO classes: car, motorcycle, bus, truck
    
    def __init__(self):
        """Initialize ALPR processor"""
        self.mot_tracker = Sort()
        logger.info("ALPR Processor initialized")
    
    def process_image(self, image: np.ndarray) -> List[Vehicle]:
        """
        Process a single image and detect vehicles and license plates
        
        Args:
            image: Input image in BGR format (numpy array)
            
        Returns:
            List of detected vehicles with license plates
        """
        try:
            results = []
            
            # Detect vehicles
            vehicle_detections = models_manager.coco_model(image)[0]
            detections_list = []
            
            for detection in vehicle_detections.boxes.data.tolist():
                x1, y1, x2, y2, score, class_id = detection
                if int(class_id) in self.VEHICLE_CLASSES:
                    detections_list.append([x1, y1, x2, y2, score])
            
            # Track vehicles (dummy tracking for single frame)
            if detections_list:
                track_ids = self.mot_tracker.update(np.asarray(detections_list))
            else:
                track_ids = np.empty((0, 5))
            
            # Detect license plates
            license_plates = models_manager.license_plate_model(image)[0]
            
            for license_plate in license_plates.boxes.data.tolist():
                x1, y1, x2, y2, score, class_id = license_plate
                
                # Assign license plate to car
                xcar1, ycar1, xcar2, ycar2, car_id = get_car(
                    [x1, y1, x2, y2, score, class_id], 
                    track_ids
                )
                
                if car_id != -1:
                    # Crop and process license plate
                    license_plate_crop = image[int(y1):int(y2), int(x1):int(x2), :]
                    license_plate_crop_gray = cv2.cvtColor(
                        license_plate_crop, 
                        cv2.COLOR_BGR2GRAY
                    )
                    _, license_plate_crop_thresh = cv2.threshold(
                        license_plate_crop_gray, 
                        64, 255, 
                        cv2.THRESH_BINARY_INV
                    )
                    
                    # Read license plate text
                    license_plate_text, license_plate_text_score = read_license_plate(
                        license_plate_crop_thresh
                    )
                    
                    if license_plate_text is not None:
                        # Create vehicle object
                        vehicle = Vehicle(
                            track_id=int(car_id),
                            bbox=BoundingBox(x1=xcar1, y1=ycar1, x2=xcar2, y2=ycar2),
                            confidence=float(score),
                            license_plate=LicensePlate(
                                bbox=BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2),
                                text=license_plate_text,
                                confidence=license_plate_text_score,
                                bbox_confidence=float(score)
                            )
                        )
                        results.append(vehicle)
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            raise
    
    def process_video(self, video_path: str) -> Dict[int, List[Vehicle]]:
        """
        Process a video file and detect vehicles and license plates in each frame
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary mapping frame numbers to lists of detected vehicles
        """
        results = {}
        frame_nmr = -1
        total_frames = 0
        processed_frames = 0
        
        try:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            logger.info(f"Processing video: {video_path} ({total_frames} frames)")
            
            ret = True
            while ret:
                ret, frame = cap.read()
                frame_nmr += 1
                
                if ret:
                    try:
                        results[frame_nmr] = self.process_image(frame)
                        processed_frames += 1
                        
                        if processed_frames % 30 == 0:  # Log every 30 frames
                            logger.info(f"Processed {processed_frames}/{total_frames} frames")
                    
                    except Exception as e:
                        logger.warning(f"Error processing frame {frame_nmr}: {str(e)}")
                        results[frame_nmr] = []
            
            cap.release()
            logger.info(f"Video processing complete. Processed {processed_frames} frames")
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            raise
    
    def process_video_with_callback(
        self, 
        video_path: str, 
        callback: Optional[callable] = None
    ) -> Dict[int, List[Vehicle]]:
        """
        Process video with progress callback
        
        Args:
            video_path: Path to video file
            callback: Callback function(frame_number, total_frames, results)
            
        Returns:
            Dictionary of results
        """
        results = {}
        frame_nmr = -1
        
        try:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            ret = True
            while ret:
                ret, frame = cap.read()
                frame_nmr += 1
                
                if ret:
                    results[frame_nmr] = self.process_image(frame)
                    
                    if callback:
                        callback(frame_nmr, total_frames, results[frame_nmr])
            
            cap.release()
            return results
            
        except Exception as e:
            logger.error(f"Error in video processing with callback: {str(e)}")
            raise
    
    def reset_tracker(self):
        """Reset vehicle tracking state"""
        self.mot_tracker = Sort()
        logger.debug("Tracker reset")
