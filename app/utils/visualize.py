"""
Visualization utilities for ALPR results
"""
import ast
import cv2
import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def draw_border(img, top_left, bottom_right, color=(0, 255, 0), thickness=10, 
                line_length_x=200, line_length_y=200):
    """
    Draw a decorative border around bounding boxes.
    
    Args:
        img (numpy.ndarray): Input image
        top_left (tuple): Top-left corner coordinates (x1, y1)
        bottom_right (tuple): Bottom-right corner coordinates (x2, y2)
        color (tuple): BGR color (default green)
        thickness (int): Line thickness
        line_length_x (int): Horizontal line length
        line_length_y (int): Vertical line length
        
    Returns:
        numpy.ndarray: Image with drawn border
    """
    x1, y1 = top_left
    x2, y2 = bottom_right

    # Top-left corner
    cv2.line(img, (x1, y1), (x1, y1 + line_length_y), color, thickness)
    cv2.line(img, (x1, y1), (x1 + line_length_x, y1), color, thickness)

    # Bottom-left corner
    cv2.line(img, (x1, y2), (x1, y2 - line_length_y), color, thickness)
    cv2.line(img, (x1, y2), (x1 + line_length_x, y2), color, thickness)

    # Top-right corner
    cv2.line(img, (x2, y1), (x2 - line_length_x, y1), color, thickness)
    cv2.line(img, (x2, y1), (x2, y1 + line_length_y), color, thickness)

    # Bottom-right corner
    cv2.line(img, (x2, y2), (x2 - line_length_x, y2), color, thickness)
    cv2.line(img, (x2, y2), (x2, y2 - line_length_y), color, thickness)

    return img


def draw_detection_results(frame, detection_results, color=(0, 255, 0)):
    """
    Draw detection results on frame.
    
    Args:
        frame (numpy.ndarray): Input frame
        detection_results (list): List of Vehicle objects with detection data
        color (tuple): BGR color for drawing
        
    Returns:
        numpy.ndarray: Frame with drawn results
    """
    try:
        for vehicle in detection_results:
            # Draw vehicle bounding box
            x1 = int(vehicle.bbox.x1)
            y1 = int(vehicle.bbox.y1)
            x2 = int(vehicle.bbox.x2)
            y2 = int(vehicle.bbox.y2)
            
            draw_border(frame, (x1, y1), (x2, y2), color, 25)
            
            # Draw license plate bounding box if available
            if vehicle.license_plate:
                lp = vehicle.license_plate
                lp_x1 = int(lp.bbox.x1)
                lp_y1 = int(lp.bbox.y1)
                lp_x2 = int(lp.bbox.x2)
                lp_y2 = int(lp.bbox.y2)
                
                cv2.rectangle(frame, (lp_x1, lp_y1), (lp_x2, lp_y2), (0, 0, 255), 12)
                
                # Draw license plate text
                cv2.putText(frame, lp.text, (lp_x1, lp_y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
                
                # Draw confidence scores
                conf_text = f"LP: {lp.confidence:.2f} Det: {lp.bbox_confidence:.2f}"
                cv2.putText(frame, conf_text, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Draw track ID
            cv2.putText(frame, f"ID: {vehicle.track_id}", (x1 + 10, y1 + 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)
        
        return frame
    
    except Exception as e:
        logger.error(f"Error drawing detection results: {str(e)}")
        return frame


def create_annotated_video(video_path, results_by_frame, output_path, fps=30):
    """
    Create an annotated video with detection results.
    
    Args:
        video_path (str): Path to input video
        results_by_frame (dict): Dictionary mapping frame numbers to detection results
        output_path (str): Path to save output video
        fps (int): Frames per second for output video
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            logger.error(f"Cannot open video: {video_path}")
            return False
        
        # Get video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_num = 0
        ret = True
        
        while ret:
            ret, frame = cap.read()
            
            if ret:
                # Draw detections if available for this frame
                if frame_num in results_by_frame:
                    frame = draw_detection_results(frame, results_by_frame[frame_num])
                
                out.write(frame)
                frame_num += 1
        
        out.release()
        cap.release()
        
        logger.info(f"Annotated video saved to: {output_path}")
        return True
    
    except Exception as e:
        logger.error(f"Error creating annotated video: {str(e)}")
        return False


def parse_bbox_string(bbox_str):
    """
    Parse bounding box string representation to coordinates.
    
    Args:
        bbox_str (str): String representation like "[x1 y1 x2 y2]"
        
    Returns:
        tuple: (x1, y1, x2, y2) as integers
    """
    try:
        # Normalize spacing
        bbox_str = bbox_str.replace('[ ', '[').replace('   ', ' ').replace('  ', ' ')
        bbox_str = bbox_str.replace(' ', ',')
        
        coords = ast.literal_eval(bbox_str)
        return tuple(int(c) for c in coords)
    
    except Exception as e:
        logger.error(f"Error parsing bbox string: {str(e)}")
        return None
