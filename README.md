# File X-Ray

File X-Ray is a defensive cybersecurity portfolio project. It reads a file's leading bytes (its binary signature), compares the detected format with the visible filename extension, identifies deceptive double extensions, calculates SHA-256, and produces a simple risk report.

It analyzes uploads in memory and does not save them. It is an educational triage tool, not a replacement for antivirus software or a sandbox.

## What was used

- **Python:** contains the file-analysis logic.
- **Flask:** connects the Python analyzer to the web page and returns the result as JSON.
- **HTML:** gives the application its page structure and accessible labels.
- **CSS:** creates the responsive digital-forensics design, scanner animation, risk dial, cards, and mobile layout.
- **JavaScript:** handles drag and drop, sends the file to Flask, animates the progress display, and fills the result report.
- **`hashlib`:** calculates the SHA-256 fingerprint using Python's standard library.
- **`pathlib`:** safely reads filename extensions without executing the file.
- **Magic bytes:** known byte patterns such as `%PDF-` for PDF, `89 50 4E 47` for PNG, and `4D 5A` for a Windows executable.

No database is required. The selected file is held in memory only while it is being analyzed.

## Run it

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>, then drag in a file or click **Choose file**.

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

## How the risk score works

The score is explainable rather than random:

- Extension and detected format do not match: **+55**
- Misleading double extension such as `.jpg.exe`: **+35**
- Filename ends with an executable or script extension: **+25**
- Executable content is disguised with another extension: **+25**
- Format is unknown to the built-in signature list: **+15**
- Filename has no extension: **+10**

The final score is limited to 100. `0-19` is low, `20-49` is caution, `50-74` is high, and `75-100` is critical.

## How to use the interface

1. Open the page and select **Inspect a file** or scroll to the live analyzer.
2. Drag a file into the scan area or select **Choose a file**.
3. Wait while File X-Ray reads the header, compares signatures, and calculates the hash.
4. Read **Filename claims** and **Bytes reveal**. A difference between them is suspicious.
5. Review the risk score and every security finding.
6. Use the SHA-256 value when you need to compare the exact file with another copy.
7. Select **Scan another file** to reset the analyzer.

File X-Ray never opens the uploaded file. However, a low score is not proof that a file is harmless. Use trusted antivirus software for a deeper check.

## Interface design

The interface uses a dark digital-forensics laboratory style instead of a generic dashboard. Lime shows safe actions and active system status, cyan represents technical evidence, and orange/red highlight suspicious results. The animated X-ray beam visually explains the idea of looking inside a file. The page also includes a four-step explanation, a double-extension example, plain-language safety notes, keyboard-friendly controls, responsive phone/tablet layouts, and reduced-motion support.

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
