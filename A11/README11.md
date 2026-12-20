##W11 operačný

git clone git@github.com:john265-jpg/ci2.git

## Inštalácia

povray/povray console # zo stránok potrebných applikácíí

obabel # zo stránok potrebných applikácíí

python3 -m pip install rdkit # display 

python3 -m pip install django requests # package potrebný pre 

##  tvorba virtuálneho prostredia

python -m venv venv # vytvorenie funkcií virtuálneho sprostredia
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass # niečo z povoleniami práce v prostredí
venv\Scripts\activate.ps1 # zapnutie virtuálneho prostredia

## príkazy

django-admin startproject molecule_project # vytvorí potrebnú sieť na vznik základnej stránky ktoré sú následne upravované podľa špecifík úlohy

Ku záklednému projektu sú pridané templates čo je súbor html súbor tvoriaci základné funkcie a výzor stránky

python manage.py makemigrations

python manage.py migrate # vytvorené migrácie

pridaný povray_includes directory s babel_povray3.inc na funkciu tvorby modelov molekúl

#Štart

python manage.py runserver # tento príkaz funkcie iba vo vytvorenom virtuálnom prostredí






