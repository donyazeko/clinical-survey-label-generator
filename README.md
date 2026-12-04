# Clinical Survey Label Generator

An offline, privacy-first Python desktop application (`tkinter`, `Pillow`, `qrcode`) for generating print-ready QR-coded survey labels in clinical study workflows.

**Developer:** Donya Zekavat

---

## Overview & Use Case

This tool replaces manual QR-code graphic creation for study participant labels. It takes a subject ID and a survey URL, validates the inputs, and automatically generates a high-resolution (`700x300 px`) PNG label with an embedded QR code.

- **Cohort-Aware Header Logic:**
  - Standard IDs generate the header **"Questionnaire — Clinical Study"**
  - IDs with prefix `BIO...` generate the header **"Questionnaire — Biobank Cohort"**
  - IDs with prefix `LON...` generate the header **"Questionnaire — Longitudinal Study"** and prompt for follow-up timepoints (`T0`, `T15`, `T30`, `FU3`)

---

## Privacy & Security Design (GDPR / DSGVO-Oriented)

- **100% Offline:** No internet connection, external servers, or online APIs are used; the QR matrix is computed locally in memory.
- **No Persistent Logging:** No participant IDs, URLs, or history are written to databases or log files.
- **Input Sanitization & Temp Cleanup:** Enforces strict ID/URL length limits, HTTP(S) schema validation, regex path-traversal protection, and automatic deletion of temporary preview files on exit.
- **Local Output:** Generated labels are saved locally in `printed_labels/` for direct thermal printing.

---

## Project Structure

- `core.py`: Input validation, TrueType font scaling, QR-code rendering, and file management.
- `gui.py`: Tkinter desktop interface with live label preview, timepoint modal dialog, and output folder navigation.

---

## Installation & Execution

### Option A: Run via Python
```bash
pip install qrcode Pillow
python gui.py

---

###Option B: Build Standalone Executable (.exe)
Bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name="Clinical_Label_Maker" gui.py

##Disclaimer
This repository contains a generalized, anonymized portfolio version of an internal workflow automation tool developed during my role as a Student Research Assistant. All institutional identifiers, internal study codes, and sample data have been removed. All Rights Reserved.
