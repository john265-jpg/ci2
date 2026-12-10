

git clone git@github.com:john265-jpg/ci2.git



https://github.com/openbabel/openbabel/releases // stiahnuť exe verziu ktorá sa klikadlami jednoducho nainštaluje



https://www.povray.org/download/ // stiahnuť exe verziu ktorá sa klikadlami jednoducho nainštaluje (stiahne sa následne editor ktorý je potrebné tiež stiahnuť)



https://github.com/openbabel/openbabel/blob/master/data/babel\_povray3.inc // do rovankého súboru priložiť tento dokument



vi acoh.smi // tam je jedna molekula CC(=O)O



obabel -:"CC(=O)O" -O acoh.pov --gen3D -xm SPF



vi acoh.pov // prepísať aby fungoval na 7 molekúl



vi acoh7.pov



povray acoh7.pov +W800 +H600 acoh7.png



git add A07

git add README.md

git commit -m "tvorba molekulového heptagonu"



git push









