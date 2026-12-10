from flask import Flask, render_template_string, request
from chembl_webresource_client.new_client import new_client

app = Flask(__name__)

# HTML template: form and result display on the same page
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>ChEMBL SMILES Query</title>
    <style>
        body { font-family: sans-serif; margin: 2em; }
        .result-box { border: 1px solid #ccc; padding: 1em; margin-top: 1em; background: #f9f9f9; }
        .error { color: red; }
        table { border-collapse: collapse; width: 100%; }
        td, th { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background: #eee; }
    </style>
</head>
<body>
    <h1>ChEMBL Compound Query</h1>
    <form method="POST">
        <label for="smiles">Enter SMILES:</label><br>
        <input type="text" id="smiles" name="smiles" size="60"
               value="{{ smiles_input }}" required>
        <button type="submit">Search</button>
    </form>

    {% if error %}
        <p class="error">{{ error }}</p>
    {% endif %}

    {% if result %}
        <div class="result-box">
            <h2>Compound Information</h2>
            <table>
                {% for key, value in result.items() %}
                    <tr>
                        <th>{{ key }}</th>
                        <td>{{ value if value is not none else 'N/A' }}</td>
                    </tr>
                {% endfor %}
            </table>
        </div>
    {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    error = None
    smiles_input = None

    if request.method == 'POST':
        smiles_input = request.form.get('smiles', '').strip()
        if not smiles_input:
            error = "Please enter a SMILES string."
        else:
            try:
                # 1. Use similarity search to find the ChEMBL ID of the compound corresponding to SMILES
                # Set threshold to 100 for exact match; if not found, can lower to 95 or 90
                sim_client = new_client.similarity
                sim_results = sim_client.filter(smiles=smiles_input, similarity=100)

                # Convert to list to get the first entry
                sim_list = list(sim_results)
                if not sim_list:
                    # If no exact match, try lowering the threshold to 95
                    sim_results = sim_client.filter(smiles=smiles_input, similarity=95)
                    sim_list = list(sim_results)

                if not sim_list:
                    error = f"No compound matching SMILES '{smiles_input}' found in ChEMBL."
                else:
                    # 2. Get the first compound
                    first_hit = sim_list[0]
                    chembl_id = first_hit.get('molecule_chembl_id')
                    similarity_score = first_hit.get('similarity', 'N/A')

                    # 3. Retrieve detailed information by ChEMBL ID
                    mol_client = new_client.molecule
                    mol = mol_client.get(chembl_id)

                    if mol:
                        # Extract key fields for presentation
                        props = mol.get('molecule_properties') or {}
                        result = {
                            'ChEMBL ID': chembl_id,
                            'Preferred Name': mol.get('pref_name'),
                            'Similarity': f"{similarity_score}%",
                            'Molecular Formula': props.get('full_molformula'),
                            'Molecular Weight': props.get('full_mwt'),
                            'AlogP': props.get('alogp'),
                            'HBA': props.get('hba'),
                            'HBD': props.get('hbd'),
                            'Canonical SMILES': mol.get('molecule_structures', {}).get('canonical_smiles'),
                            'ChEMBL URL': f"https://www.ebi.ac.uk/chembl/compound_report_card/{chembl_id}/"
                        }
                    else:
                        error = f"Details for compound {chembl_id} could not be retrieved."
            except Exception as e:
                error = f"Query error: {str(e)}"

    return render_template_string(HTML_TEMPLATE, result=result, error=error, smiles_input=smiles_input)

if __name__ == '__main__':
    app.run(debug=True)
