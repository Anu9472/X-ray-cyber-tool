import io

from app import analyze_file, app


def test_detects_disguised_executable():
    result = analyze_file("invoice.pdf", b"MZ" + b"x" * 40)
    assert result["mismatch"] is True
    assert result["detected_type"] == "Windows executable"
    assert result["risk_level"] == "critical"


def test_recognizes_matching_pdf():
    result = analyze_file("report.pdf", b"%PDF-1.7\nexample")
    assert result["mismatch"] is False
    assert result["risk_score"] == 0


def test_flags_double_extension():
    result = analyze_file("photo.jpg.exe", b"MZ" + b"x" * 20)
    assert result["risk_score"] >= 50
    assert any("double extension" in warning for warning in result["warnings"])


def test_api_upload():
    client = app.test_client()
    response = client.post("/api/analyze", data={"file": (io.BytesIO(b"\x89PNG\r\n\x1a\nabc"), "image.png")})
    assert response.status_code == 200
    assert response.get_json()["detected_type"] == "PNG image"


def test_health_endpoint():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ready"}
