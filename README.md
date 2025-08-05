# PDF Tools

A Python utility for PDF manipulation tasks including page rotation, PDF joining, and A3-to-A4 page splitting.

## Installation

```bash
pip install -r requirements.txt
```

## Features

- **Page Rotation**: Rotate specific pages by 90°, 180°, or 270°
- **PDF Joining**: Combine multiple PDFs with selective page inclusion
- **A3 to A4 Splitting**: Split A3 pages horizontally into A4 pages
- **Flexible Page Selection**: Use range syntax for precise page control

## Usage

### Command Line

The CLI supports four operations: `split`, `rotate`, `join`, and `remove`.

#### Split A3 to A4 Pages

```bash
# Split all pages (overwrites input file)
python pdf_tools.py split input.pdf

# Split specific pages to new file
python pdf_tools.py split input.pdf -o output.pdf -p 1 3:5 7:

# Split single page (overwrites input file)
python pdf_tools.py split input.pdf -p 2

# Split pages 1 through 3 (overwrites input file)
python pdf_tools.py split input.pdf -p :3
```

#### Rotate Pages

```bash
# Rotate all pages 90° clockwise (overwrites input file)
python pdf_tools.py rotate input.pdf

# Rotate specific pages 180° to new file
python pdf_tools.py rotate input.pdf -o rotated.pdf -p 1 3:5 -a 180

# Rotate page 2 by 270° (overwrites input file)
python pdf_tools.py rotate input.pdf -p 2 -a 270
```

#### Join PDFs

```bash
# Join all pages from multiple PDFs
python pdf_tools.py join file1.pdf file2.pdf file3.pdf -o combined.pdf

# Join specific pages from each PDF
python pdf_tools.py join file1.pdf file2.pdf -o combined.pdf -p "1:3,5:2,4:"
# This joins pages 1-3,5 from file1.pdf and pages 2,4- from file2.pdf
```

#### Remove Pages

```bash
# Remove specific pages (overwrites input file)
python pdf_tools.py remove input.pdf -p 2 5:7

# Remove pages 1 through 3 (overwrites input file)
python pdf_tools.py remove input.pdf -p :3

# Remove pages from 5 to end to new file
python pdf_tools.py remove input.pdf -o output.pdf -p 5:

# Remove last 3 pages (overwrites input file)
python pdf_tools.py remove input.pdf -p -3:-1

# Remove second to last page (overwrites input file)
python pdf_tools.py remove input.pdf -p -2
```

### Python API

#### Page Range Syntax

All functions support flexible page range selection:

- Empty/None list: All pages
- `["1"]`: Single page 1
- `["1:3", "5"]`: Pages 1 through 3, plus page 5
- `["5:"]`: Page 5 through end of document
- `[":3"]`: Pages 1 through 3 (from start)
- `["-1"]`: Last page (negative indexing)
- `["-2"]`: Second to last page
- `["3:-1"]`: Pages 3 through last page
- `["-3:-1"]`: Last 3 pages (3rd from end to last)

#### Split A3 to A4 Pages

```python
from pdf_tools import split_a3_to_a4

# Split all pages (overwrites input file)
split_a3_to_a4("input.pdf")

# Split all pages to new file
split_a3_to_a4("input.pdf", "output.pdf")

# Split only pages 1-3 and page 5 (overwrites input file)
split_a3_to_a4("input.pdf", None, ["1:3", "5"])
```

#### Rotate Pages

```python
from pdf_tools import rotate_pages

# Rotate all pages 90° clockwise (overwrites input file)
rotate_pages("input.pdf")

# Rotate pages 1, 3-5, and 7 to end by 180° to new file
rotate_pages("input.pdf", "rotated.pdf", ["1", "3:5", "7:"], 180)

# Rotate page 2 by 270° (overwrites input file)
rotate_pages("input.pdf", None, ["2"], 270)
```

#### Join PDFs

```python
from pdf_tools import join_pdfs

# Join all pages from multiple PDFs
join_pdfs(["file1.pdf", "file2.pdf", "file3.pdf"], "combined.pdf")

# Join specific pages from each PDF
join_pdfs(
    ["file1.pdf", "file2.pdf"], 
    "combined.pdf", 
    [["1:3"], ["2", "4:"]]  # Pages 1-3 from file1, pages 2 and 4-end from file2
)
```

#### Remove Pages

```python
from pdf_tools import remove_pages

# Remove specific pages (overwrites input file)
remove_pages("input.pdf", None, ["2", "5:7"])

# Remove pages 1 through 3 (overwrites input file)
remove_pages("input.pdf", None, [":3"])

# Remove pages from 5 to end to new file
remove_pages("input.pdf", "output.pdf", ["5:"])

# Remove last page and pages 3-5 (overwrites input file)
remove_pages("input.pdf", None, ["-1", "3:5"])

# Remove everything except first and last page (overwrites input file)
remove_pages("input.pdf", None, ["2:-2"])
```

## Function Reference

### `parse_page_ranges(ranges, total_pages)`

Utility function that converts range strings to page numbers.

**Parameters:**
- `ranges` (List[str]): Range specifications
- `total_pages` (int): Total pages in document

**Returns:** List[int] of page numbers (1-indexed)

### `split_a3_to_a4(input_path, output_path=None, pages=None)`

Split A3 pages horizontally into A4 pages.

**Parameters:**
- `input_path` (str): Input PDF file path
- `output_path` (str, optional): Output PDF file path
- `pages` (List[str], optional): Page ranges to split

### `rotate_pages(input_path, output_path=None, pages=None, angle=90)`

Rotate specified pages by given angle.

**Parameters:**
- `input_path` (str): Input PDF file path
- `output_path` (str, optional): Output PDF file path  
- `pages` (List[str], optional): Page ranges to rotate
- `angle` (int): Rotation angle (90, 180, 270, -90, -180, -270)

### `join_pdfs(pdf_paths, output_path, pages_spec=None)`

Join multiple PDFs with optional page selection.

**Parameters:**
- `pdf_paths` (List[str]): List of input PDF file paths
- `output_path` (str): Output PDF file path
- `pages_spec` (List[List[str]], optional): Page ranges for each PDF

### `remove_pages(input_path, output_path=None, pages=None)`

Remove specified pages from a PDF.

**Parameters:**
- `input_path` (str): Input PDF file path
- `output_path` (str, optional): Output PDF file path
- `pages` (List[str], optional): Page ranges to remove

## Dependencies

- Python 3.x
- pypdf==5.9.0