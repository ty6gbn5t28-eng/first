# CLAUDE.md - AI Assistant Guidelines for PDF Preview Tool

## Project Overview

This is a **PDF Preview and Recognition Tool** - a Python desktop application that allows users to:
- Select and view PDF files with page-by-page navigation
- Perform OCR (Optical Character Recognition) on PDF pages
- Extract text from scanned documents in Russian and English

## Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3 |
| GUI Framework | tkinter / ttk |
| PDF Processing | PyMuPDF (fitz) |
| Image Processing | Pillow (PIL) |
| OCR Engine | pytesseract (Tesseract wrapper) |

## Project Structure

```
/home/user/first/
├── pdf_preview.py      # Main application (single-file GUI app)
├── requirements.txt    # Python dependencies
├── CLAUDE.md          # This file
└── .git/              # Git repository
```

## Key Files

### pdf_preview.py
Single-file tkinter application containing the `PDFPreviewApp` class with:
- **UI Setup** (`setup_ui`): Creates the window layout with preview canvas, navigation, and result areas
- **PDF Loading** (`load_pdf`, `select_pdf`): File dialog and PyMuPDF document handling
- **Page Navigation** (`show_page`, `prev_page`, `next_page`): Renders PDF pages to canvas
- **OCR Processing** (`recognize_text`, `_do_recognition`): Threaded Tesseract OCR
- **State Management** (`retry`, `cancel`): Reset and cleanup functionality

### requirements.txt
Dependencies:
- `PyMuPDF>=1.23.0` - PDF rendering library
- `Pillow>=10.0.0` - Image processing
- `pytesseract>=0.3.10` - Tesseract OCR wrapper

## Development Commands

### Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR (system dependency)
# Ubuntu/Debian:
sudo apt-get install tesseract-ocr tesseract-ocr-rus

# macOS:
brew install tesseract tesseract-lang
```

### Running the Application
```bash
python pdf_preview.py
# or
python3 pdf_preview.py
```

## Code Conventions

### Language
- **UI text and comments**: Russian language
- **Code identifiers**: English (method names, variables)
- **Docstrings**: Russian

### Patterns Used
1. **Single-class architecture**: All logic in `PDFPreviewApp`
2. **Threading for OCR**: Background processing via `threading.Thread`
3. **UI updates from threads**: Using `root.after(0, callback)` for thread-safe UI updates
4. **Resource cleanup**: `pdf_document.close()` in cancel and reload paths

### Naming Conventions
- Methods: `snake_case` (e.g., `load_pdf`, `show_page`)
- Private methods: `_prefix` (e.g., `_do_recognition`, `_show_recognition_result`)
- Instance variables: `self.name` (e.g., `self.pdf_document`, `self.current_page`)
- UI elements: descriptive names (e.g., `btn_recognize`, `result_text`, `canvas`)

## Architecture Notes

### State Variables
```python
self.pdf_document    # PyMuPDF document object (or None)
self.current_page    # Current page index (0-based)
self.total_pages     # Total number of pages
self.pdf_path        # Path to loaded PDF file
self.preview_image   # PhotoImage reference (prevents garbage collection)
```

### Threading Model
OCR runs in a separate thread to prevent UI freezing:
1. `recognize_text()` starts the thread
2. `_do_recognition()` runs in background
3. Results posted via `root.after(0, callback)` for thread-safe UI update

### UI Layout Hierarchy
```
root (Tk)
├── top_frame (file selection)
├── nav_frame (page navigation)
├── preview_frame (scrollable canvas)
├── action_frame (recognize/retry/cancel buttons)
├── result_frame (OCR text output)
└── status_bar (status messages)
```

## Common Tasks for AI Assistants

### Adding New Features
1. Add UI elements in `setup_ui()`
2. Implement handler methods in the class
3. Connect handlers to UI elements

### Modifying OCR Behavior
- OCR settings are in `_do_recognition()` at line 200
- Language setting: `lang='rus+eng'` (line 215)
- Resolution: `zoom = 2.0` for OCR quality (line 206)

### Error Handling
- Use `messagebox.showerror()` for user-facing errors
- Update `self.status_var` for status bar messages
- Wrap file operations in try/except blocks

## External Dependencies

### Tesseract OCR
This application requires Tesseract OCR to be installed on the system. The Python `pytesseract` package is just a wrapper.

Required language packs:
- `eng` - English
- `rus` - Russian

## Git Workflow

- Main development branch: `claude/claude-md-*`
- Commit messages: Descriptive, in English
- Single commit per logical change

## Testing Notes

No automated tests currently exist. Manual testing:
1. Run the application
2. Select a PDF file
3. Navigate pages with prev/next buttons
4. Click "Распознать" to run OCR
5. Verify text appears in result area
