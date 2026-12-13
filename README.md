# cy-antibio-tech-grp18


#read me : 
# Pour lancer le programme il suffit de le copier-coller dans un site/application qui permet de coder tel que spyder6 
# ensuite il faut lancer le programme tout en s'assurant que le programme est dans un dossier contenant un dossier input dans #lequel il y a le fichier csv. un autre dossier nommé output où on retrouvera le fichier csv avec seulement les données que l'on #a utilisés et enfin un dernier dossier nommé image dans lequel il y a aura les graphiques obtenu à la fin.

Le but du programme est de traiter un fichier CSV qui contient les résultats d'une expérience sur des souris : un groupe a reçu un traitement antibiotique et l'autre un placebo. Le programme filtre les données, enregistre les données filtrées dans 3 fichiers CSV et trace 3 graphiques :

- la quantité de bactéries vivantes dans les fèces au cours de l'expérience (zone entre  minimum et  maximum de chaque groupe, avec la courbe de la moyenne) ;
- la quantité de bactéries vivantes dans le caecum (diagramme en boîte avec chaque souris représentée par un point) ;
- la quantité de bactéries vivantes dans l'iléum (même type de graphique).

Le groupe antibiotique est en rouge et le groupe placebo en bleu.

## Contenu du dépôt

- `main.py` : le programme
- `input/` : le fichier CSV à traiter (`data_real.csv`)
- `output/` : les fichiers CSV créés par le programme (`fecal_data.csv`, `cecal_data.csv`, `ileal_data.csv`)
- `images/` : les graphiques créés par le programme (`fecal_live_bacteria.png`, `cecal_live_bacteria.png`, `ileal_live_bacteria.png`)

## Fichiers créés

- `fecal_data.csv` : identifiant de la souris, traitement, jour de l'expérience et quantité de bactéries (uniquement les prélèvements du côlon)
- `cecal_data.csv` : traitement et quantité de bactéries (prélèvements du caecum, souris de 21 jours)
- `ileal_data.csv` : traitement et quantité de bactéries (prélèvements de l'iléon, souris de 21 jours)

Les fichiers utilisent le point-virgule comme séparateur. La quantité de bactéries est écrite en log10, comme sur les graphiques.

## Limitations

- Le programme doit être lancé depuis le dossier du projet, et les dossiers `input`, `output` et `images` doivent exister avant le lancement.
- Le fichier CSV doit avoir la même structure que les fichiers fournis : les mêmes 11 colonnes dans le même ordre, le point-virgule comme séparateur et des nombres écrits avec un point.
- Les traitements doivent s'appeler `Antibiotic` et `Placebo`, et les sites de prélèvement `Colon`, `Caecum` et `Ileum`.
