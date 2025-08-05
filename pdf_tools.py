#!/usr/bin/env python3
"""
PDF A3 to A4 page splitter utility.
Splits A3 pages horizontally into two A4 pages.
"""

import sys
import argparse
from typing import List, Optional
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def parse_page_ranges(ranges: List[str], total_pages: int) -> List[int]:
    """
    Parse page range strings into a list of page numbers.

    Args:
        ranges (List[str]): List of range strings like ["1", "3:7", "5:", ":3", "-2", "3:-1"]
        total_pages (int): Total number of pages in the document

    Returns:
        List[int]: Sorted list of unique page numbers (1-indexed)

    Range formats:
        - "5": Single page 5
        - "3:7": Pages 3 through 7 inclusive
        - "5:": Pages 5 through end
        - ":3": Pages 1 through 3
        - "-2": Page 2 from end (negative indexing)
        - "3:-1": Pages 3 through last page
        - "-3:-1": Pages 3rd from end through last page
    """
    if not ranges:
        return list(range(1, total_pages + 1))

    def resolve_page_number(page_str: str) -> int:
        """Convert page string to positive page number, handling negative indexing."""
        page = int(page_str)
        if page < 0:
            # Negative indexing: -1 is last page, -2 is second to last, etc.
            return total_pages + page + 1
        return page

    pages = set()

    for range_str in ranges:
        range_str = range_str.strip()

        # Check if it's a range (contains :)
        if ":" in range_str:
            if range_str.startswith(":"):
                # ":3" means pages 1 through 3
                start = 1
                end = resolve_page_number(range_str[1:])
            elif range_str.endswith(":"):
                # "5:" means pages 5 through end
                start = resolve_page_number(range_str[:-1])
                end = total_pages
            else:
                # "3:7" or "3:-1" format
                start_str, end_str = range_str.split(":", 1)
                start = resolve_page_number(start_str)
                end = resolve_page_number(end_str)

            # Validate range
            if start < 1 or end > total_pages:
                raise ValueError(
                    f"Range {range_str} resolves to {start}:{end}, out of bounds (1-{total_pages})"
                )
            if start > end:
                raise ValueError(
                    f"Range {range_str} resolves to {start}:{end}, start > end"
                )

            pages.update(range(start, end + 1))
        else:
            # Single page (including negative pages like "-2")
            page = resolve_page_number(range_str)
            if 1 <= page <= total_pages:
                pages.add(page)
            else:
                raise ValueError(
                    f"Page {range_str} resolves to {page}, out of range (1-{total_pages})"
                )

    return sorted(list(pages))


def split_a3_to_a4(
    input_path: str,
    output_path: Optional[str] = None,
    pages: Optional[List[str]] = None,
):
    """
    Split A3 pages into A4 pages by cutting each page in half horizontally.

    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file (optional)
        pages (List[str]): Page ranges to split (empty/None means all pages)
    """
    input_file = Path(input_path)

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if output_path is None:
        output_path = input_path

    reader = PdfReader(input_path)
    writer = PdfWriter()

    total_pages = len(reader.pages)
    pages_to_split = parse_page_ranges(pages or [], total_pages)

    for page_num, page in enumerate(reader.pages, 1):
        if page_num in pages_to_split:
            # Get page dimensions
            page_width = float(page.mediabox.width)
            page_height = float(page.mediabox.height)

            # Create left half (top half when A3 is in portrait)
            left_page = reader.pages[page_num - 1]
            left_page.mediabox.upper_right = (page_width, page_height / 2)
            left_page.mediabox.lower_left = (0, 0)
            writer.add_page(left_page)

            # Create right half (bottom half when A3 is in portrait)
            right_page = reader.pages[page_num - 1]
            right_page.mediabox.upper_right = (page_width, page_height)
            right_page.mediabox.lower_left = (0, page_height / 2)
            writer.add_page(right_page)
        else:
            # Add page as-is without splitting
            writer.add_page(page)

    with open(output_path, "wb") as output_file:
        writer.write(output_file)

    print(f"Split {len(pages_to_split)} pages from {len(reader.pages)} total pages")
    print(f"Output saved to: {output_path}")


def rotate_pages(
    input_path: str,
    output_path: Optional[str] = None,
    pages: Optional[List[str]] = None,
    angle: int = 90,
):
    """
    Rotate specified pages in a PDF by the given angle.

    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file (optional)
        pages (List[str]): Page ranges to rotate (empty/None means all pages)
        angle (int): Rotation angle in degrees (90, 180, 270, or -90, -180, -270)
    """
    input_file = Path(input_path)

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if output_path is None:
        output_path = input_path

    if angle not in [90, 180, 270, -90, -180, -270]:
        raise ValueError("Angle must be 90, 180, 270, -90, -180, or -270 degrees")

    reader = PdfReader(input_path)
    writer = PdfWriter()

    total_pages = len(reader.pages)
    pages_to_rotate = set(parse_page_ranges(pages or [], total_pages))

    for i, page in enumerate(reader.pages, 1):
        if i in pages_to_rotate:
            page.rotate(angle)
        writer.add_page(page)

    with open(output_path, "wb") as output_file:
        writer.write(output_file)

    print(f"Rotated {len(pages_to_rotate)} pages by {angle} degrees")
    print(f"Output saved to: {output_path}")


def join_pdfs(
    pdf_paths: List[str], output_path: str, pages_spec: Optional[List[List[str]]] = None
):
    """
    Join multiple PDFs together, optionally selecting specific pages from each.

    Args:
        pdf_paths (List[str]): List of PDF file paths to join
        output_path (str): Path to output PDF file
        pages_spec (List[List[str]]): Page range specifications for each PDF.
                   If None, all pages from all PDFs are included.
                   Each element is a list of range strings for that PDF.
    """
    if not pdf_paths:
        raise ValueError("At least one PDF path must be provided")

    for pdf_path in pdf_paths:
        if not Path(pdf_path).exists():
            raise FileNotFoundError(f"Input file not found: {pdf_path}")

    writer = PdfWriter()
    total_pages_added = 0

    if pages_spec is None:
        pages_spec = [[] for _ in pdf_paths]
    elif len(pages_spec) != len(pdf_paths):
        raise ValueError("pages_spec must have the same length as pdf_paths")

    for pdf_path, page_ranges in zip(pdf_paths, pages_spec):
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)

        pages_to_add = parse_page_ranges(page_ranges, total_pages)

        for page_num in pages_to_add:
            writer.add_page(reader.pages[page_num - 1])
            total_pages_added += 1

    with open(output_path, "wb") as output_file:
        writer.write(output_file)

    print(f"Joined {len(pdf_paths)} PDFs with {total_pages_added} total pages")
    print(f"Output saved to: {output_path}")


def remove_pages(
    input_path: str,
    output_path: Optional[str] = None,
    pages: Optional[List[str]] = None,
):
    """
    Remove specified pages from a PDF.

    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file (optional)
        pages (List[str]): Page ranges to remove (empty/None means no pages removed)
    """
    input_file = Path(input_path)

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if output_path is None:
        output_path = input_path

    reader = PdfReader(input_path)
    writer = PdfWriter()

    total_pages = len(reader.pages)

    if not pages:
        # No pages to remove - copy all pages
        pages_to_remove = set()
    else:
        pages_to_remove = set(parse_page_ranges(pages, total_pages))

    pages_kept = 0
    for i, page in enumerate(reader.pages, 1):
        if i not in pages_to_remove:
            writer.add_page(page)
            pages_kept += 1

    with open(output_path, "wb") as output_file:
        writer.write(output_file)

    print(f"Removed {len(pages_to_remove)} pages, kept {pages_kept} pages")
    print(f"Output saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="PDF manipulation utility")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Split command
    split_parser = subparsers.add_parser("split", help="Split A3 pages into A4 pages")
    split_parser.add_argument("input", help="Input PDF file path")
    split_parser.add_argument(
        "-o", "--output", help="Output PDF file path (default: overwrite input file)"
    )
    split_parser.add_argument(
        "-p", "--pages", nargs="*", help="Page ranges to split (e.g., 1 3-5 7-)"
    )

    # Rotate command
    rotate_parser = subparsers.add_parser("rotate", help="Rotate pages in PDF")
    rotate_parser.add_argument("input", help="Input PDF file path")
    rotate_parser.add_argument(
        "-o", "--output", help="Output PDF file path (default: overwrite input file)"
    )
    rotate_parser.add_argument(
        "-p", "--pages", nargs="*", help="Page ranges to rotate (e.g., 1 3-5 7-)"
    )
    rotate_parser.add_argument(
        "-a",
        "--angle",
        type=int,
        default=90,
        choices=[90, 180, 270, -90, -180, -270],
        help="Rotation angle in degrees (default: 90)",
    )

    # Join command
    join_parser = subparsers.add_parser("join", help="Join multiple PDFs")
    join_parser.add_argument("inputs", nargs="+", help="Input PDF file paths")
    join_parser.add_argument(
        "-o", "--output", required=True, help="Output PDF file path"
    )
    join_parser.add_argument(
        "-p",
        "--pages",
        nargs="*",
        help="Page ranges for each PDF (format: pdf1_ranges:pdf2_ranges, e.g., 1-3,5:2,4-)",
    )

    # Remove command
    remove_parser = subparsers.add_parser("remove", help="Remove pages from PDF")
    remove_parser.add_argument("input", help="Input PDF file path")
    remove_parser.add_argument(
        "-o", "--output", help="Output PDF file path (default: overwrite input file)"
    )
    remove_parser.add_argument(
        "-p", "--pages", nargs="*", help="Page ranges to remove (e.g., 1 3-5 7-)"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "split":
            split_a3_to_a4(args.input, args.output, args.pages)
        elif args.command == "rotate":
            rotate_pages(args.input, args.output, args.pages, args.angle)
        elif args.command == "join":
            pages_spec = None
            if args.pages:
                # Parse pages specification: "1-3,5:2,4-" -> [["1-3", "5"], ["2", "4-"]]
                pages_spec = []
                for pdf_pages in args.pages:
                    if ":" in pdf_pages:
                        # Split by colons for multiple PDFs
                        pdf_ranges = pdf_pages.split(":")
                        for pdf_range in pdf_ranges:
                            if pdf_range:
                                pages_spec.append(pdf_range.split(","))
                            else:
                                pages_spec.append([])
                    else:
                        # Single PDF pages specification
                        pages_spec.append(pdf_pages.split(","))

                # Ensure we have the right number of page specs
                while len(pages_spec) < len(args.inputs):
                    pages_spec.append([])
                pages_spec = pages_spec[: len(args.inputs)]

            join_pdfs(args.inputs, args.output, pages_spec)
        elif args.command == "remove":
            remove_pages(args.input, args.output, args.pages)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
