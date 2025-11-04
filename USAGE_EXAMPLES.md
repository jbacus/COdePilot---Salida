# Usage Examples

This document provides practical examples of using the Salida GIS Data Explorer.

## Prerequisites

Make sure you've completed the setup in `SETUP.md` and have configured your service URL.

## Basic Usage

### List Available Layers

See what data layers are available in the service:

```bash
python salida_gis_explorer.py list-layers
```

This will display a table showing:
- Layer ID
- Layer Name
- Layer Type
- Geometry Type
- Feature Count

### Query by Coordinates

Query all data at a specific location using latitude and longitude:

```bash
# Downtown Salida
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003
```

With custom search radius (in meters):

```bash
# Search within 50 meters
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --radius 50

# Search within 500 meters
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --radius 500
```

### Query by Address

Query data using an address (uses geocoding):

```bash
python salida_gis_explorer.py query-address --address "123 Main St, Salida, CO"

# With specific radius
python salida_gis_explorer.py query-address --address "City Hall, Salida, CO" --radius 100
```

### Query by Bounding Box

Query data within a geographic extent:

```bash
# Small area around downtown Salida
python salida_gis_explorer.py query-extent \
  --xmin -106.0050 --ymin 38.5330 \
  --xmax -105.9980 --ymax 38.5365
```

### View Service Information

Get information about the GIS service:

```bash
python salida_gis_explorer.py info
```

## Output Formats

### Summary Format

Show only a summary of results:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format summary
```

### Detailed Format (Default)

Show all attributes for each feature:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format detailed
```

### JSON Format

Output raw JSON data:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format json
```

## Exporting Results

### Save to JSON File

Export query results to a file:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --output results.json
```

### Export with Custom Filename

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --output salida_downtown_$(date +%Y%m%d).json
```

## Interactive Mode

Launch interactive mode for guided exploration:

```bash
python salida_gis_explorer.py interactive
```

This will present a menu with options to:
1. Query by coordinates
2. Query by address
3. List available layers
4. View service information
5. Exit

## Advanced Examples

### Batch Processing Multiple Locations

Create a shell script to query multiple locations:

```bash
#!/bin/bash
# query_locations.sh

locations=(
  "38.5347,-106.0003"  # Downtown
  "38.5350,-106.0025"  # City Hall
  "38.5333,-105.9967"  # Riverside Park
)

for loc in "${locations[@]}"; do
  IFS=',' read -r lat lon <<< "$loc"
  echo "Querying location: $lat, $lon"
  python salida_gis_explorer.py query-location \
    --lat $lat --lon $lon \
    --output "results_${lat}_${lon}.json" \
    --format summary
done
```

### Using Custom Service URL

Override the service URL from the command line:

```bash
python salida_gis_explorer.py \
  --service-url "https://services.arcgis.com/abc123/arcgis/rest/services/Parcels/FeatureServer" \
  list-layers
```

### Combining with Other Tools

#### Parse JSON with jq

Extract specific data from JSON output:

```bash
# Get all parcel IDs
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format json | jq '.layers.Parcels.features[].attributes.PARCEL_ID'

# Count features in each layer
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format json | jq '.layers | to_entries | map({layer: .key, count: .value.feature_count})'
```

#### Create a Report

Generate a simple text report:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format detailed > location_report.txt
```

## Practical Use Cases

### Property Research

Query parcel data for a specific address:

```bash
python salida_gis_explorer.py query-address \
  --address "123 Main St, Salida, CO" \
  --radius 10 \
  --output property_data.json
```

### Zoning Analysis

Query zoning information for a location:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --radius 50 \
  --format detailed | grep -A 20 "LAYER: Zoning"
```

### Infrastructure Planning

Query utilities and infrastructure in an area:

```bash
python salida_gis_explorer.py query-extent \
  --xmin -106.0050 --ymin 38.5330 \
  --xmax -105.9980 --ymax 38.5365 \
  --output infrastructure_area.json
```

### Environmental Assessment

Query multiple environmental layers:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --radius 500 \
  --format json | jq '.layers | keys[]' | \
  grep -i -E '(flood|wetland|environment|habitat)'
```

## Tips and Best Practices

### 1. Start with List Layers

Always start by listing layers to understand what data is available:

```bash
python salida_gis_explorer.py list-layers
```

### 2. Use Appropriate Search Radius

- For precise location queries (parcels, buildings): 10-50 meters
- For neighborhood analysis: 100-500 meters
- For area-wide studies: Use bounding box queries instead

### 3. Use Summary Format First

When exploring, use summary format to quickly see what data is available:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --format summary
```

Then use detailed format for specific layers of interest.

### 4. Save Results for Later Analysis

Always export results when doing research:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --output results.json
```

### 5. Verify Coordinates

Use a mapping service (Google Maps, OpenStreetMap) to verify coordinates before querying.

## Troubleshooting Queries

### No Results Found

If your query returns no results:

1. Increase the search radius
2. Verify coordinates are correct (lat/lon order matters!)
3. Check if the layer has data in that area
4. Try a bounding box query instead of point query

### Too Many Results

If you're getting too much data:

1. Decrease the search radius
2. Use a more precise location
3. Filter results using JSON tools like `jq`

### Slow Queries

If queries are slow:

1. Reduce the search radius
2. Query fewer layers (use a specific service with fewer layers)
3. Use summary format instead of detailed
4. Check your internet connection

## Getting Help

For more information:

- See `README.md` for installation and basic usage
- See `SETUP.md` for configuration details
- Check the [ArcGIS REST API documentation](https://developers.arcgis.com/rest/)
