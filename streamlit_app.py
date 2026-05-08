from __future__ import annotations

import json

import requests
import streamlit as st


st.set_page_config(page_title="Document Extraction UI", page_icon="DOC", layout="centered")

st.markdown(
    """
<style>
    .stApp {
        background: linear-gradient(120deg, #f9fcff 0%, #f2fff7 45%, #fff8f1 100%);
    }
    .hero-card {
        background: rgba(255, 255, 255, 0.86);
        border: 1px solid #e5eef8;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 14px;
        animation: riseIn 0.5s ease-out;
    }
    .form-card {
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid #dfeaf7;
        border-radius: 14px;
        padding: 16px;
        animation: fadeIn 0.6s ease-out;
    }
    .stButton > button {
        border-radius: 10px;
        border: 1px solid #1b8f6a;
        background: linear-gradient(90deg, #2bb673 0%, #14996c 100%);
        color: white;
        font-weight: 600;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(20, 153, 108, 0.22);
    }
    @keyframes riseIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero-card">
    <h2 style="margin-bottom:6px;">Intelligent Document Extraction</h2>
    <p style="margin:0;color:#3f4d63;">
        Upload a document image, choose its type, and preview extracted fields.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

field_presets = {
    "aadhaar_card": "name,aadhaar_number,dob,gender,address",
    "driving_licence": "name,licence_number,dob,issue_date,expiry_date",
    "passport": "name,passport_number,nationality,dob,date_of_expiry",
    "invoice": "vendor_name,invoice_number,invoice_date,due_date,total_amount",
}

with st.container():
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    with st.form("extract_form", clear_on_submit=False):
        api_base = st.text_input("Backend URL", value="http://localhost:8000")
        doc_type = st.selectbox("Document Type", options=list(field_presets.keys()))
        output_fields = st.text_input(
            "Output fields (comma-separated, optional)",
            value="",
            help="Leave blank to use defaults for selected document type.",
            placeholder=field_presets[doc_type],
        )
        st.caption(f"Default fields for `{doc_type}`: `{field_presets[doc_type]}`")
        uploaded_file = st.file_uploader(
            "Upload image file",
            type=["png", "jpg", "jpeg", "bmp", "tiff", "webp"],
        )
        submitted = st.form_submit_button("Extract")
    st.markdown("</div>", unsafe_allow_html=True)

if submitted:
    if not uploaded_file:
        st.error("Please upload a document image first.")
    else:
        with st.spinner("Processing document..."):
            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream",
                )
            }
            data = {"document_type": doc_type}
            if output_fields.strip():
                data["output_fields"] = output_fields.strip()

            try:
                response = requests.post(f"{api_base}/documents/extract", files=files, data=data, timeout=120)
                response.raise_for_status()
                payload = response.json()
                st.success("Extraction complete")
                left_col, right_col = st.columns([1.2, 1])
                with left_col:
                    st.subheader("Extracted Data")
                    st.json(payload.get("extracted_data", {}))
                with right_col:
                    st.subheader("Metadata")
                    st.code(json.dumps(payload, indent=2), language="json")
            except requests.HTTPError:
                error_payload = response.json() if response.content else {}
                st.error(f"Request failed ({response.status_code}): {error_payload}")
            except Exception as exc:
                st.error(f"Unexpected error: {exc}")
