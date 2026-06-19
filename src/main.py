"""
Example usage scripts for the PDF scraper package.

This module provides example main functions demonstrating how to use
the refactored scraper package.
"""

import argparse
from pathlib import Path


def run_biodiversity_scraper(input_path: str, output_path: str, years: list):
    """Run biodiversity keyword extraction."""
    from src.scraper import scrape_biodiversity
    
    print(f"Starting biodiversity scraping...")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Years: {years}")
    
    results = scrape_biodiversity(
        input_path=input_path,
        output_path=output_path,
        years=years
    )
    
    print(f"\nCompleted! Found {len(results)} matches.")
    return results


def run_gri_scraper(input_path: str, output_path: str, years: list, categories: list):
    """Run GRI disclosure extraction."""
    from src.scraper import scrape_gri_disclosures
    
    print(f"Starting GRI disclosure scraping...")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Years: {years}")
    print(f"Categories: {categories}")
    
    results = scrape_gri_disclosures(
        input_path=input_path,
        output_path=output_path,
        years=years,
        categories=categories
    )
    
    print(f"\nCompleted! Found {len(results)} matches.")
    return results


def run_framework_scraper(input_path: str, output_path: str, years: list):
    """Run sustainability framework keyword extraction."""
    from src.scraper import scrape_framework_keywords
    
    print(f"Starting framework keyword scraping...")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Years: {years}")
    
    results = scrape_framework_keywords(
        input_path=input_path,
        output_path=output_path,
        years=years
    )
    
    print(f"\nCompleted! Found {len(results)} matches.")
    return results


def main():
    """Main entry point for command-line usage."""
    parser = argparse.ArgumentParser(
        description='Extract ESG and financial data from PDF documents'
    )
    
    parser.add_argument(
        '--type',
        choices=['biodiversity', 'gri', 'framework'],
        default='biodiversity',
        help='Type of extraction to perform'
    )
    
    parser.add_argument(
        '--input',
        type=str,
        required=True,
        help='Input directory containing PDF files'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='./output',
        help='Output directory for results'
    )
    
    parser.add_argument(
        '--years',
        nargs='+',
        default=None,
        help='Years to process (e.g., 2021 2022)'
    )
    
    parser.add_argument(
        '--categories',
        nargs='+',
        default=None,
        help='Document categories (e.g., "Annual Report" "Sustainability Report")'
    )
    
    args = parser.parse_args()
    
    if args.type == 'biodiversity':
        run_biodiversity_scraper(args.input, args.output, args.years or ['2021', '2022'])
    
    elif args.type == 'gri':
        if not args.categories:
            args.categories = ['Annual Report', 'Integrated Report', 'Sustainability Report']
        run_gri_scraper(args.input, args.output, args.years or ['2021', '2022'], args.categories)
    
    elif args.type == 'framework':
        run_framework_scraper(args.input, args.output, args.years or ['2021', '2022'])


if __name__ == '__main__':
    main()
