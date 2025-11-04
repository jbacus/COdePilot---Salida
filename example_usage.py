#!/usr/bin/env python3
"""
Example script demonstrating how to use the Salida GIS Explorer programmatically
"""

import sys
from data_explorer import SalidaDataExplorer

def main():
    # Example service URL (replace with actual Salida service URL)
    service_url = "https://services.arcgis.com/YOUR_ORG_ID/arcgis/rest/services/ServiceName/FeatureServer"

    # Check if service URL is still placeholder
    if "YOUR_ORG_ID" in service_url:
        print("Error: Please update the service_url with actual Salida GIS service URL")
        print("See SETUP.md for instructions on finding the service URL")
        sys.exit(1)

    # Initialize the explorer
    print("Initializing Salida GIS Data Explorer...")
    explorer = SalidaDataExplorer(service_url, search_radius=100)

    # Example 1: List all available layers
    print("\n" + "="*80)
    print("Example 1: Listing all available layers")
    print("="*80)
    explorer.list_layers_info()

    # Example 2: Query a specific location in Salida
    print("\n" + "="*80)
    print("Example 2: Querying downtown Salida")
    print("="*80)

    # Downtown Salida coordinates
    lat = 38.5347
    lon = -106.0003
    radius = 100  # meters

    results = explorer.explore_location(lat, lon, radius)

    # Display results
    explorer.print_detailed_results(results)

    # Example 3: Export results to JSON
    print("\n" + "="*80)
    print("Example 3: Exporting results to JSON")
    print("="*80)

    output_file = "salida_downtown_data.json"
    explorer.export_results(results, output_file)

    # Example 4: Query by extent (bounding box)
    print("\n" + "="*80)
    print("Example 4: Querying by bounding box")
    print("="*80)

    # Small area around downtown Salida
    xmin, ymin = -106.0050, 38.5330
    xmax, ymax = -105.9980, 38.5365

    extent_results = explorer.explore_extent(xmin, ymin, xmax, ymax)
    explorer.print_results_summary(extent_results)

    # Example 5: Access specific layer data programmatically
    print("\n" + "="*80)
    print("Example 5: Accessing layer data programmatically")
    print("="*80)

    for layer_name, layer_data in results['layers'].items():
        if 'feature_count' in layer_data and layer_data['feature_count'] > 0:
            print(f"\nLayer: {layer_name}")
            print(f"Features found: {layer_data['feature_count']}")

            # Access individual features
            for idx, feature in enumerate(layer_data['features'][:3], 1):  # First 3 features
                print(f"\n  Feature {idx} attributes:")
                for key, value in feature['attributes'].items():
                    print(f"    {key}: {value}")

    print("\n" + "="*80)
    print("Examples completed!")
    print("="*80)


if __name__ == '__main__':
    main()
