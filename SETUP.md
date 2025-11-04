# Setup Guide for Salida GIS Data Explorer

This guide will help you set up and configure the Salida GIS Data Explorer to connect to the City of Salida's open GIS data portal.

## Prerequisites

- Python 3.7 or higher
- pip (Python package installer)
- Internet connection

## Installation

1. Clone or download this repository

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

## Finding the ArcGIS Service URLs

To use this tool, you need to find the actual ArcGIS Feature Server URLs from the Salida GIS portal. Here's how:

### Step 1: Visit the Portal

Go to the Salida GIS Open Data Portal:
https://salida-gis-open-data-portal-cityofsalida.hub.arcgis.com

### Step 2: Browse Available Datasets

1. Browse the available datasets on the portal
2. Click on any dataset you're interested in
3. Look for a button or link that says "View API" or "Service URL"

### Step 3: Find the Feature Server URL

The URL you need will typically look like one of these formats:

```
https://services.arcgis.com/[org-id]/arcgis/rest/services/[ServiceName]/FeatureServer
https://services1.arcgis.com/[org-id]/arcgis/rest/services/[ServiceName]/FeatureServer
```

Common Salida GIS services might include:
- Parcels
- Zoning
- Streets
- Utilities
- City Boundaries
- etc.

### Step 4: Verify the Service

Open the Feature Server URL in your web browser and add `?f=json` at the end:

```
https://services.arcgis.com/[org-id]/arcgis/rest/services/[ServiceName]/FeatureServer?f=json
```

You should see JSON data describing the service and its layers.

## Configuration

### Option 1: Environment Variables (Recommended)

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your service URL:
```bash
ARCGIS_FEATURE_SERVER_URL=https://services.arcgis.com/YOUR_ORG_ID/arcgis/rest/services/ServiceName/FeatureServer
SEARCH_RADIUS=100
OUTPUT_FORMAT=detailed
```

### Option 2: Command Line Arguments

You can also provide the service URL directly when running commands:

```bash
python salida_gis_explorer.py --service-url "YOUR_SERVICE_URL" list-layers
```

## Example Service URLs

Here are some common patterns for ArcGIS services (you'll need to find the actual URLs for Salida):

```bash
# Parcels
ARCGIS_FEATURE_SERVER_URL=https://services.arcgis.com/abc123/arcgis/rest/services/Parcels/FeatureServer

# Zoning
ARCGIS_FEATURE_SERVER_URL=https://services.arcgis.com/abc123/arcgis/rest/services/Zoning/FeatureServer

# Combined Services (multiple layers in one service)
ARCGIS_FEATURE_SERVER_URL=https://services.arcgis.com/abc123/arcgis/rest/services/CityData/FeatureServer
```

## Salida, CO Coordinates

For testing, here are some coordinates in Salida, CO:

- **Downtown Salida**: 38.5347° N, -106.0003° W
- **City Hall area**: 38.5350° N, -106.0025° W
- **Riverside Park**: 38.5333° N, -105.9967° W

## Quick Test

Once you have a service URL configured, test the connection:

```bash
# List all available layers
python salida_gis_explorer.py list-layers

# Query downtown Salida
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003

# Query by address
python salida_gis_explorer.py query-address --address "City Hall, Salida, CO"
```

## Troubleshooting

### "Error: No service URL configured"

Make sure you've either:
1. Created a `.env` file with the `ARCGIS_FEATURE_SERVER_URL` variable, or
2. Passed the `--service-url` option when running commands

### "Error discovering layers"

- Verify the service URL is correct
- Make sure the URL ends with `/FeatureServer` (not `/MapServer`)
- Check that the service is publicly accessible
- Try opening the URL in a web browser with `?f=json` added

### "Connection timeout"

- Check your internet connection
- The ArcGIS service might be temporarily unavailable
- Try increasing the timeout in `arcgis_client.py` if needed

## Finding Multiple Services

The Salida portal may have multiple services for different types of data. You can:

1. Use one service at a time by changing the `ARCGIS_FEATURE_SERVER_URL`
2. Create multiple `.env` files (e.g., `.env.parcels`, `.env.zoning`)
3. Run queries against different services as needed

## Need Help?

If you can't find the service URLs:

1. Check the "About" or "API" section on the Salida GIS portal
2. Look for documentation or developer resources
3. Contact the City of Salida GIS department
4. Check if there's a public REST API documentation page
