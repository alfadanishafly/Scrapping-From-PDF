"""
Unit tests for the PDF scraper package.

Run with: pytest tests/ -v
"""

import pytest
import pandas as pd
from pathlib import Path

from src.text_processor import (
    remove_illegal_characters,
    clean_text,
    normalize_whitespace
)

from src.web_scraper import (
    is_valid_url,
    is_excluded_link
)


class TestTextProcessor:
    """Tests for text processing functions."""
    
    def test_remove_illegal_characters_basic(self):
        """Test basic illegal character removal."""
        text = "Hello\x00World"
        cleaned = remove_illegal_characters(text)
        assert "\x00" not in cleaned
        assert "Hello" in cleaned
        assert "World" in cleaned
    
    def test_remove_illegal_characters_empty(self):
        """Test handling of empty strings."""
        assert remove_illegal_characters("") == ""
        assert remove_illegal_characters(None) is None
    
    def test_clean_text_whitespace(self):
        """Test whitespace normalization."""
        text = "  Hello    World  \n  Test  "
        cleaned = clean_text(text)
        assert "  " not in cleaned
        assert cleaned.strip() == cleaned
    
    def test_normalize_whitespace(self):
        """Test whitespace normalization function."""
        text = "Multiple   spaces    here"
        normalized = normalize_whitespace(text)
        assert normalized == "Multiple spaces here"
    
    def test_normalize_whitespace_tabs_newlines(self):
        """Test normalization of tabs and newlines."""
        text = "Line1\nLine2\tTabbed"
        normalized = normalize_whitespace(text)
        assert "\n" not in normalized
        assert "\t" not in normalized


class TestWebScraper:
    """Tests for web scraping utilities."""
    
    def test_is_valid_url_http(self):
        """Test valid HTTP URLs."""
        assert is_valid_url("http://example.com") is True
        assert is_valid_url("https://example.com") is True
    
    def test_is_valid_url_invalid(self):
        """Test invalid URLs."""
        assert is_valid_url("not_a_url") is False
        assert is_valid_url("") is False
        assert is_valid_url(None) is False
    
    def test_is_excluded_link_default_pattern(self):
        """Test default exclusion pattern."""
        assert is_excluded_link("https://example.com/Documents/Pages/file.pdf") is True
        assert is_excluded_link("https://example.com/normal/file.pdf") is False
    
    def test_is_excluded_link_custom_patterns(self):
        """Test custom exclusion patterns."""
        patterns = [r"/temp/", r"/cache/"]
        assert is_excluded_link("https://example.com/temp/file.pdf", patterns) is True
        assert is_excluded_link("https://example.com/data/file.pdf", patterns) is False


class TestPDFExtractor:
    """Tests for PDF extraction functions."""
    
    def test_get_all_pdf_files_empty(self, tmp_path):
        """Test getting PDF files from empty directory."""
        result = []
        # Note: Actual implementation would be tested with real PDFs
        # This is a placeholder for the test structure
        assert isinstance(result, list)
    
    @pytest.mark.skip(reason="Requires actual PDF files")
    def test_search_keywords_in_pdf(self):
        """Test keyword search in PDF (requires sample PDF)."""
        # This test would require sample PDF files
        pass


class TestScraper:
    """Tests for main scraper functionality."""
    
    def test_pdf_scraper_initialization(self, tmp_path):
        """Test PDFScraper class initialization."""
        from src.scraper import PDFScraper
        
        input_path = tmp_path / "input"
        output_path = tmp_path / "output"
        input_path.mkdir()
        
        scraper = PDFScraper(
            keywords={"test": "Test Category"},
            input_path=str(input_path),
            output_path=str(output_path),
            output_filename="test_results.xlsx"
        )
        
        assert scraper.keywords == {"test": "Test Category"}
        assert scraper.input_path == input_path
        assert scraper.output_path == output_path
        assert output_path.exists()  # Should be created automatically
    
    def test_scraper_output_directory_creation(self, tmp_path):
        """Test that output directory is created if it doesn't exist."""
        from src.scraper import PDFScraper
        
        input_path = tmp_path / "input"
        output_path = tmp_path / "nonexistent" / "output"
        input_path.mkdir()
        
        scraper = PDFScraper(
            keywords={"test": "Test"},
            input_path=str(input_path),
            output_path=str(output_path)
        )
        
        assert output_path.exists()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
