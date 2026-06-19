"""
PDF extraction module using PyMuPDF (fitz).

This module provides functionality to extract text from PDF files
and search for specific keywords within the content.
"""

import os
import re
from typing import Dict, List, Optional
from pathlib import Path

import fitz  # PyMuPDF
import pandas as pd

from .text_processor import remove_illegal_characters


def get_all_pdf_files(folder_path: str) -> List[str]:
    """
    Recursively find all PDF files in a folder.
    
    Args:
        folder_path: Path to the folder to search
        
    Returns:
        List of absolute paths to PDF files
    """
    pdf_files = []
    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(".pdf"):
                pdf_files.append(os.path.join(root, file))
    return pdf_files


def search_keywords_in_pdf(
    file_path: str,
    keywords: Dict[str, str],
    df_results: pd.DataFrame,
    year: Optional[str] = None,
    extractor_type: str = 'fitz'
) -> pd.DataFrame:
    """
    Search for keywords in a PDF file and extract matching content.
    
    Args:
        file_path: Path to the PDF file
        keywords: Dictionary mapping keywords to their categories/groups
        df_results: Existing DataFrame to append results to
        year: Optional year extracted from filename or provided
        extractor_type: Type of PDF extractor to use ('fitz' or 'pdfplumber')
        
    Returns:
        Updated DataFrame with new results
    """
    file_name = os.path.basename(file_path)
    
    # Extract ticker and year from filename based on naming convention
    parts = file_name.split("_")
    ticker = parts[0] if parts else file_name
    if not year and len(parts) > 1:
        year = parts[1] if len(parts) > 2 else None
    
    found = False
    
    try:
        doc = fitz.open(file_path)
        
        for page_num, page in enumerate(doc):
            text = page.get_text()
            text = remove_illegal_characters(text)
            
            for keyword, group in keywords.items():
                # Search for keyword with word boundary
                pattern = r'\b' + re.escape(keyword) + r'\b[\s.,;:!?)]*'
                if re.search(pattern, text, re.IGNORECASE):
                    found = True
                    new_row = pd.DataFrame({
                        "Ticker": [ticker],
                        "Year": [year],
                        "File Path": [file_path],
                        "Keyword": [keyword],
                        "Group": [group],
                        "Page": [page_num + 1],
                        "Content": [text]
                    })
                    df_results = pd.concat([df_results, new_row], ignore_index=True)
        
        if not found:
            # Add a row indicating no keywords were found
            new_row = pd.DataFrame({
                "Ticker": [ticker],
                "Year": [year],
                "File Path": [file_path],
                "Keyword": [None],
                "Group": [None],
                "Page": [None],
                "Content": [None]
            })
            df_results = pd.concat([df_results, new_row], ignore_index=True)
        
        doc.close()
        
    except Exception as e:
        # Handle errors gracefully
        error_row = pd.DataFrame({
            "Ticker": [ticker],
            "Year": [year],
            "File Path": [file_path],
            "Keyword": [None],
            "Group": [None],
            "Page": [None],
            "Content": [f"Error processing PDF: {str(e)}"]
        })
        df_results = pd.concat([df_results, error_row], ignore_index=True)
    
    return df_results


def search_keywords_in_pdf_plumber(
    file_path: str,
    keywords: Dict[str, str],
    df_results: pd.DataFrame,
    year: Optional[str] = None
) -> pd.DataFrame:
    """
    Alternative PDF keyword search using pdfplumber.
    
    Args:
        file_path: Path to the PDF file
        keywords: Dictionary mapping keywords to their categories/groups
        df_results: Existing DataFrame to append results to
        year: Optional year extracted from filename or provided
        
    Returns:
        Updated DataFrame with new results
    """
    import pdfplumber
    
    file_name = os.path.basename(file_path)
    found = False
    
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text:
                    text = remove_illegal_characters(text)
                    
                    for keyword, group in keywords.items():
                        if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                            found = True
                            new_row = pd.DataFrame({
                                "File Name": [file_name],
                                "Keyword": [keyword],
                                "Page": [page_num],
                                "Group": [group],
                                "Content": [text]
                            })
                            df_results = pd.concat([df_results, new_row], ignore_index=True)
    
    except Exception as e:
        error_row = pd.DataFrame({
            "File Name": [file_name],
            "Error": [f"Error processing PDF: {str(e)}"],
            "Keyword": [""],
            "Page": [""],
            "Group": [""],
            "Content": [""]
        })
        df_results = pd.concat([df_results, error_row], ignore_index=True)
    
    if not found and df_results.empty:
        empty_row = pd.DataFrame({
            "File Name": [file_name],
            "Keyword": [""],
            "Page": [""],
            "Group": [""],
            "Content": [""]
        })
        df_results = pd.concat([df_results, empty_row], ignore_index=True)
    
    return df_results
