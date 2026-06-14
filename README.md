# 📖 错题本 — Wrong Problem Notebook

**错题本** is a web application for K–12 students to manage, analyze, and learn from their mistakes. Upload a photo of a wrong problem; AI extracts the text, analyzes the error, provides step-by-step solutions, and generates a similar practice problem — all in one place.

---

## Features

| Feature | Description |
|---|---|
| 📸 **Photo Upload** | Drag-and-drop or click to upload a photo of a wrong problem |
| 🤖 **AI Analysis** | Qwen-VL extracts the problem text, identifies error type (conceptual, calculation, reading, method), and explains the cause |
| 📝 **Solution Walkthrough** | Step-by-step reasoning with key knowledge points and the correct answer |
| 🔁 **Similar Practice** | AI generates a related problem to reinforce the same concept |
| 🔍 **Filter & Browse** | Filter by grade and subject; browse all records in a card grid |
| 🖨️ **Print** | Print A4-formatted details for offline review |
| 🗑️ **Manage Records** | View full details and delete records as needed |

## Tech Stack

- **Backend**: Python [FastAPI](https://fastapi.tiangolo.com/)
- **Frontend**: Vanilla HTML, CSS, JavaScript (no framework)
- **AI**: [Qwen-VL-Max](https://help.aliyun.com/zh/dashscope/developer-reference/tongyi-qianwen-vl-plus-api) via DashScope (Alibaba Cloud)
- **Storage**: Local filesystem — JSON index + image files
- **Template**: Jinja2 for print-friendly pages

## Quick Start

### Prerequisites

- Python 3.10+
- A [DashScope](https://dashscope.aliyun.com/) API key

### Install

```bash
git clone https://github.com/shipitswq/no_wrong_again.git
cd no_wrong_again
pip install -r requirements.txt
```

### Configure

Set your DashScope API key as an environment variable:

```bash
# Windows (PowerShell)
$env:DASHSCOPE_API_KEY = "sk-your-api-key-here"

# Linux / macOS
export DASHSCOPE_API_KEY="sk-your-api-key-here"
```

### Run

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.

### Usage

1. **Upload** — Select a grade and subject, then upload a photo of a wrong problem.
2. **Wait for AI** — The backend sends the image to Qwen-VL for analysis (a few seconds).
3. **Review** — The detail modal shows the extracted problem, error analysis, solution steps, and a similar practice problem.
4. **Filter & Browse** — Use the filter bar to narrow records by grade/subject.
5. **Print** — Click the print button in the detail modal for an A4-formatted page.

## Project Structure

```
no_wrong_again/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration (paths, API key, model name)
│   ├── router/
│   │   └── submissions.py   # API endpoints
│   └── services/
│       ├── ai_service.py    # Qwen-VL integration
│       └── storage_service.py  # File-system data management
├── frontend/
│   ├── index.html           # Main UI
│   ├── css/app.css          # Styles
│   └── js/app.js            # Client-side logic
├── templates/
│   └── print.html           # Jinja2 print template
├── data/                    # Auto-created: stores images & metadata
├── requirements.txt         # Python dependencies
└── start_server.bat         # Windows launcher (not tracked in git)
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/submissions` | List submissions (optional `?grade=&subject=`) |
| POST | `/api/submissions` | Upload a new wrong problem (multipart form) |
| GET | `/api/submissions/{id}` | Get full details of a submission |
| DELETE | `/api/submissions/{id}` | Delete a submission |
| GET | `/api/print/{id}` | Print-friendly HTML page |
| GET | `/api/subjects` | Get grade/subject tree |
| GET | `/api/images/{id}` | Get the original uploaded image |

## License

MIT
