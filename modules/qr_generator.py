import qrcode
import socket
import json
import os

def get_local_ip() -> str:
    """Get the machine's local network IP so phones on same WiFi can connect."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def save_report_json(report_id: str, farm_data: dict, summary: dict,
                     compliance_results: list, narrative: str = "") -> str:
    """Save report data to JSON file so the viewer page can load it."""
    os.makedirs("reports", exist_ok=True)
    data = {
        "report_id": report_id,
        "farm_data": farm_data,
        "summary": summary,
        "narrative": narrative,
        "compliance": [
            {
                "pesticide": r.pesticide,
                "applied": r.applied_dose_ppm,
                "mrl": r.mrl_limit_ppm,
                "status": r.status,
                "schedule": r.fssai_schedule,
            }
            for r in (compliance_results or [])
        ],
    }
    path = f"reports/{report_id}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path

def generate_report_url(report_id: str, farm_data: dict = None,
                        summary: dict = None, compliance_results: list = None,
                        narrative: str = "") -> str:
    """
    Returns a local-network URL pointing to Streamlit's report viewer page.
    Phone must be on the same WiFi as the laptop running Streamlit.
    """
    if farm_data:
        save_report_json(report_id, farm_data, summary or {}, compliance_results or [], narrative)
    ip = get_local_ip()
    return f"http://{ip}:8501/?report={report_id}"

def generate_qr(data: str, output_path: str) -> str:
    """
    Plain black-on-white QR — low error correction so the code stays
    small and scans instantly on any phone camera.
    """
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=12,
        border=5,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)
    return output_path