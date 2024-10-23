import streamlit as st
import csv
import io
import os
from pypdf import PdfReader
import json
from resumeparser import ats_extractor

UPLOAD_PATH = r"./uploaded_resumes"

def _read_file_from_path(path):
    reader = PdfReader(path)
    data = ""
    links = []

    for page_no in range(len(reader.pages)):
        page = reader.pages[page_no]
        data += page.extract_text()

        if '/Annots' in page and page['/Annots'] is not None:
            for annot in page['/Annots']:
                annot_obj = annot.get_object()
                if annot_obj.get('/Subtype') == '/Link' and '/A' in annot_obj:
                    action = annot_obj['/A']
                    if '/URI' in action:
                        links.append(action['/URI'])

    return data, links

st.title("Resume Parser")

uploaded_files = st.file_uploader("Upload PDF Resumes", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    all_data = []
    progress_bar = st.progress(0)
    total_files = len(uploaded_files)

    for idx, doc in enumerate(uploaded_files):
        doc_path = os.path.join(UPLOAD_PATH, doc.name)
        with open(doc_path, "wb") as f:
            f.write(doc.getbuffer())

        data, links = _read_file_from_path(doc_path)

        if not data:
            st.error(f"Failed to extract text from the PDF: {doc.name}")
            continue

        combined_data = data + "\nHyperlinks:\n" + "\n".join(links)
        data = ats_extractor(combined_data)

        if not data or not isinstance(data, str):
            st.error(f"Invalid data returned from ats_extractor for file: {doc.name}")
            continue

        try:
            parsed_data = json.loads(data)
        except json.JSONDecodeError:
            st.error(f"Failed to parse JSON from the extracted data for file: {doc.name}")
            continue

        parsed_data['hyperlinks'] = links
        all_data.append(parsed_data)

        progress_bar.progress((idx + 1) / total_files)

    if all_data:
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(all_data[0].keys())

        for data in all_data:
            writer.writerow(data.values())

        st.download_button(label="Download Parsed Data as CSV", data=output.getvalue(), file_name="parsed_data.csv", mime="text/csv")