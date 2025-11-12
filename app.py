from flask import Flask, request, jsonify
from flask_cors import CORS
import requests, re, json

app = Flask(__name__)
CORS(app)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def extract_media_url(html):
    patterns = [
        r'"video_url"\s*:\s*"([^"]+)"',
        r'"display_url"\s*:\s*"([^"]+)"',
        r'<meta property="og:video" content="([^"]+)"',
        r'<meta property="og:video:secure_url" content="([^"]+)"'
    ]
    for p in patterns:
        m = re.search(p, html)
        if m:
            return m.group(1).replace("\\u0026", "&")
    return None

@app.route("/api/download")
def api_download():
    url = request.args.get("url", "")
    if not url:
        return jsonify({"ok": False, "error": "missing url"}), 400

    if not url.startswith("http"):
        url = "https://" + url

    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code != 200:
            return jsonify({"ok": False, "error": f"status {r.status_code}"}), 400
        html = r.text
        media = extract_media_url(html)
        if not media:
            return jsonify({"ok": False, "error": "media not found"}), 404
        return jsonify({"ok": True, "download_url": media})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
