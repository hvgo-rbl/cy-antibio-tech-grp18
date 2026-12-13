# cy-antibio-tech-grp18


#read me : 
# Pour lancer le programme il suffit de le copier-coller dans un site/application qui permet de coder tel que spyder6 
# ensuite il faut lancer le programme tout en s'assurant que le programme est dans un dossier contenant un dossier input dans #lequel il y a le fichier csv. un autre dossier nommé output où on retrouvera le fichier csv avec seulement les données que l'on #a utilisés et enfin un dernier dossier nommé image dans lequel il y a aura les graphiques obtenu à la fin.

## Objectif du programme

Ce programme permet d'analyser un fichier CSV contenant les résultats d'une étude réalisée sur des souris. Deux groupes sont comparés : le premier a été soumis à un traitement antibiotique, tandis que le second a reçu un placebo.

Les données sont ensuite sélectionnées et réparties dans trois fichiers CSV. Le programme génère également trois graphiques permettant de visualiser :

- L'évolution du nombre de bactéries vivantes présentes dans les fèces pendant toute la durée de l'expérience. Le graphique présente les valeurs minimales et maximales de chaque groupe sous forme de zone, ainsi que leur moyenne sous forme de courbe.
- La quantité de bactéries vivantes dans le caecum, représentée par un diagramme en boîte sur lequel chaque souris apparaît sous forme de point.
- La quantité de bactéries vivantes dans l'iléon, présentée avec le même type de représentation.

Pour faciliter la distinction entre les deux groupes, le traitement antibiotique est représenté en rouge et le placebo en bleu.

## Organisation du dépôt

Le projet est organisé de la manière suivante :

- `main.py` : contient le code principal du programme.
- `input/` : dossier contenant le fichier CSV d'origine (`data_real.csv`).
- `output/` : répertoire dans lequel sont sauvegardés les trois fichiers CSV générés (`fecal_data.csv`, `cecal_data.csv`, `ileal_data.csv`).
- `images/` : dossier destiné à recevoir les trois graphiques produits (`fecal_live_bacteria.png`, `cecal_live_bacteria.png`, `ileal_live_bacteria.png`).

## Description des fichiers générés

- `fecal_data.csv` : regroupe le numéro d'identification de chaque souris, son traitement, le jour correspondant à la mesure et la quantité de bactéries mesurée. Seuls les échantillons provenant du côlon sont conservés.
- `cecal_data.csv` : contient le type de traitement et la quantité de bactéries relevée dans le caecum pour les souris âgées de 21 jours.
- `ileal_data.csv` : rassemble le traitement et la quantité de bactéries mesurée dans l'iléon pour les souris âgées de 21 jours.

Dans les trois fichiers, les différentes valeurs sont séparées par des points-virgules. Les quantités de bactéries sont exprimées en log10, afin de correspondre à l'échelle utilisée dans les graphiques.

## Limites du programme

Certaines conditions doivent être respectées pour assurer le bon fonctionnement du programme :

- L'exécution doit se faire depuis le répertoire principal du projet. Les dossiers `input`, `output` et `images` doivent également être présents avant de lancer le programme.
- Le fichier CSV d'entrée doit respecter le format attendu : il doit contenir les mêmes 11 colonnes, dans le même ordre que les fichiers fournis. Le séparateur utilisé doit être le point-virgule et les nombres doivent être écrits avec un point comme séparateur décimal.
- Les noms des groupes expérimentaux doivent correspondre exactement à `Antibiotic` et `Placebo`. De même, les sites de prélèvement doivent être désignés par `Colon`, `Caecum` et `Ileum`.
