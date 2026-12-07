# ==============================================================================
# IMPORTATION DES MODULES
# ==============================================================================
import os                      # Permet de créer les dossiers de sortie ('output/', 'images/') proprement
import glob                    # Permet de rechercher automatiquement les fichiers CSV dans le dossier 'input/'
import math                    # Permet de calculer le logarithme en base 10 (math.log10) des quantités de bactéries
import random                  # Permet de générer un léger décalage horizontal aléatoire (jitter) pour les points
import matplotlib.pyplot as plt  # Bibliothèque graphique principale pour créer et sauvegarder les 3 graphiques


# ==============================================================================
# CONSTANTES
# ==============================================================================
INPUT_DIR = 'input'
OUTPUT_DIR = 'output'
IMAGES_DIR = 'images'
CSV_SEPARATOR = ';'
SACRIFICE_AGE_DAYS = 21        # Les souris sont sacrifiées à 21 jours de vie pour prélever les organes (iléon/caecum)


# ==============================================================================
# FONCTIONS D'EXTRACTION ET DE FILTRAGE DES DONNÉES
# ==============================================================================

def filter_treatment_and_site(filepath):
    """
    Lit le fichier CSV brut ligne par ligne et sépare les lignes dans 6 listes distinctes
    selon le traitement ('antibiotic' vs 'placebo') et le site de prélèvement ('fecal'/'colon', 'ileum', 'caecum').
    """
    # Initialisation des listes vides pour le groupe traité par antibiotiques
    abx_fecal = []
    abx_ileum = []
    abx_caecum = []

    # Initialisation des listes vides pour le groupe placebo (contrôle)
    placebo_fecal = []
    placebo_ileum = []
    placebo_caecum = []

    # Ouverture du fichier CSV en lecture avec encodage UTF-8
    with open(filepath, 'r', encoding='utf-8') as f:
        # Lit et ignore la première ligne qui contient les noms des colonnes
        f.readline()

        # Parcourt chaque ligne suivante du fichier
        for line in f:
            # Supprime les espaces inutiles et les sauts de ligne au début et à la fin
            line = line.strip()

            # Ignore les lignes complètement vides pour éviter les erreurs d'index
            if line != '':
                # Découpe la ligne en une liste de colonnes grâce au séparateur ';'
                data = line.split(CSV_SEPARATOR)

                # Récupère et met en minuscules le traitement (colonne 2) et le site anatomique (colonne 8)
                treatment = data[2].strip().lower()
                site = data[8].strip().lower()

                # Range la ligne dans la bonne liste selon le traitement et le site
                if treatment == 'antibiotic':
                    if site in ('fecal', 'colon'):
                        abx_fecal.append(data)
                    elif site == 'ileum':
                        abx_ileum.append(data)
                    elif site == 'caecum':
                        abx_caecum.append(data)
                elif treatment == 'placebo':
                    if site in ('fecal', 'colon'):
                        placebo_fecal.append(data)
                    elif site == 'ileum':
                        placebo_ileum.append(data)
                    elif site == 'caecum':
                        placebo_caecum.append(data)

    # Retourne les 6 listes séparées sous forme de tuple
    return abx_fecal, abx_ileum, abx_caecum, placebo_fecal, placebo_ileum, placebo_caecum


def prepare_fecal_data(abx_fecal, placebo_fecal):
    """
    Transforme les lignes fécales brutes en un jeu de données propre pour le graphique de zone temporelle.
    Extrait : mouse_id, treatment, experimental_day et log10(counts_live_bacteria).
    """
    fecal_filtered = []
    # Fusionne les deux groupes de traitement dans une seule liste pour tout traiter d'un coup
    all_fecal = abx_fecal + placebo_fecal

    for row in all_fecal:
        # Colonne 1 : Identifiant unique de la souris
        mouse_id = row[1].strip()
        # Colonne 2 : Nom du traitement ('Antibiotic' ou 'Placebo')
        treatment = row[2].strip()
        # Colonne 5 : Jour relatif d'expérience (ex : -7, -3, 0, 1) converti en entier
        exp_day = int(row[5])
        # Colonne 9 : Nombre de bactéries vivantes ; remplace la virgule décimale par un point avant conversion en float
        counts = float(row[9].replace(',', '.'))
        # Calcule le log10 ; sécurité si counts <= 0 pour éviter un plantage mathématique
        log_counts = math.log10(counts) if counts > 0 else 0.0

        # Ajoute la ligne formatée à la liste de sortie
        fecal_filtered.append([mouse_id, treatment, exp_day, log_counts])

    return fecal_filtered


def prepare_organ_data(abx_organ, placebo_organ):
    """
    Filtre les lignes d'organes (Iléon ou Caecum) pour ne garder que les souris sacrifiées au jour 21,
    et extrait uniquement leur traitement et leur log10(counts_live_bacteria).
    """
    organ_filtered = []
    # Fusionne les lignes Antibiotique et Placebo pour l'organe concerné
    all_organ = abx_organ + placebo_organ

    for row in all_organ:
        # Colonne 6 : Âge absolu de la souris en jours
        age_days = int(row[6])

        # Ne conserve que les mesures effectuées le jour du sacrifice (21 jours de vie)
        if age_days == SACRIFICE_AGE_DAYS:
            treatment = row[2].strip()
            # Convertit la quantité de bactéries vivantes (chaîne avec virgule) en nombre décimal (float)
            counts = float(row[9].replace(',', '.'))
            # Applique la transformation logarithmique en toute sécurité
            log_counts = math.log10(counts) if counts > 0 else 0.0

            # L'identifiant de la souris n'est pas nécessaire pour les diagrammes en boîte, uniquement traitement et valeur
            organ_filtered.append([treatment, log_counts])

    return organ_filtered


def export_csv(filepath, headers, rows):
    """
    Écrit une liste de lignes traitées dans un fichier CSV séparé par des points-virgules avec une ligne d'en-tête.
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        # Écrit les noms des colonnes sur la première ligne
        f.write(CSV_SEPARATOR.join(headers) + '\n')

        # Écrit chaque ligne de données sur une nouvelle ligne
        for row in rows:
            f.write(CSV_SEPARATOR.join(str(item) for item in row) + '\n')


# ==============================================================================
# FONCTIONS DE CALCUL STATISTIQUE ET DE TRACÉ DES GRAPHIQUES
# ==============================================================================

def compute_daily_stats(fecal_data, target_treatment):
    """
    Regroupe les valeurs log10 fécales par jour expérimental pour un traitement donné,
    puis calcule le minimum, le maximum et la moyenne pour chaque jour.
    """
    # Dictionnaire associant chaque jour expérimental (int) -> liste des valeurs log10 (floats)
    values_by_day = {}

    for row in fecal_data:
        treatment = row[1].strip().lower()
        day = row[2]
        log_val = row[3]

        # Filtre les lignes correspondant au traitement demandé ('antibiotic' ou 'placebo')
        if treatment == target_treatment.lower():
            if day not in values_by_day:
                values_by_day[day] = []
            values_by_day[day].append(log_val)

    # Trie les jours dans l'ordre chronologique pour tracer les courbes dans le bon sens sur l'axe X
    sorted_days = sorted(values_by_day.keys())
    min_vals = []
    max_vals = []
    mean_vals = []

    # Calcule les statistiques (min, max, moyenne) pour chaque jour
    for day in sorted_days:
        vals = values_by_day[day]
        min_vals.append(min(vals))
        max_vals.append(max(vals))
        mean_vals.append(sum(vals) / len(vals))

    return sorted_days, min_vals, max_vals, mean_vals


def plot_fecal_graph(fecal_data, output_path):
    """
    Crée et sauvegarde le graphique en zone entre deux courbes (min à max)
    avec une courbe moyenne en pointillés pour les groupes Antibiotique (rouge) et Placebo (bleu).
    """
    # Calcule les séries quotidiennes min, max et moyenne pour les deux groupes
    abx_days, abx_min, abx_max, abx_mean = compute_daily_stats(fecal_data, 'Antibiotic')
    plc_days, plc_min, plc_max, plc_mean = compute_daily_stats(fecal_data, 'Placebo')

    # Crée une nouvelle figure vierge
    plt.figure(figsize=(8, 6))

    # Trace le groupe Antibiotique en rouge (zone colorée min-max + contours + moyenne en pointillés)
    if abx_days:
        plt.fill_between(abx_days, abx_min, abx_max, color='red', alpha=0.18)
        plt.plot(abx_days, abx_min, color='red', alpha=0.35, linewidth=0.8)
        plt.plot(abx_days, abx_max, color='red', alpha=0.35, linewidth=0.8)
        plt.plot(abx_days, abx_mean, color='red', linestyle=':', linewidth=1.2, alpha=0.7, label='Antibiotic')

    # Trace le groupe Placebo en bleu (zone colorée min-max + contours + moyenne en pointillés)
    if plc_days:
        plt.fill_between(plc_days, plc_min, plc_max, color='blue', alpha=0.18)
        plt.plot(plc_days, plc_min, color='blue', alpha=0.35, linewidth=0.8)
        plt.plot(plc_days, plc_max, color='blue', alpha=0.35, linewidth=0.8)
        plt.plot(plc_days, plc_mean, color='blue', linestyle=':', linewidth=1.2, alpha=0.7, label='Placebo')

    # Configure le titre, les noms des axes avec unités, la grille en tirets et la légende
    plt.title('Fecal live bacteria', fontsize=14)
    plt.xlabel('Washout day', fontsize=11)
    plt.ylabel('log10(live bacteria/wet g)', fontsize=11)
    plt.grid(True, linestyle='--', color='gray', alpha=0.7)
    plt.legend(loc='center right')

    # Ajuste proprement les marges, sauvegarde l'image sur le disque en haute définition (300 DPI) et ferme la figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def plot_organ_boxplot(organ_data, title, output_path):
    """
    Crée et sauvegarde un diagramme en boîte comparant la dispersion bactérienne entre Placebo (bleu)
    et Antibiotique/ABX (rouge) dans un organe (Iléon ou Caecum), en affichant chaque point individuel.
    """
    # Sépare les valeurs log10 en deux listes selon le traitement
    placebo_vals = [row[1] for row in organ_data if row[0].strip().lower() == 'placebo']
    abx_vals = [row[1] for row in organ_data if row[0].strip().lower() == 'antibiotic']

    # Crée une nouvelle figure vierge
    plt.figure(figsize=(8, 6))

    # Trace les diagrammes en boîte aux positions X=1 (Placebo) et X=2 (ABX)
    box = plt.boxplot(
        [placebo_vals, abx_vals],
        positions=[1, 2],
        widths=0.18,
        patch_artist=True,                           # Active le remplissage coloré des boîtes
        showfliers=False,                            # Masque les points aberrants par défaut (on affiche tous les points manuellement)
        medianprops=dict(color='gray', linewidth=1.2),
        whiskerprops=dict(color='gray', linewidth=1.0),
        capprops=dict(color='gray', linewidth=1.0)
    )

    # Applique les mêmes couleurs cohérentes (bleu pour Placebo, rouge pour Antibiotique) aux boîtes
    colors = ['blue', 'red']
    for patch, color in zip(box['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_edgecolor(color)
        patch.set_alpha(0.25)

    # Ajoute un léger décalage horizontal aléatoire (jitter) pour éviter que les points ne se superposent
    random.seed(42)  # Graine fixe pour que les points soient toujours placés au même endroit à chaque lancement
    jitter_plc = [1 + random.uniform(-0.04, 0.04) for _ in placebo_vals]
    jitter_abx = [2 + random.uniform(-0.04, 0.04) for _ in abx_vals]

    # Superpose chaque mesure individuelle de souris sous forme de point semi-transparent
    plt.scatter(jitter_abx, abx_vals, color='red', alpha=0.28, s=45, label='ABX', zorder=3)
    plt.scatter(jitter_plc, placebo_vals, color='blue', alpha=0.28, s=45, label='Placebo', zorder=3)

    # Configure le titre, les noms des axes avec unités, les graduations, la grille et la légende
    plt.title(title, fontsize=14)
    plt.xlabel('Treatment', fontsize=11)
    plt.ylabel('log10(live bacteria/wet g)', fontsize=11)
    plt.xticks([1, 2], ['', ''])  # Masque le texte sous les graduations X car la légende identifie déjà les groupes
    plt.xlim(0.5, 2.5)
    plt.grid(True, linestyle='--', color='gray', alpha=0.7)
    plt.legend(loc='center right')

    # Ajuste proprement les marges, sauvegarde l'image sur le disque en haute définition (300 DPI) et ferme la figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


# ==============================================================================
# POINT D'ENTRÉE DU PROGRAMME PRINCIPAL
# ==============================================================================

def main():
    """
    Orchestre l'ensemble du déroulement du programme :
    1. Vérifie et crée les dossiers de sortie.
    2. Trouve le fichier CSV d'entrée.
    3. Filtre et transforme les données brutes.
    4. Exporte les 3 fichiers CSV filtrés.
    5. Génère et sauvegarde les 3 graphiques correspondants.
    """
    # Étape 1 : Crée les dossiers 'output/' et 'images/' s'ils n'existent pas encore
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)

    # Étape 2 : Recherche n'importe quel fichier .csv dans le dossier 'input/'
    csv_files = glob.glob(os.path.join(INPUT_DIR, '*.csv'))
    if not csv_files:
        print(f"Error: No CSV file found in the '{INPUT_DIR}' folder.")
        return

    # Sélectionne le premier fichier CSV trouvé
    filepath = csv_files[0]
    print(f"Processing file: {filepath}")

    # Étape 3a : Lit le CSV brut et sépare les lignes par traitement et par site anatomique
    abx_fecal, abx_ileum, abx_caecum, placebo_fecal, placebo_ileum, placebo_caecum = filter_treatment_and_site(filepath)

    # Étape 3b : Construit les jeux de données propres avec transformation log10 pour chacun des 3 graphiques
    fecal_data = prepare_fecal_data(abx_fecal, placebo_fecal)
    ileal_data = prepare_organ_data(abx_ileum, placebo_ileum)
    caecal_data = prepare_organ_data(abx_caecum, placebo_caecum)

    # Étape 4 : Exporte les 3 jeux de données filtrés sous forme de fichiers CSV dans 'output/'
    export_csv(
        os.path.join(OUTPUT_DIR, 'fecal_filtered_data.csv'),
        ['mouse_id', 'treatment', 'experimental_day', 'log10_live_bacteria'],
        fecal_data
    )
    export_csv(
        os.path.join(OUTPUT_DIR, 'ileal_filtered_data.csv'),
        ['treatment', 'log10_live_bacteria'],
        ileal_data
    )
    export_csv(
        os.path.join(OUTPUT_DIR, 'caecal_filtered_data.csv'),
        ['treatment', 'log10_live_bacteria'],
        caecal_data
    )

    # Étape 5 : Génère et sauvegarde les 3 graphiques dans 'images/'
    plot_fecal_graph(fecal_data, os.path.join(IMAGES_DIR, 'fecal_live_bacteria.png'))
    plot_organ_boxplot(ileal_data, 'Ileal live bacteria', os.path.join(IMAGES_DIR, 'ileal_live_bacteria.png'))
    plot_organ_boxplot(caecal_data, 'Caecal live bacteria', os.path.join(IMAGES_DIR, 'caecal_live_bacteria.png'))

    print(f"Done! Filtered CSVs saved in '{OUTPUT_DIR}/' and plots saved in '{IMAGES_DIR}/'.")


# Exécute main() uniquement lorsque ce script est lancé directement (et non importé comme module)
if __name__ == '__main__':
    main()
