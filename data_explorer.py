"""
Data Explorer
Main logic for discovering and querying GIS data for locations
"""

import json
from typing import Dict, List, Optional, Tuple
from arcgis_client import ArcGISClient
from tabulate import tabulate


class SalidaDataExplorer:
    """Explorer for querying Salida GIS data by location"""

    def __init__(self, service_url: str, search_radius: float = 100):
        """
        Initialize the data explorer

        Args:
            service_url: URL of the ArcGIS Feature Server
            search_radius: Default search radius in meters
        """
        self.client = ArcGISClient(service_url)
        self.search_radius = search_radius
        self.layers_cache = None

    def discover_layers(self, refresh: bool = False) -> List[Dict]:
        """
        Discover all available layers in the service

        Args:
            refresh: Force refresh of layers cache

        Returns:
            List of layer information dictionaries
        """
        if self.layers_cache is None or refresh:
            try:
                self.layers_cache = self.client.get_layers()
            except Exception as e:
                print(f"Error discovering layers: {e}")
                self.layers_cache = []

        return self.layers_cache

    def get_service_info(self) -> Dict:
        """
        Get information about the GIS service

        Returns:
            Service information dictionary
        """
        try:
            return self.client.get_service_info()
        except Exception as e:
            print(f"Error getting service info: {e}")
            return {}

    def explore_location(
        self,
        latitude: float,
        longitude: float,
        radius: Optional[float] = None
    ) -> Dict:
        """
        Explore all available data for a specific location

        Args:
            latitude: Latitude of the location
            longitude: Longitude of the location
            radius: Search radius in meters (uses default if not specified)

        Returns:
            Dictionary containing data from all layers
        """
        if radius is None:
            radius = self.search_radius

        layers = self.discover_layers()
        results = {
            'location': {
                'latitude': latitude,
                'longitude': longitude,
                'radius_meters': radius
            },
            'layers': {}
        }

        print(f"\nQuerying {len(layers)} layers for location ({latitude}, {longitude})...")
        print(f"Search radius: {radius} meters\n")

        for layer in layers:
            layer_id = layer.get('id')
            layer_name = layer.get('name', f'Layer {layer_id}')

            try:
                print(f"Querying layer: {layer_name} (ID: {layer_id})...")

                # Get layer info
                layer_info = self.client.get_layer_info(layer_id)

                # Query by location
                query_result = self.client.query_by_location(
                    layer_id=layer_id,
                    latitude=latitude,
                    longitude=longitude,
                    radius=radius,
                    return_geometry=True
                )

                feature_count = len(query_result.get('features', []))

                results['layers'][layer_name] = {
                    'layer_id': layer_id,
                    'layer_type': layer.get('type', 'Unknown'),
                    'geometry_type': layer_info.get('geometryType', 'Unknown'),
                    'feature_count': feature_count,
                    'fields': layer_info.get('fields', []),
                    'features': query_result.get('features', [])
                }

                print(f"  Found {feature_count} feature(s)")

            except Exception as e:
                print(f"  Error querying layer {layer_name}: {e}")
                results['layers'][layer_name] = {
                    'layer_id': layer_id,
                    'error': str(e)
                }

        return results

    def explore_extent(
        self,
        xmin: float,
        ymin: float,
        xmax: float,
        ymax: float
    ) -> Dict:
        """
        Explore all available data for a bounding box

        Args:
            xmin, ymin, xmax, ymax: Bounding box coordinates (WGS84)

        Returns:
            Dictionary containing data from all layers
        """
        layers = self.discover_layers()
        results = {
            'extent': {
                'xmin': xmin,
                'ymin': ymin,
                'xmax': xmax,
                'ymax': ymax
            },
            'layers': {}
        }

        print(f"\nQuerying {len(layers)} layers for extent...")
        print(f"Bounds: ({xmin}, {ymin}) to ({xmax}, {ymax})\n")

        for layer in layers:
            layer_id = layer.get('id')
            layer_name = layer.get('name', f'Layer {layer_id}')

            try:
                print(f"Querying layer: {layer_name} (ID: {layer_id})...")

                # Get layer info
                layer_info = self.client.get_layer_info(layer_id)

                # Query by extent
                query_result = self.client.query_by_extent(
                    layer_id=layer_id,
                    xmin=xmin,
                    ymin=ymin,
                    xmax=xmax,
                    ymax=ymax,
                    return_geometry=True
                )

                feature_count = len(query_result.get('features', []))

                results['layers'][layer_name] = {
                    'layer_id': layer_id,
                    'layer_type': layer.get('type', 'Unknown'),
                    'geometry_type': layer_info.get('geometryType', 'Unknown'),
                    'feature_count': feature_count,
                    'fields': layer_info.get('fields', []),
                    'features': query_result.get('features', [])
                }

                print(f"  Found {feature_count} feature(s)")

            except Exception as e:
                print(f"  Error querying layer {layer_name}: {e}")
                results['layers'][layer_name] = {
                    'layer_id': layer_id,
                    'error': str(e)
                }

        return results

    def print_results_summary(self, results: Dict):
        """
        Print a summary of exploration results

        Args:
            results: Results dictionary from explore_location or explore_extent
        """
        print("\n" + "=" * 80)
        print("EXPLORATION RESULTS SUMMARY")
        print("=" * 80)

        if 'location' in results:
            loc = results['location']
            print(f"\nLocation: ({loc['latitude']}, {loc['longitude']})")
            print(f"Search Radius: {loc['radius_meters']} meters")
        elif 'extent' in results:
            ext = results['extent']
            print(f"\nExtent: ({ext['xmin']}, {ext['ymin']}) to ({ext['xmax']}, {ext['ymax']})")

        print(f"\nLayers Queried: {len(results['layers'])}")

        layers_with_data = [
            name for name, data in results['layers'].items()
            if 'feature_count' in data and data['feature_count'] > 0
        ]

        print(f"Layers with Data: {len(layers_with_data)}")

        if layers_with_data:
            print("\nLayers containing data:")
            for layer_name in layers_with_data:
                layer_data = results['layers'][layer_name]
                print(f"  - {layer_name}: {layer_data['feature_count']} feature(s)")

        print("\n" + "=" * 80)

    def print_detailed_results(self, results: Dict):
        """
        Print detailed results including all feature attributes

        Args:
            results: Results dictionary from explore_location or explore_extent
        """
        self.print_results_summary(results)

        for layer_name, layer_data in results['layers'].items():
            if 'error' in layer_data:
                print(f"\n[{layer_name}] Error: {layer_data['error']}")
                continue

            if layer_data['feature_count'] == 0:
                continue

            print(f"\n{'=' * 80}")
            print(f"LAYER: {layer_name}")
            print(f"{'=' * 80}")
            print(f"Type: {layer_data['layer_type']}")
            print(f"Geometry: {layer_data['geometry_type']}")
            print(f"Features: {layer_data['feature_count']}")

            # Print each feature's attributes
            for idx, feature in enumerate(layer_data['features'], 1):
                print(f"\n--- Feature {idx} ---")
                attributes = feature.get('attributes', {})

                if attributes:
                    # Format as table
                    table_data = [[k, v] for k, v in attributes.items()]
                    print(tabulate(table_data, headers=['Attribute', 'Value'], tablefmt='simple'))

                # Print geometry info if available
                if 'geometry' in feature:
                    geometry = feature['geometry']
                    print(f"\nGeometry Type: {layer_data['geometry_type']}")
                    if 'x' in geometry and 'y' in geometry:
                        print(f"  Coordinates: ({geometry['y']:.6f}, {geometry['x']:.6f})")
                    elif 'rings' in geometry:
                        print(f"  Polygon with {len(geometry['rings'])} ring(s)")
                    elif 'paths' in geometry:
                        print(f"  Polyline with {len(geometry['paths'])} path(s)")

    def export_results(self, results: Dict, output_file: str):
        """
        Export results to JSON file

        Args:
            results: Results dictionary from explore_location or explore_extent
            output_file: Path to output file
        """
        try:
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nResults exported to: {output_file}")
        except Exception as e:
            print(f"Error exporting results: {e}")

    def list_layers_info(self):
        """
        Print information about all available layers
        """
        layers = self.discover_layers()

        if not layers:
            print("No layers found or error discovering layers.")
            return

        print(f"\nAvailable Layers: {len(layers)}")
        print("=" * 80)

        table_data = []
        for layer in layers:
            layer_id = layer.get('id')
            layer_name = layer.get('name', 'Unknown')
            layer_type = layer.get('type', 'Unknown')

            try:
                layer_info = self.client.get_layer_info(layer_id)
                geometry_type = layer_info.get('geometryType', 'N/A')
                feature_count = layer_info.get('count', 'Unknown')
            except:
                geometry_type = 'Error'
                feature_count = 'Error'

            table_data.append([
                layer_id,
                layer_name,
                layer_type,
                geometry_type,
                feature_count
            ])

        print(tabulate(
            table_data,
            headers=['ID', 'Name', 'Type', 'Geometry', 'Feature Count'],
            tablefmt='grid'
        ))
