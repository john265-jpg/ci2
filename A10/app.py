import os
import subprocess
import uuid
import shutil

from flask import Flask, jsonify, render_template_string, request
from chembl_webresource_client.new_client import new_client

app = Flask(__name__)
app.config["STATIC_FOLDER"] = "static"
os.makedirs(app.static_folder, exist_ok=True)

# ---- Windows paths: adjust to your install ----
OBABEL_EXE = r"C:\Program Files\OpenBabel-3.1.0\obabel.exe"
PVENGINE_EXE = r"C:\Program Files\POV-Ray\v3.7\bin\pvengine64.exe"
INC_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "babel_povray3.inc")

HTML = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>ChEMBL SMILES Query + 3D</title>
  <style>
    body { font-family: sans-serif; margin: 2em; }
    table { border-collapse: collapse; }
    td, th { border: 1px solid #ccc; padding: 6px; text-align: left; }
    th { background: #eee; }
    #error { color: red; }
    #loading { color: #555; }
  </style>
</head>
<body>
  <h1>ChEMBL SMILES Query</h1>
  <form id="search-form">
    <input type="text" name="smiles" id="smiles" size="60"
           value="O=C(O)c1ccccc1O" required>
    <button type="submit">Search</button>
  </form>
  <p id="loading"></p>
  <p id="error"></p>
  <div id="results"></div>

<script>
const form = document.getElementById('search-form');
form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const loading = document.getElementById('loading');
  const errorEl = document.getElementById('error');
  const results = document.getElementById('results');
  loading.textContent = 'Searching…';
  errorEl.textContent = '';
  results.innerHTML = '';

  try {
    const fd = new FormData(form);
    const resp = await fetch('/api/search', { method: 'POST', body: fd });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || 'Server error');

    let html = '<h2>' + (data.info['Preferred Name'] || data.info['ChEMBL ID']) + '</h2>';
    html += '<table>';
    for (const [k, v] of Object.entries(data.info)) {
      html += `<tr><th>${k}</th><td>${v ?? 'N/A'}</td></tr>`;
    }
    html += '</table>';
    if (data.image_url) {
      html += `<h2>3D Structure</h2><img src="${data.image_url}" alt="3D molecule">`;
    }
    results.innerHTML = html;
  } catch (e) {
    errorEl.textContent = e.message;
  } finally {
    loading.textContent = '';
  }
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

def _run(cmd, cwd=None):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, cwd=cwd)

@app.route("/api/search", methods=["POST"])
def api_search():
    smiles = request.form.get("smiles", "").strip()
    if not smiles:
        return jsonify(error="Please enter a SMILES string."), 400

    try:
        sim = list(new_client.similarity.filter(smiles=smiles, similarity=100))
        if not sim:
            sim = list(new_client.similarity.filter(smiles=smiles, similarity=95))
        if not sim:
            return jsonify(error=f"No ChEMBL compound matches '{smiles}'."), 404

        # ---- Prefer a named single-component record over multi-component/salt forms ----
        candidates = [h for h in sim if h.get("pref_name")]
        hit = candidates[0] if candidates else sim[0]

        chembl_id = hit["molecule_chembl_id"]
        mol = new_client.molecule.get(chembl_id)
        props = mol.get("molecule_properties") or {}
        info = {
            "ChEMBL ID": chembl_id,
            "Preferred Name": mol.get("pref_name"),
            "Similarity": f"{hit.get('similarity', 'N/A')}%",
            "Molecular Formula": props.get("full_molformula"),
            "Molecular Weight": props.get("full_mwt"),
            "AlogP": props.get("alogp"),
            "HBA": props.get("hba"),
            "HBD": props.get("hbd"),
            "Canonical SMILES": mol.get("molecule_structures", {}).get("canonical_smiles"),
            "ChEMBL URL": f"https://www.ebi.ac.uk/chembl/compound_report_card/{chembl_id}/",
        }

        # ---- 3D render with obabel + povray ----
        token = uuid.uuid4().hex
        pov_name = f"mol_{token}.pov"
        png_name = f"mol_{token}.png"
        pov_path = os.path.join(app.static_folder, pov_name)
        png_path = os.path.join(app.static_folder, png_name)

        # 1. obabel: SMILES -> POV (space-fill)
        _run([OBABEL_EXE, f"-:{smiles}", "-O", pov_path, "--gen3D", "-xm", "SPF"])

        # 2. make sure babel_povray3.inc sits next to the .pov file
        inc_dest = os.path.join(app.static_folder, "babel_povray3.inc")
        if os.path.abspath(INC_FILE) != os.path.abspath(inc_dest):
            if not os.path.exists(inc_dest):
                shutil.copy(INC_FILE, inc_dest)

        # 3. povray: Windows executable with /RENDER /EXIT
        _run(
            [PVENGINE_EXE, "/RENDER", pov_name, "/EXIT",
             "+W800", "+H600", "+FN", f"+O{png_name}", "+D-"],
            cwd=app.static_folder,
        )

        if not os.path.exists(png_path):
            return jsonify(error="POV-Ray did not produce an image.", info=info), 500

        return jsonify(info=info, image_url=f"/static/{png_name}")

    except subprocess.CalledProcessError as e:
        return jsonify(error=f"External tool failed: {e.stderr.strip()[:500]}"), 500
    except Exception as e:
        return jsonify(error=str(e)), 500

if __name__ == "__main__":
    app.run(debug=True)
