# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a PDF manipulation utility focused on PDF processing tasks like splitting A3 pages to A4, rotating pages, and joining PDFs. The codebase is built using Python 3 with the `pypdf` library for PDF operations.

## Development Setup

Install dependencies:
```bash
pip install -r requirements.txt
```

## Core Architecture

The main functionality is contained in `pdf_tools.py` which includes:

1. **parse_page_ranges()** - Utility function that parses range strings into page numbers
2. **split_a3_to_a4()** - Splits A3 pages horizontally into A4 pages by cutting in half
3. **rotate_pages()** - Rotates specified pages by given angles (90, 180, 270, -90, -180, -270 degrees)  
4. **join_pdfs()** - Joins multiple PDFs with optional page selection from each source
5. **remove_pages()** - Removes specified pages from a PDF

All functions support flexible page range selection using `List[str]` format:
- Empty/None list means all pages
- `["1"]` - single page 1
- `["1:3", "5"]` - pages 1 through 3, plus page 5
- `["5:"]` - page 5 through end of document
- `[":3"]` - pages 1 through 3 (from start)
- `["-1"]` - last page (negative indexing)
- `["3:-1"]` - pages 3 through last page
- `["-3:-1"]` - last 3 pages (3rd from end to last)
- Range validation ensures page numbers are within valid ranges

## Key Implementation Details

- **Page indexing**: All user-facing APIs use 1-indexed page numbers, but internal `pypdf` operations use 0-indexed
- **Range parsing**: `parse_page_ranges()` utility handles all range string parsing with comprehensive validation
- **Error handling**: Functions validate file existence and page ranges before processing
- **Output naming**: Auto-generates output filenames with suffixes (_split.pdf, _rotated.pdf) when not specified
- **Type hints**: Uses `typing.Optional` and `typing.List` for clean parameter types

## Testing

Do not write tests.

## Common Commands

Run PDF operations via CLI:
```bash
# Split A3 to A4 pages (overwrites input file)
python pdf_tools.py split input.pdf -p 1 3:5 7:

# Rotate pages (overwrites input file)
python pdf_tools.py rotate input.pdf -p 1:3 -a 180

# Join PDFs with page selection
python pdf_tools.py join file1.pdf file2.pdf -o combined.pdf -p "1:3:2,4:"

# Remove pages (overwrites input file)
python pdf_tools.py remove input.pdf -p 2 5:7
```

## Dependencies

- `pypdf==5.9.0` - Core PDF manipulation library
- Standard library: `sys`, `argparse`, `pathlib`, `typing`