"""
Configuration for Salida GIS Data Explorer
"""

# Salida GIS Services Configuration
# These are common ArcGIS service endpoints for Salida, CO
# You may need to update these URLs based on the actual services available

SALIDA_GIS_SERVICES = {
    # Main feature server - update with actual service URL
    "feature_server": "https://services.arcgis.com/your-org-id/arcgis/rest/services",

    # ArcGIS Hub URL
    "hub_url": "https://salida-gis-open-data-portal-cityofsalida.hub.arcgis.com",

    # Common service endpoints (examples - need to be discovered)
    "layers": [
        # Example layer structure:
        # {
        #     "name": "Parcels",
        #     "url": "https://services.arcgis.com/.../FeatureServer/0"
        # }
    ]
}

# Default search radius in meters for location queries
DEFAULT_SEARCH_RADIUS = 100

# ArcGIS REST API endpoints
ARCGIS_REST_ENDPOINTS = {
    "query": "/query",
    "info": "",
    "layers": "/layers"
}

# Output format options
OUTPUT_FORMATS = ["json", "table", "detailed"]
DEFAULT_OUTPUT_FORMAT = "detailed"
