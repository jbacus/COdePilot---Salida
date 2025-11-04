# Salida GIS Data Explorer

A Python application for exploring and querying geographic data from the City of Salida, Colorado's open GIS data portal.

## Features

- **Connect to ArcGIS REST API services** - Works with any ArcGIS FeatureServer
- **Discover all available data layers** - Automatically detect and list all layers in a service
- **Query by location** - Search using coordinates, addresses, or bounding boxes
- **Comprehensive data viewing** - See all attributes and geometry for features at a location
- **Multiple output formats** - Summary, detailed, or JSON output
- **Export capabilities** - Save results to JSON files for later analysis
- **Interactive mode** - Guided exploration with menu-driven interface
- **Service discovery tool** - Helper to find service URLs from the portal

## Quick Start

### 1. Installation

```bash
pip install -r requirements.txt
```

### 2. Find Service URLs

Before you can query data, you need to find the ArcGIS service URLs from the Salida portal:

```bash
python discover_services.py
```

This will guide you through finding the service URLs. See [SETUP.md](SETUP.md) for detailed instructions.

### 3. Configure

Create a `.env` file with your service URL:

```bash
cp .env.example .env
# Edit .env and add your ARCGIS_FEATURE_SERVER_URL
```

### 4. Explore Data

List available layers:
```bash
python salida_gis_explorer.py list-layers
```

Query downtown Salida:
```bash
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003
```

## Usage

### Command Line Interface

The tool provides several commands:

#### List Layers
```bash
python salida_gis_explorer.py list-layers
```

#### Query by Coordinates
```bash
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --radius 50
```

#### Query by Address
```bash
python salida_gis_explorer.py query-address --address "City Hall, Salida, CO"
python salida_gis_explorer.py query-address --address "123 Main St, Salida, CO" --radius 100
```

#### Query by Bounding Box
```bash
python salida_gis_explorer.py query-extent \
  --xmin -106.0050 --ymin 38.5330 \
  --xmax -105.9980 --ymax 38.5365
```

#### Service Information
```bash
python salida_gis_explorer.py info
```

#### Interactive Mode
```bash
python salida_gis_explorer.py interactive
```

### Output Formats

Control output format with `--format`:

```bash
# Summary only
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --format summary

# Detailed (default)
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --format detailed

# Raw JSON
python salida_gis_explorer.py query-location --lat 38.5347 --lon -106.0003 --format json
```

### Exporting Results

Save results to a file:

```bash
python salida_gis_explorer.py query-location \
  --lat 38.5347 --lon -106.0003 \
  --output results.json
```

## Documentation

- **[SETUP.md](SETUP.md)** - Detailed setup and configuration instructions
- **[USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)** - Comprehensive usage examples and use cases
- **[example_usage.py](example_usage.py)** - Example script for programmatic usage

## Configuration

### Environment Variables

Create a `.env` file with:

```bash
ARCGIS_FEATURE_SERVER_URL=https://services.arcgis.com/your-org-id/arcgis/rest/services/ServiceName/FeatureServer
SEARCH_RADIUS=100
OUTPUT_FORMAT=detailed
```

### Command Line Options

All settings can also be provided via command line:

```bash
python salida_gis_explorer.py \
  --service-url "https://services.arcgis.com/.../FeatureServer" \
  --radius 100 \
  query-location --lat 38.5347 --lon -106.0003
```

## Data Sources

- **City of Salida GIS Open Data Portal**: https://salida-gis-open-data-portal-cityofsalida.hub.arcgis.com

## Architecture

The application consists of several modules:

- **arcgis_client.py** - Low-level ArcGIS REST API client
- **data_explorer.py** - High-level data exploration logic
- **salida_gis_explorer.py** - Command-line interface
- **discover_services.py** - Service discovery tool
- **config.py** - Configuration settings
- **example_usage.py** - Programmatic usage examples

## Requirements

- Python 3.7+
- requests >= 2.31.0
- click >= 8.1.0
- tabulate >= 0.9.0
- python-dotenv >= 1.0.0

## Common Salida, CO Locations

For testing, here are some coordinates in Salida:

- **Downtown Salida**: 38.5347° N, -106.0003° W
- **City Hall area**: 38.5350° N, -106.0025° W
- **Riverside Park**: 38.5333° N, -105.9967° W

## License

This tool is provided as-is for exploring public GIS data from the City of Salida, Colorado.

## Support

For issues or questions:
1. Check [SETUP.md](SETUP.md) for configuration help
2. See [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) for usage examples
3. Review the ArcGIS REST API documentation
