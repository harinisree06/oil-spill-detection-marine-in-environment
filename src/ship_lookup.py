"""
Ship Lookup Module
Fetches ship details using IMO number
"""
import requests
import logging
from typing import Dict, Optional
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ShipLookup:
    """Lookup ship information by IMO number"""
    
    def __init__(self):
        # Free APIs for ship lookup (you can add more)
        self.apis = {
            "vesselfinder": "https://www.vesselfinder.com/api/v1/vessel",
            "marinetraffic": "https://services.marinetraffic.com/api/exportvessel",
        }
    
    def lookup_by_imo(self, imo_number: str) -> Dict:
        """
        Lookup ship details by IMO number
        
        Args:
            imo_number: IMO number (7 digits)
            
        Returns:
            Dictionary with ship details
        """
        # Validate IMO format
        if not imo_number or len(str(imo_number).strip()) != 7:
            raise ValueError("IMO number must be 7 digits")
        
        imo_clean = str(imo_number).strip()
        
        # Try multiple sources
        ship_data = None
        
        # Method 1: VesselFinder (requires API key, using mock for now)
        try:
            ship_data = self._lookup_vesselfinder(imo_clean)
        except:
            pass
        
        # Method 2: MarineTraffic (requires API key, using mock for now)
        if not ship_data:
            try:
                ship_data = self._lookup_marinetraffic(imo_clean)
            except:
                pass
        
        # Method 3: Mock data for demonstration
        if not ship_data:
            ship_data = self._get_mock_ship_data(imo_clean)
        
        return ship_data
    
    def _lookup_vesselfinder(self, imo: str) -> Optional[Dict]:
        """Lookup using VesselFinder API (requires API key)"""
        # Placeholder - implement with actual API key
        # url = f"{self.apis['vesselfinder']}?imo={imo}&api_key=YOUR_KEY"
        # response = requests.get(url, timeout=10)
        # return response.json()
        return None
    
    def _lookup_marinetraffic(self, imo: str) -> Optional[Dict]:
        """Lookup using MarineTraffic API (requires API key)"""
        # Placeholder - implement with actual API key
        # url = f"{self.apis['marinetraffic']}?imo={imo}&api_key=YOUR_KEY"
        # response = requests.get(url, timeout=10)
        # return response.json()
        return None
    
    def _get_mock_ship_data(self, imo: str) -> Dict:
        """Generate mock ship data for demonstration"""
        # This is a fallback - replace with actual API calls when you have API keys
        
        # Generate consistent mock data based on IMO
        imo_int = int(imo) if imo.isdigit() else hash(imo) % 10000000
        
        ship_types = ["Container Ship", "Tanker", "Bulk Carrier", "Cargo Ship", "Oil Tanker"]
        ship_type = ship_types[imo_int % len(ship_types)]
        
        return {
            "imo": imo,
            "name": f"MV Ship {imo}",
            "ship_type": ship_type,
            "flag": "India",
            "gross_tonnage": 50000 + (imo_int % 100000),
            "deadweight": 80000 + (imo_int % 150000),
            "length": 200 + (imo_int % 100),
            "width": 30 + (imo_int % 20),
            "year_built": 2000 + (imo_int % 25),
            "owner": f"Shipping Company {imo_int % 10}",
            "operator": f"Operator {imo_int % 5}",
            "status": "In Service",
            "last_position": {
                "latitude": 19.0760 + (imo_int % 100) / 1000,
                "longitude": 72.8777 + (imo_int % 100) / 1000,
                "timestamp": "2025-02-16T12:00:00Z"
            },
            "source": "mock_data"
        }
    
    def lookup_by_mmsi(self, mmsi: str) -> Dict:
        """
        Lookup ship details by MMSI number
        
        Args:
            mmsi: MMSI number (9 digits)
            
        Returns:
            Dictionary with ship details
        """
        # Similar to IMO lookup
        if not mmsi or len(str(mmsi).strip()) != 9:
            raise ValueError("MMSI number must be 9 digits")
        
        mmsi_clean = str(mmsi).strip()
        
        # For now, return mock data
        mmsi_int = int(mmsi_clean) if mmsi_clean.isdigit() else hash(mmsi_clean) % 1000000000
        
        return {
            "mmsi": mmsi_clean,
            "imo": str(9000000 + (mmsi_int % 1000000)),
            "name": f"Vessel {mmsi_clean}",
            "ship_type": "Cargo Ship",
            "flag": "India",
            "status": "Active",
            "source": "mock_data"
        }
