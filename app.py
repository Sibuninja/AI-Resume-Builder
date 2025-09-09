# app.py

import os
import base64
import shutil
import streamlit as st
from dotenv import load_dotenv

from resume_templates import get_template_html, build_prompt_for_groq

load_dotenv()

# Config
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
WKENV = os.getenv("WKHTMLTOPDF_PATH", "").strip()  # optional override

# Try to initialize Groq client defensively
groq_client = None
if GROQ_API_KEY:
    try:
        from groq import Groq
        groq_client = Groq(api_key=GROQ_API_KEY)
    except Exception:
        try:
            from groq import Client as GroqClient
            groq_client = GroqClient(api_key=GROQ_API_KEY)
        except Exception:
            groq_client = None

# PDF tool detection
_pdfkit = None
_pdfkit_config = None
_try_pdfkit = False
try:
    import pdfkit as _pdfkit
    _try_pdfkit = True
except Exception:
    _try_pdfkit = False

_weasy_available = False
_weasy_HTML = None
try:
    from weasyprint import HTML as _weasy_HTML
    _weasy_available = True
except Exception:
    _weasy_available = False

# Helper: detect wkhtmltopdf path (env override first, then PATH)
def detect_wkhtmltopdf():
    if WKENV and os.path.isfile(WKENV):
        return WKENV
    wk = shutil.which("wkhtmltopdf")
    return wk

WK_PATH = detect_wkhtmltopdf()
if _try_pdfkit and WK_PATH:
    try:
        _pdfkit_config = _pdfkit.configuration(wkhtmltopdf=WK_PATH)
    except Exception:
        _pdfkit_config = None

# Streamlit layout
st.set_page_config(page_title="AI Resume Builder — Professional", layout="wide", initial_sidebar_state="expanded")
st.markdown(
    """
    <style>
      .app-header {text-align:center; padding-top:12px;}
      .brand {font-size:30px; font-weight:700; color:#1f6feb;}
      .subtitle {color:#6b7280; margin-bottom:18px;}
    </style>
    """,
    unsafe_allow_html=True
)
st.markdown('<div class="app-header"><div class="brand">AI Resume Builder</div><div class="subtitle">Polish with Groq (optional) • Professional templates • PDF/HTML export</div></div>', unsafe_allow_html=True)

# Sidebar controls
with st.sidebar:
    st.header("Settings")
    template_choice = st.selectbox("Template", ["Modern", "Classic", "Elegant", "Minimal"])
    use_groq = st.checkbox("Use Groq to polish resume (requires GROQ_API_KEY)", value=False)
    st.markdown("---")
    st.subheader("PDF engine")
    if WK_PATH and _try_pdfkit:
        st.success(f"wkhtmltopdf found: {WK_PATH}")
        st.caption("PDF export via pdfkit (wkhtmltopdf) — best fidelity for CSS")
    elif _weasy_available:
        st.success("WeasyPrint available (fallback PDF engine)")
    else:
        st.warning("No PDF engine available. Install wkhtmltopdf or weasyprint for PDF downloads.")
        st.caption("You can still download HTML and convert externally.")
    st.markdown("---")
    st.caption("Tip: choose the template, fill fields, then click Generate. For Groq, ensure your key is set in .env.")

# Main UI: left form, right preview
left, right = st.columns([1, 1.4])

with left:
    st.subheader("Your profile")
    name = st.text_input("Full name", "Shivansh Dhyani")
    prof_title = st.text_input("Title / Role", "Data Analyst / ML Intern")
    location = st.text_input("Location (optional)", "Rishikesh, India")
    summary = st.text_area("Professional summary (2-4 lines)", "Result-driven data enthusiast with experience in ML and analytics.")

    st.subheader("Skills")
    skills_text = st.text_input("Skills (comma-separated)", "Python, Machine Learning, SQL, Pandas")
    skills = [s.strip() for s in skills_text.split(",") if s.strip()]

    st.subheader("Experience")
    exp_count = st.number_input("Number of experiences", min_value=0, max_value=6, value=2, step=1)
    experiences = []
    for i in range(exp_count):
        with st.expander(f"Experience #{i+1}", expanded=(i == 0)):
            role = st.text_input(f"Role #{i+1}", key=f"role_{i}")
            company = st.text_input(f"Company #{i+1}", key=f"company_{i}")
            period = st.text_input(f"Period #{i+1}", "Jun 2023 — Aug 2023", key=f"period_{i}")
            bullets = st.text_area(f"Achievements (one per line) #{i+1}", key=f"bullets_{i}")
            experiences.append({
                "role": role, "company": company, "start_end": period, "description": bullets
            })

    st.subheader("Education")
    education = st.text_input("Education", "B.Tech in CSE — GBPIET")

    st.markdown("### Actions")
    gen_btn = st.button("Generate Resume", type="primary")

# Generate HTML (Groq or local template)
def sanitize_filename(s: str):
    return "".join(c for c in s if c.isalnum() or c in (" ", "_", "-")).rstrip().replace(" ", "_") or "resume"

if gen_btn:
    data = {
        "name": name,
        "title": prof_title,
        "location": location,
        "summary": summary,
        "skills": skills,
        "education": education,
        "experiences": experiences,
    }
    st.session_state.generated_html = ""
    st.session_state.used_ai = False

    if use_groq and groq_client is not None:
        prompt = build_prompt_for_groq(data, template_choice)
        with st.spinner("Polishing resume with Groq — this may take a few seconds..."):
            try:
                model_name = "llama-3.1-8b-instant"  # change if you have different model access
                resp = groq_client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": "You are a resume writer. Return only valid HTML matching the requested template."},
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=900,
                    temperature=0.35,
                )
                # robust extraction
                generated = None
                try:
                    generated = resp.choices[0].message.content
                except Exception:
                    try:
                        generated = resp.choices[0].text
                    except Exception:
                        generated = getattr(resp, "text", None) or str(resp)

                if generated and generated.strip():
                    st.session_state.generated_html = generated
                    st.session_state.used_ai = True
                else:
                    st.warning("Groq returned no usable output — falling back to local template.")
                    st.session_state.generated_html = get_template_html(data, template_choice)
                    st.session_state.used_ai = False
            except Exception as e:
                st.warning(f"Groq call failed — using local template. Error: {e}")
                st.session_state.generated_html = get_template_html(data, template_choice)
                st.session_state.used_ai = False
    else:
        if use_groq and groq_client is None:
            st.warning("Groq key not set or client not available — using local template.")
        st.session_state.generated_html = get_template_html(data, template_choice)
        st.session_state.used_ai = False

# Preview & downloads
with right:
    st.subheader("Preview")
    if "generated_html" in st.session_state and st.session_state.generated_html:
        badge = "Polished with Groq ✨" if st.session_state.used_ai else f"{template_choice} template"
        st.markdown(f"**{badge}**")
        resume_html = st.session_state.generated_html

        # Preview in iframe via base64 data URI
        b64 = base64.b64encode(resume_html.encode("utf-8")).decode("utf-8")
        iframe = f'<iframe src="data:text/html;base64,{b64}" style="width:100%; height:760px; border:1px solid #e6e6e6; border-radius:8px;"></iframe>'
        st.components.v1.html(iframe, height=780)

        # Download HTML
        filename_base = sanitize_filename(name)
        st.download_button("Download HTML", data=resume_html, file_name=f"{filename_base}.html", mime="text/html")

        # PDF generation: try pdfkit (wkhtmltopdf), else WeasyPrint, else show instructions
        pdf_ready = False
        if _try_pdfkit and WK_PATH:
            try:
                config = _pdfkit_config
                if config is None:
                    config = _pdfkit.configuration(wkhtmltopdf=WK_PATH)
                pdf_bytes = _pdfkit.from_string(resume_html, False, configuration=config)
                st.download_button("Download PDF (wkhtmltopdf)", data=pdf_bytes, file_name=f"{filename_base}.pdf", mime="application/pdf")
                pdf_ready = True
            except Exception as e:
                st.warning(f"wkhtmltopdf/pdfkit failed: {e}")

        if (not pdf_ready) and _weasy_available:
            try:
                pdf_bytes = _weasy_HTML(string=resume_html).write_pdf()
                st.download_button("Download PDF (WeasyPrint)", data=pdf_bytes, file_name=f"{filename_base}.pdf", mime="application/pdf")
                pdf_ready = True
            except Exception as e:
                st.warning(f"WeasyPrint generation failed: {e}")

        if not pdf_ready:
            st.info("PDF not available. Install wkhtmltopdf (recommended) or WeasyPrint for PDF export. You can still download HTML.")
    else:
        st.info("No resume generated yet. Fill the form and click Generate Resume.")

# Footer
st.markdown("---")
st.markdown('<div style="text-align:center; color:#6b7280">Made with ❤️ by Shivansh — Streamlit + Groq (optional)</div>', unsafe_allow_html=True)
