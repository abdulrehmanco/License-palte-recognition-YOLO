"""
Model loader and manager - handles loading and caching of YOLO models
"""
import logging
from typing import Optional
from ultralytics import YOLO
import easyocr
from app.config import COCO_MODEL, LICENSE_PLATE_MODEL, GPU_ENABLED, OCR_USE_GPU

logger = logging.getLogger(__name__)


class ModelsManager:
    """Singleton class to manage model instances"""
    
    _instance: Optional['ModelsManager'] = None
    _coco_model: Optional[YOLO] = None
    _license_plate_model: Optional[YOLO] = None
    _ocr_reader: Optional[easyocr.Reader] = None
    _models_loaded: bool = False
    
    def __new__(cls):
        """Ensure only one instance of ModelsManager exists"""
        if cls._instance is None:
            cls._instance = super(ModelsManager, cls).__new__(cls)
        return cls._instance
    
    def load_models(self) -> bool:
        """
        Load all required models on startup.
        Models are loaded once and cached in memory.
        
        Returns:
            bool: True if all models loaded successfully, False otherwise
        """
        try:
            if self._models_loaded:
                logger.info("Models already loaded, skipping initialization")
                return True
            
            logger.info("Loading YOLO models...")
            
            # Load COCO detection model
            logger.info(f"Loading COCO model: {COCO_MODEL}")
            self._coco_model = YOLO(COCO_MODEL)
            
            # Load License Plate detection model
            logger.info(f"Loading License Plate model: {LICENSE_PLATE_MODEL}")
            self._license_plate_model = YOLO(LICENSE_PLATE_MODEL)
            
            # Load OCR reader
            logger.info("Loading OCR reader...")
            self._ocr_reader = easyocr.Reader(['en'], gpu=OCR_USE_GPU)
            
            self._models_loaded = True
            logger.info("All models loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            self._models_loaded = False
            return False
    
    @property
    def coco_model(self) -> YOLO:
        """Get COCO vehicle detection model"""
        if self._coco_model is None:
            raise RuntimeError("COCO model not loaded. Call load_models() first.")
        return self._coco_model
    
    @property
    def license_plate_model(self) -> YOLO:
        """Get license plate detection model"""
        if self._license_plate_model is None:
            raise RuntimeError("License plate model not loaded. Call load_models() first.")
        return self._license_plate_model
    
    @property
    def ocr_reader(self) -> easyocr.Reader:
        """Get OCR reader"""
        if self._ocr_reader is None:
            raise RuntimeError("OCR reader not loaded. Call load_models() first.")
        return self._ocr_reader
    
    @property
    def models_loaded(self) -> bool:
        """Check if all models are loaded"""
        return self._models_loaded
    
    def unload_models(self):
        """Unload all models from memory"""
        self._coco_model = None
        self._license_plate_model = None
        self._ocr_reader = None
        self._models_loaded = False
        logger.info("All models unloaded")


# Global instance
models_manager = ModelsManager()
