
import os
import uuid
import subprocess
from pathlib import Path

import requests

from django.conf import settings
from django.shortcuts import render
from django.templatetags.static import static

from rdkit import Chem

from .models import MoleculeSubmission


POVRAY_PATH = r"C:\Program Files\POV-Ray\v3.7\bin\pvengine64.exe"

include_dir = (
    Path(settings.BASE_DIR)
    / 'molecule_app'
    / 'povray_includes'
)


# HOME PAGE
def home(request):
    return render(request, 'molecule_app/home.html')


# CHEMBL PAGE
def chembl(request):
    results = None
    error = None
    smiles = ''

    if request.method == 'POST':
        smiles = request.POST.get('smiles', '').strip()

        # Save every submission exactly once
        MoleculeSubmission.objects.create(smiles=smiles)

        if not smiles:
            error = 'Please enter a SMILES molecule.'

        elif not Chem.MolFromSmiles(smiles):
            error = 'Invalid SMILES notation.'

        else:
            try:
                url = 'https://www.ebi.ac.uk/chembl/api/data/molecule.json'

                response = requests.get(
                    url,
                    params={
                        'molecule_structures__canonical_smiles__flexmatch': smiles,
                        'limit': 10,
                    },
                    timeout=20
                )

                response.raise_for_status()

                data = response.json()
                results = data.get('molecules', [])

                if not results:
                    error = 'No matching molecules were found in ChEMBL.'

            except requests.RequestException:
                error = 'Could not connect to the ChEMBL service.'

    return render(request, 'molecule_app/chembl.html', {
        'results': results,
        'error': error,
        'smiles': smiles,
    })


# POVRAY PAGE
def povray(request):
    image_url = None
    error = None
    smiles = ''

    if request.method == 'POST':
        smiles = request.POST.get('smiles', '').strip()

        molecule = Chem.MolFromSmiles(smiles) if smiles else None

        if molecule is None:
            error = 'Please enter a valid SMILES molecule.'

        else:
            generated_dir = (
                Path(settings.BASE_DIR)
                / 'molecule_app'
                / 'static'
                / 'molecule_app'
                / 'generated'
            )

            generated_dir.mkdir(parents=True, exist_ok=True)

            filename = uuid.uuid4().hex

            pov_file = generated_dir / f'{filename}.pov'
            image_file = generated_dir / f'{filename}.png'

            try:
                # STEP 1: Generate POV-Ray scene using Open Babel
                subprocess.run(
                    [
                        'obabel',
                        '-ismi',
                        f'-:{smiles}',
                        '--gen3d',
                        '-O',
                        str(pov_file),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                print("STEP 1 SUCCESS: POV file generated")

                # STEP 2: Render image using POV-Ray
                print("STEP 2: Running POV-Ray")
                print("POV-Ray path:", POVRAY_PATH)

                subprocess.run(
                    [
                        POVRAY_PATH,
                        f'+I{pov_file}',
                        f'+O{image_file}',
                        f'+L{include_dir}',
                        '+W800',
                        '+H600',
                        '-D',
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                print("STEP 2 SUCCESS: Image generated")

                if image_file.exists():
                    image_url = static(
                        f'molecule_app/generated/{filename}.png'
                    )
                else:
                    error = 'Image was not generated.'

            except FileNotFoundError as exc:
                print("EXECUTABLE NOT FOUND:", exc)
                error = f"Executable not found: {exc.filename}"

            except subprocess.CalledProcessError as exc:
                print("PROGRAM ERROR:", exc.stderr)
                error = "An external program returned an error."

            except subprocess.TimeoutExpired:
                print("PROGRAM TIMED OUT")
                error = "Molecule generation took too long."

    return render(request, 'molecule_app/povray.html', {
        'image_url': image_url,
        'error': error,
        'smiles': smiles,
    })
