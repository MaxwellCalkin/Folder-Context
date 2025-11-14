#!/usr/bin/env python3
"""
Folder Context Generator for LLM Prompts
Generates an ASCII tree visualization and file contents for pasting into LLM prompts.
"""

import os
import sys
from pathlib import Path
from tkinter import Tk, filedialog

# Common directories and files to ignore
IGNORE_PATTERNS = {
    '.git', '.svn', '.hg', 'node_modules', '__pycache__', '.pytest_cache',
    'venv', 'env', '.env', '.vscode', '.idea', 'dist', 'build', '.next',
    'coverage', '.coverage', 'htmlcov', '*.pyc', '.DS_Store', 'Thumbs.db'
}

# Binary file extensions to skip
BINARY_EXTENSIONS = {
    '.exe', '.dll', '.so', '.dylib', '.bin', '.dat', '.pack', '.idx',
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.ico', '.svg', '.webp',
    '.mp3', '.mp4', '.avi', '.mov', '.wav', '.flac',
    '.pdf', '.zip', '.tar', '.gz', '.rar', '.7z',
    '.woff', '.woff2', '.ttf', '.eot', '.otf'
}

def should_ignore(path_name):
    """Check if a file or directory should be ignored."""
    name = os.path.basename(path_name)

    # Check exact matches
    if name in IGNORE_PATTERNS:
        return True

    # Check patterns (simple wildcard matching)
    for pattern in IGNORE_PATTERNS:
        if '*' in pattern:
            if pattern.startswith('*') and name.endswith(pattern[1:]):
                return True

    return False

def is_binary_file(filepath):
    """Check if a file is likely binary based on extension."""
    ext = Path(filepath).suffix.lower()
    return ext in BINARY_EXTENSIONS

def is_text_file(filepath, sample_size=8192):
    """Check if a file is text by reading a sample."""
    try:
        with open(filepath, 'rb') as f:
            sample = f.read(sample_size)
            if not sample:
                return True  # Empty file, treat as text

            # Check for null bytes (strong indicator of binary)
            if b'\x00' in sample:
                return False

            # Check for high ratio of non-text characters
            text_chars = bytearray({7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x100)))
            non_text = sum(1 for byte in sample if byte not in text_chars)

            return non_text / len(sample) < 0.3
    except Exception:
        return False

def generate_tree(directory, prefix="", is_last=True, max_depth=None, current_depth=0):
    """Generate ASCII tree structure of directory."""
    lines = []

    if max_depth is not None and current_depth > max_depth:
        return lines

    try:
        items = sorted(os.listdir(directory))
        items = [item for item in items if not should_ignore(os.path.join(directory, item))]

        for index, item in enumerate(items):
            path = os.path.join(directory, item)
            is_last_item = index == len(items) - 1

            # Create the branch characters
            if is_last:
                connector = "└── " if is_last_item else "├── "
                extension = "    " if is_last_item else "│   "
            else:
                connector = "└── " if is_last_item else "├── "
                extension = "    " if is_last_item else "│   "

            if os.path.isdir(path):
                lines.append(f"{prefix}{connector}{item}/")
                # Recursively add subdirectory
                lines.extend(generate_tree(
                    path,
                    prefix + extension,
                    is_last_item,
                    max_depth,
                    current_depth + 1
                ))
            else:
                lines.append(f"{prefix}{connector}{item}")

    except PermissionError:
        lines.append(f"{prefix}[Permission Denied]")

    return lines

def collect_file_contents(directory):
    """Collect contents of all text files in directory."""
    file_contents = []

    for root, dirs, files in os.walk(directory):
        # Remove ignored directories from traversal
        dirs[:] = [d for d in dirs if not should_ignore(os.path.join(root, d))]

        for file in sorted(files):
            filepath = os.path.join(root, file)

            if should_ignore(filepath):
                continue

            if is_binary_file(filepath):
                continue

            if not is_text_file(filepath):
                continue

            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                # Get relative path for display
                rel_path = os.path.relpath(filepath, directory)

                file_contents.append({
                    'path': rel_path,
                    'content': content
                })

            except Exception as e:
                print(f"Warning: Could not read {filepath}: {e}", file=sys.stderr)

    return file_contents

def format_output(folder_name, tree_lines, file_contents):
    """Format the complete output for LLM prompt."""
    output_parts = []

    output_parts.append("# Folder Structure and Contents\n")
    output_parts.append(f"## Directory: {folder_name}\n")
    output_parts.append("### File Tree:\n")
    output_parts.append("```")
    output_parts.append(folder_name + "/")
    output_parts.extend(tree_lines)
    output_parts.append("```\n")

    output_parts.append("### File Contents:\n")

    for file_info in file_contents:
        output_parts.append(f"\n---\n")
        output_parts.append(f"**File: {file_info['path']}**\n")
        output_parts.append("```")
        output_parts.append(file_info['content'])
        output_parts.append("```\n")

    return "\n".join(output_parts)

def select_folder():
    """Open folder selection dialog."""
    root = Tk()
    root.withdraw()  # Hide the main window
    root.attributes('-topmost', True)  # Bring dialog to front

    folder_path = filedialog.askdirectory(title="Select Folder to Generate Context")
    root.destroy()

    return folder_path

def main():
    """Main execution function."""
    print("Folder Context Generator")
    print("=" * 50)

    # Select folder
    folder_path = select_folder()

    if not folder_path:
        print("No folder selected. Exiting.")
        return

    print(f"\nProcessing folder: {folder_path}")
    folder_name = os.path.basename(folder_path)

    # Generate tree
    print("Generating folder tree...")
    tree_lines = generate_tree(folder_path)

    # Collect file contents
    print("Collecting file contents...")
    file_contents = collect_file_contents(folder_path)
    print(f"Found {len(file_contents)} text files")

    # Format output
    print("Formatting output...")
    output = format_output(folder_name, tree_lines, file_contents)

    # Save to file
    output_filename = f"{folder_name}_context.txt"
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), output_filename)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(output)

    print(f"\n[OK] Output saved to: {output_path}")

    # Try to copy to clipboard
    try:
        import pyperclip
        pyperclip.copy(output)
        print("[OK] Content copied to clipboard!")
    except ImportError:
        print("\nNote: Install 'pyperclip' for automatic clipboard copying:")
        print("  pip install pyperclip")
    except Exception as e:
        print(f"\nNote: Could not copy to clipboard: {e}")

    print("\n" + "=" * 50)
    print("Done! You can now paste the content into your LLM prompt.")
    print("=" * 50)

if __name__ == "__main__":
    main()
