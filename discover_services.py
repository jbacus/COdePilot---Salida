#!/usr/bin/env python3
"""
Service Discovery Tool
Helps discover ArcGIS services from the Salida GIS portal
"""

import requests
import json
from urllib.parse import urljoin

def discover_arcgis_services(hub_url):
    """
    Attempt to discover ArcGIS services from a hub URL

    Args:
        hub_url: The ArcGIS Hub URL
    """
    print(f"Attempting to discover services from: {hub_url}")
    print("="*80)

    # Common endpoints to try
    endpoints = [
        "/api/v3/datasets",
        "/api/feed/dcat-us/1.1.json",
        "/api/search/v1",
    ]

    session = requests.Session()
    session.headers.update({'User-Agent': 'SalidaGISExplorer/1.0'})

    for endpoint in endpoints:
        try:
            url = urljoin(hub_url, endpoint)
            print(f"\nTrying: {url}")

            response = session.get(url, timeout=10)

            if response.status_code == 200:
                print(f"✓ Success! Status: {response.status_code}")

                try:
                    data = response.json()
                    print(f"Response contains JSON data")

                    # Try to extract service URLs
                    extract_service_urls(data, endpoint)

                except json.JSONDecodeError:
                    print(f"Response is not JSON")

            else:
                print(f"✗ Status: {response.status_code}")

        except requests.RequestException as e:
            print(f"✗ Error: {e}")

    print("\n" + "="*80)
    print("Manual Discovery Instructions:")
    print("="*80)
    print("""
1. Visit the Salida GIS Hub in your web browser:
   https://salida-gis-open-data-portal-cityofsalida.hub.arcgis.com

2. Browse available datasets and click on any dataset

3. Look for:
   - "View API" button
   - "Service URL" link
   - "Developer Resources" section

4. The URL should look like:
   https://services.arcgis.com/[org-id]/arcgis/rest/services/[ServiceName]/FeatureServer

5. Copy that URL and use it to configure the explorer:

   # In .env file:
   ARCGIS_FEATURE_SERVER_URL=<paste URL here>

   # Or via command line:
   python salida_gis_explorer.py --service-url "<paste URL here>" list-layers

Common service types to look for:
- Parcels
- Zoning
- City Boundaries
- Streets
- Utilities
- Public Facilities
- Land Use
    """)

def extract_service_urls(data, endpoint_type):
    """
    Try to extract service URLs from API response
    """
    service_urls = set()

    def recursive_search(obj, depth=0):
        """Recursively search for URLs in nested structures"""
        if depth > 10:  # Limit recursion depth
            return

        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(key, str) and 'url' in key.lower():
                    if isinstance(value, str) and 'FeatureServer' in value:
                        service_urls.add(value)
                elif isinstance(value, (dict, list)):
                    recursive_search(value, depth + 1)

        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, (dict, list)):
                    recursive_search(item, depth + 1)

    # Search for service URLs
    recursive_search(data)

    if service_urls:
        print("\n✓ Found potential service URLs:")
        for url in service_urls:
            print(f"  - {url}")
    else:
        print("\n✗ No FeatureServer URLs found in response")

def test_service_url(service_url):
    """
    Test if a service URL is valid and accessible
    """
    print(f"\nTesting service URL: {service_url}")
    print("="*80)

    try:
        response = requests.get(
            service_url,
            params={'f': 'json'},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()

            print("✓ Service is accessible!")
            print(f"\nService Name: {data.get('serviceDescription', 'N/A')}")
            print(f"Max Record Count: {data.get('maxRecordCount', 'N/A')}")
            print(f"Supported Query Formats: {data.get('supportedQueryFormats', 'N/A')}")

            if 'layers' in data:
                print(f"\nAvailable Layers: {len(data['layers'])}")
                for layer in data['layers'][:5]:  # Show first 5
                    print(f"  - {layer.get('name')} (ID: {layer.get('id')})")

                if len(data['layers']) > 5:
                    print(f"  ... and {len(data['layers']) - 5} more")

            return True

        else:
            print(f"✗ Service returned status: {response.status_code}")
            return False

    except requests.RequestException as e:
        print(f"✗ Error accessing service: {e}")
        return False

def main():
    """Main entry point"""
    import sys

    print("Salida GIS Service Discovery Tool")
    print("="*80)

    hub_url = "https://salida-gis-open-data-portal-cityofsalida.hub.arcgis.com"

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            if len(sys.argv) > 2:
                test_service_url(sys.argv[2])
            else:
                print("Usage: python discover_services.py test <service_url>")
        else:
            hub_url = sys.argv[1]
            discover_arcgis_services(hub_url)
    else:
        discover_arcgis_services(hub_url)

if __name__ == '__main__':
    main()
