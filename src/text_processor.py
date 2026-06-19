"""
Text processing utilities for PDF content extraction.

This module provides functions for cleaning and processing
text extracted from PDF documents.
"""

import re
import string


def remove_illegal_characters(text: str) -> str:
    """
    Remove non-printable and illegal characters from text.
    
    Args:
        text: Raw text string that may contain illegal characters
        
    Returns:
        Cleaned text string with only printable characters
    """
    if not text:
        return text
    
    # Keep only printable ASCII characters
    printable = set(string.printable)
    text = "".join(filter(lambda x: x in printable, text))
    
    # Remove specific control characters
    illegal_chars = r"[\000-\010]|[\013-\014]|[\016-\037]"
    text = re.sub(illegal_chars, "", text)
    
    return text


def clean_text(text: str) -> str:
    """
    Comprehensive text cleaning function.
    
    Args:
        text: Raw text string
        
    Returns:
        Cleaned and normalized text
    """
    if not text:
        return text
    
    # Remove illegal characters first
    text = remove_illegal_characters(text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace from lines
    lines = text.split('\n')
    lines = [line.strip() for line in lines]
    text = '\n'.join(lines)
    
    return text


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text (multiple spaces to single space).
    
    Args:
        text: Text string with potentially irregular whitespace
        
    Returns:
        Text with normalized whitespace
    """
    if not text:
        return text
    
    return re.sub(r'\s+', ' ', text).strip()
