###Fonction

#variable 

##Main program

#### cherchez le fichier pour le mettre dans le programme  apartir e l'onglet input
#
def read_columns(filepath):
    """Read raw laboratory CSV data and return each column as a list."""
    experiment_id = []
    mouse_id = []
    treatment = []
    mouse_strain = []
    timepoint = []
    experimental_day = []
    mouse_age_days = []
    mouse_sex = []
    sample_site = []
    counts_live_bacteria = []
    frequency_live_bacteria = []

    with open(filepath, 'r') as f:
        f.readline()  # Skip the header line

        for line in f:
            line = line.strip()
            if line != '':
                data = line.split(';')
                experiment_id.append(data[0])
                mouse_id.append(data[1])
                treatment.append(data[2])
                mouse_strain.append(data[3])
                timepoint.append(data[4])
                experimental_day.append(int(data[5]))
                mouse_age_days.append(int(data[6]))
                mouse_sex.append(data[7])
                sample_site.append(data[8])
                # Convert numeric values to float (replace ',' by '.' just in case)
                counts_live_bacteria.append(float(data[9].replace(',', '.')))
                frequency_live_bacteria.append(float(data[10].replace(',', '.')))

    return (experiment_id, mouse_id, treatment, mouse_strain, timepoint,
        experimental_day, mouse_age_days, mouse_sex, sample_site,
        counts_live_bacteria, frequency_live_bacteria)


# Test with the file inside the 'input' folder
(exp_id, m_id, treat, strain, tp, day,
    age, sex, sample, counts, frequency) = read_columns('input/data_small.csv')

def filter_treatment_and_site(filepath):
    #'separer les traitements et les sites dans 6 listes diffferents'"
    abx_colon = []
    abx_ileum = []
    abx_caecum = []
    
    placebo_colon = []
    placebo_ileum = []
    placebo_caecum = []
    
    with open(filepath, 'r') as f:
        f.readline()  # Skip premiere ligne

        for line in f:
            line = line.strip()
            if line != '':
                data = line.split(';')
                treatment = data[2].strip()
                site = data[8].strip()
                
                if treatment == 'Antibiotic':
                    if site == 'Colon':
                        abx_colon.append(data)
                    elif site == 'Ileum':
                        abx_ileum.append(data)
                    elif site == 'Caecum':
                        abx_caecum.append(data)
                elif treatment == 'Placebo':
                    if site == 'Colon':
                        placebo_colon.append(data)
                    elif site == 'Ileum':
                        placebo_ileum.append(data)
                    elif site == 'Caecum':
                        placebo_caecum.append(data)
                            
    return abx_colon,abx_ileum,abx_caecum,placebo_colon,placebo_ileum,placebo_caecum

          
    
    
    
#ouvre les fichiers csv pour prendre les données (par une fonction)
#possibilité de faire des if else poir prendre que les trucs qui nous interesse
#et raccourcir les listes avec ce qu'on veut (séparer les listes en sous liste)
#et dcp raccourcir notre fichier
#les foutre dans des listes en fonction de ce qu'elle contienne
#et ensuite les transformer en donnee exploitable 
#produire ensuite les graphiques demandé comme l'année dernière
#definir des variables pour chaque liste pour ensuite les foutre en absicce et en ordonnée des graphiques
#une premiere sous liste c'est placebo/antibio


