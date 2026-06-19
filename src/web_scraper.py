"""
Web scraping utilities for OJK and other financial data sources.

This module provides functions for scraping web pages,
handling Google searches, and extracting links from regulatory websites.
"""

import re
import time
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


def is_valid_url(url: str) -> bool:
    """
    Check if a string is a valid URL.
    
    Args:
        url: String to validate
        
    Returns:
        True if valid URL, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    return url.startswith(('http://', 'https://'))


def is_excluded_link(link: str, patterns: Optional[List[str]] = None) -> bool:
    """
    Check if a link should be excluded based on patterns.
    
    Args:
        link: URL to check
        patterns: List of regex patterns to exclude (default: ['/Documents/Pages/'])
        
    Returns:
        True if link should be excluded, False otherwise
    """
    if patterns is None:
        patterns = [r"/Documents/Pages/"]
    
    for pattern in patterns:
        if re.search(pattern, link):
            return True
    return False


def filter_ojk_links(
    df: pd.DataFrame,
    column_name: str = "OJK_Links",
    exclude_patterns: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Filter OJK links from a DataFrame, removing invalid or excluded URLs.
    
    Args:
        df: DataFrame containing OJK links
        column_name: Name of the column containing links
        exclude_patterns: List of patterns to exclude
        
    Returns:
        DataFrame with filtered valid links
    """
    def should_keep(link):
        if pd.isna(link):
            return False
        if not is_valid_url(link):
            return False
        if is_excluded_link(link, exclude_patterns):
            return False
        return True
    
    # Create a mask for valid links
    mask = df[column_name].apply(should_keep)
    
    return df[mask].copy()


def search_with_scraper_api(
    search_term: str,
    api_key: str,
    target_domain: str = "ojk.go.id",
    max_retries: int = 3
) -> Optional[str]:
    """
    Perform Google search using ScraperAPI and find links from a specific domain.
    
    Args:
        search_term: Search query string
        api_key: ScraperAPI key
        target_domain: Domain to filter results (e.g., 'ojk.go.id')
        max_retries: Maximum number of retry attempts
        
    Returns:
        First matching URL from target domain, or None if not found
    """
    params = {
        "api_key": api_key,
        "url": f"https://www.google.com/search?q={search_term}"
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get("http://api.scraperapi.com", params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                if target_domain in href:
                    # Clean the URL if it's a Google redirect
                    if href.startswith('/url?q='):
                        href = href.split('&')[0].replace('/url?q=', '')
                    
                    if is_valid_url(href):
                        return href
            
            # Sleep between requests to avoid rate limiting
            time.sleep(2)
            
        except requests.RequestException as e:
            if attempt == max_retries - 1:
                print(f"Error searching for '{search_term}': {e}")
                return None
            time.sleep(5)  # Wait longer before retry
    
    return None


def scrape_ojk_links_batch(
    companies_df: pd.DataFrame,
    search_term_column: str = "Search_Terms",
    api_key: str = "",
    output_file: str = "OJK_Links_Results.xlsx",
    save_interval: int = 50
) -> pd.DataFrame:
    """
    Scrape OJK links for a batch of companies.
    
    Args:
        companies_df: DataFrame with company information and search terms
        search_term_column: Column name containing search terms
        api_key: ScraperAPI key
        output_file: Path to save interim/final results
        save_interval: Save results every N companies
        
    Returns:
        DataFrame with added OJK_Links column
    """
    results = []
    
    for idx, row in tqdm(companies_df.iterrows(), total=len(companies_df), desc="Scraping OJK Links"):
        search_term = row[search_term_column]
        ojk_link = search_with_scraper_api(search_term, api_key)
        
        result_row = row.to_dict()
        result_row['OJK_Links'] = ojk_link
        results.append(result_row)
        
        # Save interim results
        if (idx + 1) % save_interval == 0:
            interim_df = pd.DataFrame(results)
            interim_df.to_excel(output_file.replace('.xlsx', f'_{idx+1}.xlsx'), index=False)
            print(f"Saved interim results at {idx+1}/{len(companies_df)}")
        
        # Small delay to be respectful to the API
        time.sleep(0.5)
    
    final_df = pd.DataFrame(results)
    final_df.to_excel(output_file, index=False)
    print(f"Scraping completed. Results saved to {output_file}")
    
    return final_df


def extract_content_from_ojk_page(url: str) -> Dict[str, str]:
    """
    Extract content from an OJK page.
    
    Args:
        url: URL of the OJK page
        
    Returns:
        Dictionary with extracted content (title, date, body, etc.)
    """
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract title
        title_tag = soup.find('h1') or soup.find('title')
        title = title_tag.get_text(strip=True) if title_tag else ""
        
        # Extract main content (adjust selectors based on actual OJK site structure)
        content_div = soup.find('div', class_='article-content') or soup.find('main')
        content = content_div.get_text(strip=True) if content_div else ""
        
        return {
            'url': url,
            'title': title,
            'content': content,
            'status': 'success'
        }
        
    except Exception as e:
        return {
            'url': url,
            'title': '',
            'content': '',
            'status': f'error: {str(e)}'
        }
