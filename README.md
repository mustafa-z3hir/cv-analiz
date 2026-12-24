# CV Analyzer & Resume Screener (Desktop)

A desktop **Python / CustomTkinter** application that parses **PDF** and **DOCX** resumes, scores candidates using fuzzy keyword matching (`rapidfuzz`) and minimum experience filters, and sorts results automatically.

## Features
- Batch parsing for `.pdf` (`pdfplumber`) and `.docx` (`python-docx`) resumes
- Fuzzy skill & keyword matching with customizable criteria
- Dark-mode desktop GUI built with `customtkinter`

## Quick Start
```bash
pip install -r requirements.txt
python main.py
```

## Türkçe Özet
PDF ve DOCX özgeçmişleri anahtar kelime eşleşmesi (`rapidfuzz`) ve tecrübe süresine göre analiz edip sınıflandıran Python masaüstü uygulaması.

## License
MIT
