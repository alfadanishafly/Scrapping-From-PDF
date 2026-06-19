"""
Main scraper module for processing PDF documents.

This module provides the main entry point for scraping ESG and financial
data from PDF documents at scale.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
from tqdm import tqdm

from .pdf_extractor import get_all_pdf_files, search_keywords_in_pdf
from .text_processor import clean_text


class PDFScraper:
    """
    Main class for scraping keywords from PDF documents.
    
    This class handles batch processing of PDF files, tracking progress,
    and saving results incrementally to avoid data loss.
    """
    
    def __init__(
        self,
        keywords: Dict[str, str],
        input_path: str,
        output_path: str,
        output_filename: str = "results.xlsx"
    ):
        """
        Initialize the PDF Scraper.
        
        Args:
            keywords: Dictionary mapping keywords to their categories
            input_path: Path to folder containing PDF files
            output_path: Path to folder where results will be saved
            output_filename: Name of the output Excel file
        """
        self.keywords = keywords
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.output_filename = output_filename
        
        # Ensure output directory exists
        self.output_path.mkdir(parents=True, exist_ok=True)
        
    def process_files(
        self,
        years: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        incremental_save: bool = True
    ) -> pd.DataFrame:
        """
        Process all PDF files in the input directory.
        
        Args:
            years: List of year folders to process (if None, process all)
            categories: List of category subfolders to process (e.g., 'Annual Report')
            incremental_save: Whether to save results after each file
            
        Returns:
            DataFrame containing all extracted results
        """
        if not years:
            years = [d.name for d in self.input_path.iterdir() if d.is_dir()]
        
        all_results = pd.DataFrame()
        
        for year in tqdm(years, desc="Processing years"):
            year_path = self.input_path / year
            
            if not categories:
                # Process all subdirectories
                categories_to_process = [
                    d.name for d in year_path.iterdir() if d.is_dir()
                ]
            else:
                categories_to_process = categories
            
            for category in tqdm(categories_to_process, desc=f"Year {year}", leave=False):
                category_path = year_path / category
                
                if not category_path.exists():
                    continue
                
                # Get output path for this category
                category_output = self.output_path / f"[O] {year}"
                category_output.mkdir(parents=True, exist_ok=True)
                
                excel_path = category_output / f"{self.output_filename}_{category}.xlsx"
                
                # Load existing results if file exists
                if excel_path.exists() and incremental_save:
                    df_existing = pd.read_excel(excel_path)
                    processed_files = set(df_existing["File Path"].unique())
                else:
                    df_existing = pd.DataFrame(columns=[
                        "Ticker", "Year", "File Path", "Keyword", "Group", "Page", "Content"
                    ])
                    processed_files = set()
                
                # Get all PDF files
                pdf_files = get_all_pdf_files(str(category_path))
                
                # Filter out already processed files
                new_files = [
                    f for f in pdf_files 
                    if f not in processed_files
                ]
                
                # Process new files
                for file_path in tqdm(new_files, desc=f"Category {category}", leave=False):
                    df_existing = search_keywords_in_pdf(
                        file_path=file_path,
                        keywords=self.keywords,
                        df_results=df_existing,
                        year=year
                    )
                    
                    if incremental_save:
                        df_existing.to_excel(excel_path, index=False)
                    
                    print(f"Processed: {os.path.basename(file_path)}")
                
                all_results = pd.concat([all_results, df_existing], ignore_index=True)
        
        return all_results
    
    def process_single_folder(
        self,
        folder_path: str,
        year: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Process all PDF files in a single folder.
        
        Args:
            folder_path: Path to folder containing PDF files
            year: Year to associate with all files
            
        Returns:
            DataFrame containing extracted results
        """
        folder = Path(folder_path)
        pdf_files = get_all_pdf_files(str(folder))
        
        df_results = pd.DataFrame(columns=[
            "Ticker", "Year", "File Path", "Keyword", "Group", "Page", "Content"
        ])
        
        for file_path in tqdm(pdf_files, desc="Processing files"):
            df_results = search_keywords_in_pdf(
                file_path=file_path,
                keywords=self.keywords,
                df_results=df_results,
                year=year
            )
            print(f"Processed: {os.path.basename(file_path)}")
        
        # Save results
        output_file = self.output_path / self.output_filename
        df_results.to_excel(output_file, index=False)
        print(f"Results saved to: {output_file}")
        
        return df_results


def scrape_biodiversity(
    input_path: str,
    output_path: str,
    years: List[str]
) -> pd.DataFrame:
    """
    Convenience function for biodiversity keyword scraping.
    
    Args:
        input_path: Path to input folder
        output_path: Path to output folder
        years: List of years to process
        
    Returns:
        DataFrame with biodiversity-related extractions
    """
    from config.keywords import BIODIVERSITY_KEYWORDS
    
    scraper = PDFScraper(
        keywords=BIODIVERSITY_KEYWORDS,
        input_path=input_path,
        output_path=output_path,
        output_filename="Biodiversity"
    )
    
    return scraper.process_files(years=years)


def scrape_gri_disclosures(
    input_path: str,
    output_path: str,
    years: List[str],
    categories: List[str]
) -> pd.DataFrame:
    """
    Convenience function for GRI disclosure scraping.
    
    Args:
        input_path: Path to input folder
        output_path: Path to output folder
        years: List of years to process
        categories: List of document categories
        
    Returns:
        DataFrame with GRI disclosure extractions
    """
    from config.keywords import GRI_CODES
    
    scraper = PDFScraper(
        keywords=GRI_CODES,
        input_path=input_path,
        output_path=output_path,
        output_filename="GRI_Disclosures"
    )
    
    return scraper.process_files(years=years, categories=categories)


def scrape_framework_keywords(
    input_path: str,
    output_path: str,
    years: List[str]
) -> pd.DataFrame:
    """
    Convenience function for sustainability framework keyword scraping.
    
    Args:
        input_path: Path to input folder
        output_path: Path to output folder
        years: List of years to process
        
    Returns:
        DataFrame with framework keyword extractions
    """
    from config.keywords import FRAMEWORK_KEYWORDS
    
    scraper = PDFScraper(
        keywords=FRAMEWORK_KEYWORDS,
        input_path=input_path,
        output_path=output_path,
        output_filename="Framework_Keywords"
    )
    
    return scraper.process_files(years=years)
