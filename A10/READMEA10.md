## W11 operačný

git clone git@github.com:john265-jpg/ci2.git


#copy of app.py added to folder


python -m pip install pytest-playwright #potrebné na to čo za operácie prebiehajú pri práci v stránke

playwright install chromium # kontrolný package

python -m venv venv # zapnutie stránky
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass # niečo z povoleniami práce v prostredí a zapínaní stránok

venv\\Scripts\\activate.ps1 # nutný pre kontrolu

python app.py # zapne stránku nutné mať akvivované počas celého procesu kontroly



python -m playwright codegen --target=python http://127.0.0.1:5000/ # z toho po použití stránky získanie molekuly 



vi test\_web.py # popísané priebehy vstupov a výstupov



python3 -m pytest test\_web.py -v # výpis zistených chýb v kóde následne opravené


