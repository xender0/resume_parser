# Resume Parser

Batch-parse PDF resumes into a structured CSV using the OpenAI API.

Upload any number of PDFs, and the app extracts the text plus every embedded
hyperlink (LinkedIn, GitHub, portfolio links are usually annotations rather
than visible text), sends it to `gpt-4o-mini` for field extraction, and hands
back a single CSV with one row per resume.

## Extracted fields

25 fields per resume:

- **Contact** — name, email, phone, LinkedIn, GitHub
- **Experience** (most recent) — job title, company, start/end date, location, responsibilities
- **Projects** (two) — title, description, tech stack
- **Skills** — split into proficient / experienced / familiar
- **Education** — degree, institution, graduation year, cumulative GPA
- **Achievements**

Anything the model can't find comes back as `null` rather than a guess.

## Setup

```bash
pip install -r requirements.txt

cp config.yaml.example config.yaml   # then paste your OpenAI key into it
```

`config.yaml` is gitignored — keep your key out of version control.

## Usage

```bash
streamlit run streamlit.py
```

Drop one or more PDFs into the uploader, watch the progress bar, then hit
**Download Parsed Data as CSV**.

## How it works

```
PDF ──> pypdf ──> text + /Annots link URIs
                        │
                        ▼
              ats_extractor()  ──>  gpt-4o-mini, temperature=0
                        │
                        ▼
                  JSON per resume ──> combined CSV
```

Extraction runs at `temperature=0.0` so the same resume yields the same output
across runs. Resumes that fail text extraction or return unparseable JSON are
reported in the UI and skipped, so one bad file doesn't sink the batch.

## Notes

- Uploaded PDFs are written to `uploaded_resumes/`, which is gitignored — real
  resumes contain personal data and shouldn't be committed.
- `templates/index.html` is left over from an earlier Flask version of this
  project and is unused by the Streamlit app.
- Text-based PDFs only. Scanned or image-only resumes yield no extractable
  text and would need an OCR pass first.
