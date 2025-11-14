# Folder Context Generator

A simple tool to generate LLM-ready folder contents with ASCII tree visualization.

## What It Does

1. Opens a folder selection dialog
2. Scans the selected folder
3. Creates an ASCII tree visualization of the folder structure
4. Collects all text file contents
5. Formats everything into a single file ready for LLM prompts
6. Optionally copies to clipboard

## Quick Start

### Requirements

- Python 3.6 or higher (includes tkinter by default)
- Optional: `pyperclip` for automatic clipboard copying

### Installation

1. **Clone or download this repository**

2. **Install optional clipboard support** (recommended):
   ```bash
   pip install pyperclip
   ```

### Usage

#### Easy Way (Windows):
Just double-click `run.bat`

#### Command Line Way:
```bash
python folder_context.py
```

That's it! A folder selection dialog will open. Select your folder and the tool will:
- Generate a formatted output file: `{folder_name}_context.txt`
- Copy the content to your clipboard (if pyperclip is installed)

## Features

- **ASCII Tree Visualization**: Beautiful folder structure diagram
- **Smart File Filtering**: Automatically ignores:
  - Version control folders (`.git`, `.svn`, etc.)
  - Dependencies (`node_modules`, `venv`, etc.)
  - Build artifacts (`dist`, `build`, `.next`, etc.)
  - Binary files (images, videos, executables, etc.)
  - IDE folders (`.vscode`, `.idea`, etc.)
- **Text File Detection**: Automatically detects and reads only text files
- **UTF-8 Support**: Handles files with various encodings
- **Error Handling**: Gracefully handles permission errors and unreadable files

## Output Format

The generated file includes:

1. **Folder Tree** - ASCII visualization of the folder structure
2. **File Contents** - Each text file with its relative path and contents

Example:
```
# Folder Structure and Contents

## Directory: my-project

### File Tree:
```
my-project/
├── src/
│   ├── main.py
│   └── utils.py
└── README.md
```

### File Contents:

---
**File: src/main.py**
```
[file contents here]
```
```

## Customization

Edit `folder_context.py` to customize:

- `IGNORE_PATTERNS` - Add/remove patterns to ignore
- `BINARY_EXTENSIONS` - Add/remove file extensions to skip
- `max_depth` parameter in `generate_tree()` - Limit tree depth

## Troubleshooting

### "No module named 'tkinter'"
Tkinter comes with Python. If missing:
- **Windows/Mac**: Reinstall Python from python.org with GUI support
- **Linux**: `sudo apt-get install python3-tk`

### Clipboard not working
Install pyperclip: `pip install pyperclip`

### Permission errors
Some files/folders may be inaccessible. The tool will skip them and continue.

## License

Free to use and modify as needed.
