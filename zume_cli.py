#!/usr/bin/env python3
"""Zume CLI - Command-line PDF generation from YAML resume

Usage:
    python zume_cli.py resume.yaml                    # Generate PDF (same name)
    python zume_cli.py resume.yaml -o output.pdf      # Specify output file
    python zume_cli.py resume.yaml --preview          # Generate and open preview

Examples:
    python zume_cli.py resume.yaml
    python zume_cli.py my_resume.yaml -o John_Doe_Resume.pdf
"""

import argparse
import os
import sys

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.yaml_handler import YAMLHandler
from utils.pdf_generator import PDFGenerator


def main():
    parser = argparse.ArgumentParser(
        prog='zume',
        description='Zume - Generate professional PDF resumes from YAML files',
        epilog='Author: Zeerak Zubair <zubairzeerak@gmail.com>'
    )
    parser.add_argument('yaml_file', help='Path to YAML resume file')
    parser.add_argument('-o', '--output', help='Output PDF file path')
    parser.add_argument('--preview', action='store_true',
                        help='Open PDF after generation')

    args = parser.parse_args()

    # Check input file
    if not os.path.exists(args.yaml_file):
        print(f"Error: File not found: {args.yaml_file}")
        sys.exit(1)

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        base_name = os.path.splitext(args.yaml_file)[0]
        output_path = f"{base_name}.pdf"

    try:
        # Load YAML
        print(f"Loading: {args.yaml_file}")
        data = YAMLHandler.load(args.yaml_file)

        # Get settings from YAML if present
        settings = None
        if 'settings' in data:
            settings = {
                'colors': data['settings'].get('colors', {}),
                'fonts': data['settings'].get('fonts', {}),
                'layout': data['settings'].get('layout', {}),
            }
            # Convert hex colors to RGB tuples
            if 'colors' in settings:
                for key, value in settings['colors'].items():
                    if isinstance(value, str) and value.startswith('#'):
                        hex_color = value.lstrip('#')
                        settings['colors'][key] = tuple(
                            int(hex_color[i:i+2], 16) for i in (0, 2, 4)
                        )

        # Generate PDF
        print(f"Generating: {output_path}")
        PDFGenerator.generate(data, output_path, settings=settings)
        print(f"Success! PDF saved to: {output_path}")

        # Open preview if requested
        if args.preview:
            print("Opening preview...")
            if sys.platform == 'win32':
                os.startfile(output_path)
            elif sys.platform == 'darwin':
                os.system(f'open "{output_path}"')
            else:
                os.system(f'xdg-open "{output_path}"')

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
