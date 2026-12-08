# File X-Ray

File X-Ray is a defensive cybersecurity portfolio project. It reads a file's leading bytes (its binary signature), compares the detected format with the visible filename extension, identifies deceptive double extensions, calculates SHA-256, and produces a simple risk report.

It analyzes files entirely inside the browser and does not upload, execute, or save them. It is an educational triage tool, not a replacement for antivirus software or a sandbox.

## Run it

Requires Python 3.10 or newer.

### Easiest method

- **macOS:** double-click `start_file_xray.command`.
- **Windows:** double-click `start_file_xray.bat`.

The launcher creates the virtual environment when necessary, installs missing requirements, starts the server, and opens the correct browser address. Keep the launcher terminal window open while using File X-Ray.

### Manual method

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5050>, then drag in a file or click **Choose file**.

File X-Ray uses port `5050` because macOS AirPlay Receiver can occupy port `5000` and return a misleading `403` error.

Keep the terminal running while using the tool. Closing it or pressing `Ctrl+C` stops the local analysis server.

## If the page does not load

Run this again inside the project folder:

```bash
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python app.py
```

Then refresh <http://127.0.0.1:5050>. The interface now stops waiting after 15 seconds and displays a clear message if the backend is unavailable.

## Safe demo

Create two harmless test files. The first should be recognized as a PDF. The second contains only two signature bytes, but is named like a PDF to demonstrate a high-risk mismatch.

```bash
printf '%%PDF-1.7\nDemo only\n' > safe-demo.pdf
printf 'MZThis is harmless demo text\n' > disguised-demo.pdf
```

Upload `safe-demo.pdf`, then `disguised-demo.pdf`. Do not download real malware for the demonstration.

## What the report means

- **Claimed type:** the final filename extension.
- **Detected type:** the format inferred from well-known magic bytes.
- **Magic:** the first 16 bytes shown as hexadecimal evidence.
- **SHA-256:** a stable fingerprint useful for comparing files.
- **Risk:** a transparent heuristic score based on mismatches, executable content, risky extensions, and deceptive double extensions.

## Test it

```bash
pytest -q
```

## Project structure

```text
app.py              Flask server and analysis engine
templates/index.html
static/style.css
static/app.js
tests/test_app.py
```

## Presentation outline

1. **Problem:** Operating systems often hide extensions, and attackers rename executable files to look harmless.
2. **Threat example:** `invoice.pdf` can contain the `4D 5A` (`MZ`) signature of a Windows executable.
3. **Pipeline:** upload in memory -> read magic bytes -> identify true format -> compare extension -> hash -> risk report.
4. **Live demo:** compare `safe-demo.pdf` and `disguised-demo.pdf`.
5. **Security choices:** 10 MB limit, no execution, no permanent upload storage, escaped UI output.
6. **Limitations:** signature matching is triage; polyglot files, scripts, macros, and new formats need deeper inspection or sandboxing.

## Suggested 90-second script

“File X-Ray solves a simple but important problem: a filename can lie. This harmless demo file is named like a PDF, but its first bytes are `4D 5A`, the marker used by Windows executables. My Flask application reads the upload only in memory, compares those magic bytes with the extension, creates a SHA-256 fingerprint, and explains the risk. A normal PDF scores low; the disguised file is marked critical. The design intentionally never executes or permanently stores the file. This is a fast first-pass triage tool, not an antivirus replacement, and the next version could add libmagic, YARA rules, and sandbox integration.”
