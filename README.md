# Scrapping-From-PDF

This project automates the extraction of structured information from **PDF documents** and **web pages** using Python—designed to efficiently process hundreds to thousands of files or URLs at scale.

Originally developed to collect **ESG (Environmental, Social, Governance) metrics** and **financial report data** from corporate disclosures (e.g., annual reports, sustainability reports, investor presentations), the pipeline handles:
- Text extraction from scanned and native PDFs (via PyPDF2, pdfplumber, and OCR with Tesseract when needed)  
- Web scraping of publicly available reports and data tables (using BeautifulSoup and Selenium for dynamic content)  
- Targeted parsing of key sections (e.g., emissions data, governance policies, financial figures) using rule-based and NLP-assisted methods  
- Output in structured formats (CSV, JSON, or database-ready tables) for downstream analysis  

The modular design allows easy adaptation to new document layouts or sources. Aimed at reducing manual effort in large-scale data collection, this tool supports reproducible, transparent, and scalable ESG and financial intelligence gathering.


# PDF Scraper - Refactored

A modular Python package for extracting ESG (Environmental, Social, Governance) metrics and financial data from PDF documents and web sources at scale.

## Overview

This project automates the extraction of structured information from **PDF documents** and **web pages**—designed to efficiently process hundreds to thousands of files or URLs at scale.

Originally developed to collect ESG metrics and financial report data from corporate disclosures (e.g., annual reports, sustainability reports, investor presentations), the pipeline handles:

- Text extraction from PDFs (via PyMuPDF/fitz and pdfplumber)
- Keyword-based content extraction with configurable dictionaries
- Web scraping of regulatory websites (e.g., OJK - Indonesian Financial Services Authority)
- Output in structured formats (Excel/CSV) for downstream analysis

## Project Structure

```
/workspace
├── config/
│   └── keywords.py          # Keyword configurations (GRI, Biodiversity, Framework)
├── src/
│   ├── __init__.py          # Package initialization
│   ├── text_processor.py    # Text cleaning utilities
│   ├── pdf_extractor.py     # PDF text extraction functions
│   ├── scraper.py           # Main scraper class and convenience functions
│   ├── web_scraper.py       # Web scraping utilities for OJK links
│   └── main.py              # Command-line entry point
├── tests/
│   └── test_scraper.py      # Unit tests
├── notebooks/               # Original Jupyter notebooks (preserved)
│   ├── Biodiversity.ipynb
│   ├── Green Bond.ipynb
│   ├── SCRAP 4.ipynb
│   ├── SCRAP 16.1.ipynb
│   ├── SCRAP 16.2.ipynb
│   └── scrap ojk.ipynb
├── example data/            # Sample PDF files
├── result/                  # Output results
└── README.md                # This file
```

## Installation

### Prerequisites

- Python 3.8+
- pip

### Install Dependencies

```bash
pip install pandas openpyxl pyyaml fitz pymupdf pdfplumber beautifulsoup4 requests tqdm pytest
```

Or using requirements.txt (if created):

```bash
pip install -r requirements.txt
```

## Usage

### As a Python Package

```python
from src.scraper import PDFScraper, scrape_biodiversity, scrape_gri_disclosures
from config.keywords import GRI_CODES, BIODIVERSITY_KEYWORDS, FRAMEWORK_KEYWORDS

# Example 1: Using the PDFScraper class
scraper = PDFScraper(
    keywords=GRI_CODES,
    input_path='./data',
    output_path='./output',
    output_filename='GRI_Results.xlsx'
)

results = scraper.process_files(
    years=['2021', '2022'],
    categories=['Annual Report', 'Sustainability Report']
)

# Example 2: Using convenience functions
biodiversity_results = scrape_biodiversity(
    input_path='./data',
    output_path='./output',
    years=['2022']
)

# Example 3: Process a single folder
from src.pdf_extractor import get_all_pdf_files, search_keywords_in_pdf
import pandas as pd

pdf_files = get_all_pdf_files('./my_pdfs')
df_results = pd.DataFrame(columns=["Ticker", "Year", "File Path", "Keyword", "Group", "Page", "Content"])

for file_path in pdf_files:
    df_results = search_keywords_in_pdf(
        file_path=file_path,
        keywords=FRAMEWORK_KEYWORDS,
        df_results=df_results,
        year='2022'
    )
```

### Command-Line Interface

```bash
# Run biodiversity extraction
python -m src.main --type biodiversity --input ./data --output ./output --years 2021 2022

# Run GRI disclosure extraction
python -m src.main --type gri --input ./data --output ./output \
    --years 2021 2022 \
    --categories "Annual Report" "Sustainability Report"

# Run framework keyword extraction
python -m src.main --type framework --input ./data --output ./output --years 2022
```

### Web Scraping (OJK Links)

```python
from src.web_scraper import scrape_ojk_links_batch, filter_ojk_links
import pandas as pd

# Load company list
companies = pd.read_excel('List_Perusahaan_With_Search_Terms.xlsx')

# Scrape OJK links
results = scrape_ojk_links_batch(
    companies_df=companies,
    search_term_column='Search_Terms',
    api_key='your_scraperapi_key',
    output_file='OJK_Links_Results.xlsx',
    save_interval=50
)

# Filter valid links
valid_results = filter_ojk_links(results, column_name='OJK_Links')
```

## Configuration

### Keyword Dictionaries

Keywords are organized in `config/keywords.py`:

- **GRI_CODES**: Global Reporting Initiative disclosure codes (G4-1 through G4-PR9)
- **BIODIVERSITY_KEYWORDS**: Biodiversity-related codes (304-1 through 304-4)
- **FRAMEWORK_KEYWORDS**: Sustainability framework terms (GRI, SASB, TCFD, etc.)

You can extend these dictionaries or create your own:

```python
CUSTOM_KEYWORDS = {
    'carbon emissions': 'Environmental',
    'board diversity': 'Governance',
    'employee training': 'Social'
}
```

## Key Features

### Modular Architecture
- Separate modules for text processing, PDF extraction, and web scraping
- Easy to extend with new extractors or keyword sets
- Clean API with type hints and docstrings

### Incremental Processing
- Saves results after each file to avoid data loss
- Tracks already-processed files to support resuming

### Multiple PDF Extractors
- **PyMuPDF (fitz)**: Fast, modern PDF library
- **pdfplumber**: Alternative with better table extraction

### Error Handling
- Graceful handling of corrupted PDFs
- Detailed error logging
- Continues processing even if individual files fail

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

## Migration from Notebooks

The original Jupyter notebooks have been preserved in the `notebooks/` directory. The refactored code:

1. **Extracts common functionality** into reusable modules
2. **Removes hardcoded paths** (now uses configurable input/output)
3. **Adds type hints and documentation** for better maintainability
4. **Provides both programmatic and CLI interfaces**
5. **Includes unit tests** for critical functions

To migrate your workflow:

```python
# Old notebook code:
import glob, re, pandas as pd, fitz, ...
KEYWORDS_GROUPS = {...}
def remove_illegal_characters(text): ...
# ... (200+ lines in one cell)

# New modular approach:
from src.scraper import scrape_biodiversity
results = scrape_biodiversity('./data', './output', ['2022'])
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

[Alfa Dani]

## Contact

[alfadanishafly@gmail.com]
    
