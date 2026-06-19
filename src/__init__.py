"""
PDF Scraper Package

A modular package for extracting ESG and financial data from PDF documents
and web sources at scale.
"""

from .text_processor import (
    remove_illegal_characters,
    clean_text,
    normalize_whitespace
)

from .pdf_extractor import (
    get_all_pdf_files,
    search_keywords_in_pdf,
    search_keywords_in_pdf_plumber
)

from .scraper import (
    PDFScraper,
    scrape_biodiversity,
    scrape_gri_disclosures,
    scrape_framework_keywords
)

from .web_scraper import (
    is_valid_url,
    filter_ojk_links,
    search_with_scraper_api,
    scrape_ojk_links_batch,
    extract_content_from_ojk_page
)

__version__ = '1.0.0'
__author__ = 'ESG Data Team'
__all__ = [
    # Text processing
    'remove_illegal_characters',
    'clean_text',
    'normalize_whitespace',
    
    # PDF extraction
    'get_all_pdf_files',
    'search_keywords_in_pdf',
    'search_keywords_in_pdf_plumber',
    
    # Main scraper
    'PDFScraper',
    'scrape_biodiversity',
    'scrape_gri_disclosures',
    'scrape_framework_keywords',
    
    # Web scraping
    'is_valid_url',
    'filter_ojk_links',
    'search_with_scraper_api',
    'scrape_ojk_links_batch',
    'extract_content_from_ojk_page',
]
