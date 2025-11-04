#!/usr/bin/env python3
"""
Salida GIS Data Explorer
Command-line tool for exploring GIS data from the City of Salida, CO
"""

import os
import sys
import click
from typing import Optional
from dotenv import load_dotenv
from data_explorer import SalidaDataExplorer
from config import DEFAULT_SEARCH_RADIUS, DEFAULT_OUTPUT_FORMAT

# Load environment variables
load_dotenv()


@click.group()
@click.option('--service-url', envvar='ARCGIS_FEATURE_SERVER_URL',
              help='ArcGIS Feature Server URL')
@click.option('--radius', envvar='SEARCH_RADIUS', type=float,
              default=DEFAULT_SEARCH_RADIUS,
              help='Search radius in meters')
@click.pass_context
def cli(ctx, service_url: Optional[str], radius: float):
    """Salida GIS Data Explorer - Query geographic data by location"""
    ctx.ensure_object(dict)

    if service_url:
        ctx.obj['explorer'] = SalidaDataExplorer(service_url, search_radius=radius)
        ctx.obj['service_url'] = service_url
    else:
        ctx.obj['explorer'] = None
        ctx.obj['service_url'] = None

    ctx.obj['radius'] = radius


@cli.command()
@click.pass_context
def list_layers(ctx):
    """List all available data layers"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        click.echo("\nPlease provide a service URL using one of these methods:", err=True)
        click.echo("  1. Set ARCGIS_FEATURE_SERVER_URL environment variable", err=True)
        click.echo("  2. Use --service-url option", err=True)
        click.echo("\nSee SETUP.md for instructions on finding service URLs.", err=True)
        sys.exit(1)

    explorer.list_layers_info()


@cli.command()
@click.option('--lat', type=float, required=True, help='Latitude')
@click.option('--lon', type=float, required=True, help='Longitude')
@click.option('--radius', type=float, help='Search radius in meters (overrides default)')
@click.option('--output', '-o', help='Output file path (JSON)')
@click.option('--format', 'output_format',
              type=click.Choice(['summary', 'detailed', 'json'], case_sensitive=False),
              default='detailed',
              help='Output format')
@click.pass_context
def query_location(ctx, lat: float, lon: float, radius: Optional[float],
                   output: Optional[str], output_format: str):
    """Query data for a specific location by coordinates"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        click.echo("\nPlease provide a service URL using one of these methods:", err=True)
        click.echo("  1. Set ARCGIS_FEATURE_SERVER_URL environment variable", err=True)
        click.echo("  2. Use --service-url option", err=True)
        click.echo("\nSee SETUP.md for instructions on finding service URLs.", err=True)
        sys.exit(1)

    if radius is None:
        radius = ctx.obj['radius']

    # Validate coordinates
    if not (-90 <= lat <= 90):
        click.echo(f"Error: Invalid latitude {lat}. Must be between -90 and 90.", err=True)
        sys.exit(1)

    if not (-180 <= lon <= 180):
        click.echo(f"Error: Invalid longitude {lon}. Must be between -180 and 180.", err=True)
        sys.exit(1)

    # Perform the query
    results = explorer.explore_location(lat, lon, radius)

    # Display results
    if output_format == 'summary':
        explorer.print_results_summary(results)
    elif output_format == 'detailed':
        explorer.print_detailed_results(results)
    elif output_format == 'json':
        import json
        click.echo(json.dumps(results, indent=2))

    # Export to file if requested
    if output:
        explorer.export_results(results, output)


@cli.command()
@click.option('--address', required=True, help='Address to geocode and query')
@click.option('--radius', type=float, help='Search radius in meters (overrides default)')
@click.option('--output', '-o', help='Output file path (JSON)')
@click.option('--format', 'output_format',
              type=click.Choice(['summary', 'detailed', 'json'], case_sensitive=False),
              default='detailed',
              help='Output format')
@click.pass_context
def query_address(ctx, address: str, radius: Optional[float],
                  output: Optional[str], output_format: str):
    """Query data for a location by address (uses geocoding)"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        sys.exit(1)

    if radius is None:
        radius = ctx.obj['radius']

    click.echo(f"Geocoding address: {address}")

    # Geocode the address
    coords = explorer.client.geocode_address(address)

    if not coords:
        click.echo(f"Error: Could not geocode address: {address}", err=True)
        sys.exit(1)

    lat, lon = coords
    click.echo(f"Found coordinates: ({lat}, {lon})")

    # Perform the query
    results = explorer.explore_location(lat, lon, radius)

    # Display results
    if output_format == 'summary':
        explorer.print_results_summary(results)
    elif output_format == 'detailed':
        explorer.print_detailed_results(results)
    elif output_format == 'json':
        import json
        click.echo(json.dumps(results, indent=2))

    # Export to file if requested
    if output:
        explorer.export_results(results, output)


@cli.command()
@click.option('--xmin', type=float, required=True, help='Minimum longitude')
@click.option('--ymin', type=float, required=True, help='Minimum latitude')
@click.option('--xmax', type=float, required=True, help='Maximum longitude')
@click.option('--ymax', type=float, required=True, help='Maximum latitude')
@click.option('--output', '-o', help='Output file path (JSON)')
@click.option('--format', 'output_format',
              type=click.Choice(['summary', 'detailed', 'json'], case_sensitive=False),
              default='detailed',
              help='Output format')
@click.pass_context
def query_extent(ctx, xmin: float, ymin: float, xmax: float, ymax: float,
                 output: Optional[str], output_format: str):
    """Query data for a bounding box extent"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        sys.exit(1)

    # Validate coordinates
    if not (-90 <= ymin <= 90 and -90 <= ymax <= 90):
        click.echo("Error: Invalid latitude values. Must be between -90 and 90.", err=True)
        sys.exit(1)

    if not (-180 <= xmin <= 180 and -180 <= xmax <= 180):
        click.echo("Error: Invalid longitude values. Must be between -180 and 180.", err=True)
        sys.exit(1)

    if xmin >= xmax or ymin >= ymax:
        click.echo("Error: Invalid extent. Min values must be less than max values.", err=True)
        sys.exit(1)

    # Perform the query
    results = explorer.explore_extent(xmin, ymin, xmax, ymax)

    # Display results
    if output_format == 'summary':
        explorer.print_results_summary(results)
    elif output_format == 'detailed':
        explorer.print_detailed_results(results)
    elif output_format == 'json':
        import json
        click.echo(json.dumps(results, indent=2))

    # Export to file if requested
    if output:
        explorer.export_results(results, output)


@cli.command()
@click.pass_context
def info(ctx):
    """Display information about the GIS service"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        sys.exit(1)

    service_info = explorer.get_service_info()

    if service_info:
        click.echo("\n" + "=" * 80)
        click.echo("SERVICE INFORMATION")
        click.echo("=" * 80)

        for key, value in service_info.items():
            if key not in ['layers', 'tables']:
                click.echo(f"{key}: {value}")

        if 'layers' in service_info:
            click.echo(f"\nTotal Layers: {len(service_info['layers'])}")

        if 'tables' in service_info:
            click.echo(f"Total Tables: {len(service_info['tables'])}")

        click.echo("=" * 80)


@cli.command()
@click.pass_context
def interactive(ctx):
    """Interactive mode for exploring data"""
    explorer = ctx.obj.get('explorer')

    if not explorer:
        click.echo("Error: No service URL configured.", err=True)
        sys.exit(1)

    click.echo("=" * 80)
    click.echo("Salida GIS Data Explorer - Interactive Mode")
    click.echo("=" * 80)

    while True:
        click.echo("\nOptions:")
        click.echo("  1. Query by coordinates")
        click.echo("  2. Query by address")
        click.echo("  3. List available layers")
        click.echo("  4. Service information")
        click.echo("  5. Exit")

        choice = click.prompt("\nSelect an option", type=int)

        if choice == 1:
            lat = click.prompt("Enter latitude", type=float)
            lon = click.prompt("Enter longitude", type=float)
            radius = click.prompt("Enter search radius (meters)",
                                 type=float, default=ctx.obj['radius'])

            results = explorer.explore_location(lat, lon, radius)
            explorer.print_detailed_results(results)

            if click.confirm("\nExport results to file?"):
                output_file = click.prompt("Enter output file path")
                explorer.export_results(results, output_file)

        elif choice == 2:
            address = click.prompt("Enter address")
            radius = click.prompt("Enter search radius (meters)",
                                 type=float, default=ctx.obj['radius'])

            coords = explorer.client.geocode_address(address)
            if coords:
                lat, lon = coords
                click.echo(f"Found coordinates: ({lat}, {lon})")
                results = explorer.explore_location(lat, lon, radius)
                explorer.print_detailed_results(results)

                if click.confirm("\nExport results to file?"):
                    output_file = click.prompt("Enter output file path")
                    explorer.export_results(results, output_file)
            else:
                click.echo("Error: Could not geocode address")

        elif choice == 3:
            explorer.list_layers_info()

        elif choice == 4:
            service_info = explorer.get_service_info()
            click.echo("\nService Information:")
            for key, value in service_info.items():
                if key not in ['layers', 'tables']:
                    click.echo(f"  {key}: {value}")

        elif choice == 5:
            click.echo("Goodbye!")
            break

        else:
            click.echo("Invalid option. Please try again.")


def main():
    """Main entry point"""
    cli(obj={})


if __name__ == '__main__':
    main()
