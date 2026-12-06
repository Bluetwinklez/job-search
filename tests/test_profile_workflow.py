"""Exercise the Streamlit profile and PDF entry point with a synthetic fixture."""

import io
import json
from pathlib import Path

from pypdf import PdfReader
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_saved_profile_change_invalidates_last_generated_documents(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    fixture = {
        "contact": {
            "full_name": "Synthetic First",
            "title": "Test Developer",
            "email": "test-user@example.org",
        }
    }
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "profile.example.json").write_text(json.dumps(fixture), encoding="utf-8")

    app = AppTest.from_file(str(APP_PATH), default_timeout=20).run()
    assert not app.exception
    next(b for b in app.button if b.label == "Kaydet").click().run()
    assert not app.exception
    next(b for b in app.button if b.label == "PDF Oluştur").click().run()
    assert not app.exception

    first_pdf = PdfReader(io.BytesIO(app.session_state["cv_pdf_bytes"]))
    assert "Synthetic First" in first_pdf.pages[0].extract_text()

    # Simulate cached AI outputs without calling an external provider.
    app.session_state["tailored_cv_pdf_bytes"] = b"old tailored PDF"
    app.session_state["tailored_missing_keywords"] = ["old keyword"]
    app.session_state["cover_letter_text"] = "Old letter"
    next(b for b in app.button if b.label == "Kaydet").click().run()
    assert "cv_pdf_bytes" in app.session_state  # No profile change.
    assert "tailored_cv_pdf_bytes" in app.session_state

    app.text_area(key="profile_json_editor").set_value("not JSON")
    next(b for b in app.button if b.label == "Kaydet").click().run()
    assert app.error
    assert "cv_pdf_bytes" in app.session_state  # Failed save cannot invalidate artifacts.

    fixture["contact"]["full_name"] = "Synthetic Second"
    app.text_area(key="profile_json_editor").set_value(json.dumps(fixture))
    next(b for b in app.button if b.label == "Kaydet").click().run()
    assert not app.exception

    for key in ("cv_pdf_bytes", "tailored_cv_pdf_bytes", "tailored_missing_keywords"):
        assert key not in app.session_state
    assert app.session_state["cover_letter_text"] == "Old letter"

    next(b for b in app.button if b.label == "PDF Oluştur").click().run()
    assert not app.exception
    updated_pdf = PdfReader(io.BytesIO(app.session_state["cv_pdf_bytes"]))
    assert "Synthetic Second" in updated_pdf.pages[0].extract_text()
