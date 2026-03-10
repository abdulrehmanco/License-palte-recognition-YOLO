"""Unit tests for utility functions"""
import pytest
from app.utils.util import (
    license_complies_format,
    format_license,
    get_car,
    dict_char_to_int,
    dict_int_to_char
)
import numpy as np


class TestLicenseFormat:
    """Test license plate format validation"""
    
    def test_valid_license_format(self):
        """Test valid license plate format"""
        assert license_complies_format("AB12CDE") == True
    
    def test_invalid_license_format_short(self):
        """Test license plate that's too short"""
        assert license_complies_format("AB12CD") == False
    
    def test_invalid_license_format_long(self):
        """Test license plate that's too long"""
        assert license_complies_format("AB12CDEF") == False
    
    def test_license_format_with_numbers(self):
        """Test license plate with confusable numbers and letters"""
        # O0, I1, etc. should be valid
        assert license_complies_format("AB01CDE") == False  # Invalid - digits in positions 0-1
        assert license_complies_format("OI12CDE") == True   # Valid - letters in positions 0-1


class TestFormatLicense:
    """Test license plate formatting"""
    
    def test_format_with_confusable_chars(self):
        """Test formatting with character substitution"""
        # Should convert O->0, I->1, etc.
        result = format_license("OI34AES")
        assert '0' in result  # O should convert to 0
        assert '1' in result  # I should convert to 1


class TestGetCar:
    """Test get_car function"""
    
    def test_get_car_match(self):
        """Test matching license plate to vehicle"""
        license_plate = [10, 10, 50, 50, 0.9, 0]  # x1, y1, x2, y2, score, class_id
        vehicle_track_ids = np.array([
            [0, 0, 100, 100, 1],  # Vehicle contains license plate
            [200, 200, 300, 300, 2]
        ])
        
        result = get_car(license_plate, vehicle_track_ids)
        # Should return first vehicle since LP is within its bounds
        assert result[4] == 1  # car_id
    
    def test_get_car_no_match(self):
        """Test when no vehicle contains license plate"""
        license_plate = [10, 10, 50, 50, 0.9, 0]
        vehicle_track_ids = np.array([
            [100, 100, 150, 150, 1],  # License plate outside this vehicle
            [200, 200, 300, 300, 2]
        ])
        
        result = get_car(license_plate, vehicle_track_ids)
        # Should return -1 when no match
        assert result[4] == -1
