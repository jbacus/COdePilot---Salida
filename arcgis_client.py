"""
ArcGIS REST API Client
Handles communication with ArcGIS services
"""

import requests
import json
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin


class ArcGISClient:
    """Client for interacting with ArcGIS REST API services"""

    def __init__(self, base_url: str, timeout: int = 30):
        """
        Initialize the ArcGIS client

        Args:
            base_url: Base URL of the ArcGIS Feature Server
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SalidaGISExplorer/1.0'
        })

    def get_service_info(self) -> Dict:
        """
        Get information about the feature service

        Returns:
            Dictionary containing service metadata
        """
        params = {'f': 'json'}
        response = self.session.get(
            self.base_url,
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def get_layers(self) -> List[Dict]:
        """
        Get list of all layers in the service

        Returns:
            List of layer dictionaries with id, name, and type
        """
        service_info = self.get_service_info()
        layers = []

        if 'layers' in service_info:
            layers.extend(service_info['layers'])

        if 'tables' in service_info:
            layers.extend(service_info['tables'])

        return layers

    def get_layer_info(self, layer_id: int) -> Dict:
        """
        Get detailed information about a specific layer

        Args:
            layer_id: The layer ID

        Returns:
            Dictionary containing layer metadata
        """
        layer_url = f"{self.base_url}/{layer_id}"
        params = {'f': 'json'}
        response = self.session.get(
            layer_url,
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def query_by_location(
        self,
        layer_id: int,
        latitude: float,
        longitude: float,
        radius: float = 100,
        return_geometry: bool = True,
        out_fields: str = "*"
    ) -> Dict:
        """
        Query a layer by geographic location

        Args:
            layer_id: The layer ID to query
            latitude: Latitude of the search point
            longitude: Longitude of the search point
            radius: Search radius in meters
            return_geometry: Whether to include geometry in results
            out_fields: Fields to return (default "*" for all)

        Returns:
            Dictionary containing query results
        """
        layer_url = f"{self.base_url}/{layer_id}/query"

        # Create a point geometry with buffer
        geometry = {
            "x": longitude,
            "y": latitude,
            "spatialReference": {"wkid": 4326}
        }

        params = {
            'f': 'json',
            'geometry': json.dumps(geometry),
            'geometryType': 'esriGeometryPoint',
            'inSR': 4326,
            'spatialRel': 'esriSpatialRelIntersects',
            'distance': radius,
            'units': 'esriSRUnit_Meter',
            'returnGeometry': 'true' if return_geometry else 'false',
            'outFields': out_fields,
            'outSR': 4326
        }

        response = self.session.get(
            layer_url,
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def query_by_extent(
        self,
        layer_id: int,
        xmin: float,
        ymin: float,
        xmax: float,
        ymax: float,
        return_geometry: bool = True,
        out_fields: str = "*"
    ) -> Dict:
        """
        Query a layer by bounding box extent

        Args:
            layer_id: The layer ID to query
            xmin, ymin, xmax, ymax: Bounding box coordinates (WGS84)
            return_geometry: Whether to include geometry in results
            out_fields: Fields to return (default "*" for all)

        Returns:
            Dictionary containing query results
        """
        layer_url = f"{self.base_url}/{layer_id}/query"

        geometry = {
            "xmin": xmin,
            "ymin": ymin,
            "xmax": xmax,
            "ymax": ymax,
            "spatialReference": {"wkid": 4326}
        }

        params = {
            'f': 'json',
            'geometry': json.dumps(geometry),
            'geometryType': 'esriGeometryEnvelope',
            'inSR': 4326,
            'spatialRel': 'esriSpatialRelIntersects',
            'returnGeometry': 'true' if return_geometry else 'false',
            'outFields': out_fields,
            'outSR': 4326
        }

        response = self.session.get(
            layer_url,
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def query_all_features(
        self,
        layer_id: int,
        where: str = "1=1",
        return_geometry: bool = False,
        out_fields: str = "*",
        max_records: Optional[int] = 1000
    ) -> Dict:
        """
        Query all features from a layer

        Args:
            layer_id: The layer ID to query
            where: SQL where clause (default "1=1" for all)
            return_geometry: Whether to include geometry in results
            out_fields: Fields to return (default "*" for all)
            max_records: Maximum number of records to return

        Returns:
            Dictionary containing query results
        """
        layer_url = f"{self.base_url}/{layer_id}/query"

        params = {
            'f': 'json',
            'where': where,
            'returnGeometry': 'true' if return_geometry else 'false',
            'outFields': out_fields,
            'outSR': 4326
        }

        if max_records:
            params['resultRecordCount'] = max_records

        response = self.session.get(
            layer_url,
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Geocode an address to coordinates using ArcGIS World Geocoding Service

        Args:
            address: Address string to geocode

        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        geocode_url = "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"

        params = {
            'f': 'json',
            'address': address,
            'maxLocations': 1
        }

        try:
            response = self.session.get(
                geocode_url,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()

            if data.get('candidates') and len(data['candidates']) > 0:
                location = data['candidates'][0]['location']
                return (location['y'], location['x'])
        except Exception as e:
            print(f"Geocoding failed: {e}")

        return None
