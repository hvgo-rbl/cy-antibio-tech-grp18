

# =============================================================================
# REQUIRED MODULES
# =============================================================================
                     
# Files system management
# Use to create 'output' and 'images' directories
import os             
# Use to scan the file system to find the CSV files in the 'input' directory
import glob  
# Use to compute the log10 of bacteria quantity
import math  
# Use to generate a jitter for the points
import random                  
# Use to generate and to save all the graphs
import matplotlib.pyplot as plt  


# =============================================================================
# CONSTANTS
# =============================================================================

INPUT_DIR = 'input'
OUTPUT_DIR = 'output'
IMAGES_DIR = 'images'
CSV_SEPARATOR = ';'
      
# Mice are sacrifed after 21 days of living to harvest their organs 
# (ileum/caecum)
SACRIFICE_AGE_DAYS = 21 

# =============================================================================
# FUNCTIONS TO EXTRACT AND FILTER THE DATA
# =============================================================================

def filter_treatment_and_site(filepath):
    """
    Reads the raw CSV file line by line and separates the lines into 6 distinct
    lists based on the treatment ('antibiotic' vs 'placebo') and the sampling
    site ('fecal'/'colon', 'ileum', 'caecum').
    """
    # Inisialize the empty lists for the antibiotic group
    abx_fecal = []
    abx_ileum = []
    abx_caecum = []

    # Inisialize the empty lists for the placebo group (reference)
    placebo_fecal = []
    placebo_ileum = []
    placebo_caecum = []

    # Open the CSV file in read mode
    with open(filepath, 'r') as f:
        
        # Read and discard the first line (column name)
        f.readline()

        # Parse the file line by line
        for line in f:
            
            # Remove the useless spaces and CR
            line = line.strip()

            # Ignore the empty lines to avoid the errors index
            if line != '':
                
                # Split the line to a column list by ';'
                data = line.split(CSV_SEPARATOR)

                # Read and convert in lower case of the traitment and the 
                # anatomical site
                treatment = data[2].strip().lower()
                site = data[8].strip().lower()

                # Place the line in the good list based on the treatment and
                # the site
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

    # Return the lists as a tuple 
    return abx_fecal, abx_ileum, abx_caecum, placebo_fecal, placebo_ileum, placebo_caecum


def prepare_fecal_data(abx_fecal, placebo_fecal):
    """
    Transforms raw fecal data rows into a clean dataset for the temporal area
    chart. Extracts: mouse_id, treatment, experimental_day, and
    log10(counts_live_bacteria).
    """
    fecal_filtered = []
    
    # Merge the two treatment groups into a single list to process in once
    all_fecal = abx_fecal + placebo_fecal

    for row in all_fecal:
        # Column 1 : Mouse indentifier
        mouse_id = row[1].strip()
        # Column  2 : Treatment ('Antibiotic' or 'Placebo')
        treatment = row[2].strip()
        # Column  5 : Relative day of experience (ex : -7, -3, 0, 1) convert 
        # to integer
        exp_day = int(row[5])
        # Column  9 : Bacteria number in float
        counts = float(row[9].replace(',', '.'))
        # log10 computation (to catch the case : counts <= 0) maths issues
        log_counts = math.log10(counts) if counts > 0 else 0.0

        # Add the format line to the output list
        fecal_filtered.append([mouse_id, treatment, exp_day, log_counts])

    return fecal_filtered


def prepare_organ_data(abx_organ, placebo_organ):
    """
    Filter the organ rows (Ileum or Cecum) to retain only the mice sacrificed
    on day 21, and extract solely their treatment and 
    log10(counts_live_bacteria).
    """
    organ_filtered = []
    
    # Merge the antibiotic and placebo lines by organs
    all_organ = abx_organ + placebo_organ

    for row in all_organ:
        
        # Column 6 : Absolute age of the mouse in days
        age_days = int(row[6])

        # Keep only the measures done the 21th day
        if age_days == SACRIFICE_AGE_DAYS:
            treatment = row[2].strip()
            # Float conversion of the bacteria alive quantity
            counts = float(row[9].replace(',', '.'))
            # Apply the log10
            log_counts = math.log10(counts) if counts > 0 else 0.0

            # Remove the mouse identifier before graph generation
            organ_filtered.append([treatment, log_counts])

    return organ_filtered


def export_csv(filepath, headers, rows):
    """
    Writes a list of processed rows to a semicolon-delimited CSV file,
    including a header row.
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        
        # Write the column name in the first line
        f.write(CSV_SEPARATOR.join(headers) + '\n')

        # Write each data line on a new line
        for row in rows:
            f.write(CSV_SEPARATOR.join(str(item) for item in row) + '\n')


# ==============================================================================
# METHODE TO PERFORM A STATIC COMPUTATION AND A GRAPH GENERATION
# ==============================================================================

def compute_daily_stats(fecal_data, target_treatment):
    """
    Groups the fecal log10 values ​​by experimental day for a given treatment,
    then calculates the minimum, maximum, and mean for each day.
    """
    # Dictionary to sort all log10 values by experimental days
    values_by_day = {}

    for row in fecal_data:
        treatment = row[1].strip().lower()
        day = row[2]
        log_val = row[3]

        # Filter the ligne in function of treatment ('antibiotic' or 'placebo')
        if treatment == target_treatment.lower():
            if day not in values_by_day:
                values_by_day[day] = []
            values_by_day[day].append(log_val)

    # Chronologic sort of the days (abscissa) to prepare the graph generation
    sorted_days = sorted(values_by_day.keys())
    min_vals = []
    max_vals = []
    mean_vals = []

    # Statistic computation by days
    for day in sorted_days:
        vals = values_by_day[day]
        min_vals.append(min(vals))
        max_vals.append(max(vals))
        mean_vals.append(sum(vals) / len(vals))

    return sorted_days, min_vals, max_vals, mean_vals


def plot_fecal_graph(fecal_data, output_path):
    """
    Create and save a chart showing the area between two curves (min to max),
    with a dashed mean curve, for the Antibiotic (red) and Placebo (blue) 
    groups.
    """
    # Compute the min, max and average daily series per groups
    abx_days, abx_min, abx_max, abx_mean = compute_daily_stats(fecal_data, 'Antibiotic')
    plc_days, plc_min, plc_max, plc_mean = compute_daily_stats(fecal_data, 'Placebo')

    # Create a new blanck figure
    plt.figure(figsize=(8, 6))

    # Trace the antibiotic group in red 
    # (color arear = variance, outlines = min and max, dashed line = average)
    if abx_days:
        plt.fill_between(abx_days, abx_min, abx_max, color='red', alpha=0.18)
        plt.plot(abx_days, abx_min, color='red', alpha=0.35, linewidth=0.8)
        plt.plot(abx_days, abx_max, color='red', alpha=0.35, linewidth=0.8)
        plt.plot(abx_days, abx_mean, color='red', linestyle=':', linewidth=1.2, alpha=0.7, label='Antibiotic')

    # Trace the antibiotic group in blue 
    # (color arear = variance, outlines = min and max, dashed line = average)
    if plc_days:
        plt.fill_between(plc_days, plc_min, plc_max, color='blue', alpha=0.18)
        plt.plot(plc_days, plc_min, color='blue', alpha=0.35, linewidth=0.8)
        plt.plot(plc_days, plc_max, color='blue', alpha=0.35, linewidth=0.8)
        plt.plot(plc_days, plc_mean, color='blue', linestyle=':', linewidth=1.2, alpha=0.7, label='Placebo')

    # Add the title, the axis name with units, the legend and a dotted grid
    plt.title('Fecal live bacteria', fontsize=14)
    plt.xlabel('Washout day', fontsize=11)
    plt.ylabel('log10(live bacteria/wet g)', fontsize=11)
    plt.grid(True, linestyle='--', color='gray', alpha=0.7)
    plt.legend(loc='center right')

    # Adjust the margines, save the picture (quality = 300 DPI) and close the
    # figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def plot_organ_boxplot(organ_data, title, output_path):
    """
    Create and save a box plot comparing bacterial dispersion between Placebo
    (blue) and Antibiotic/ABX (red) in an organ (ileum or cecum), displaying
    each individual data point.
    """
    
    # Split the log10 values in two lists par the treatment
    placebo_vals = [row[1] for row in organ_data if row[0].strip().lower() == 'placebo']
    abx_vals = [row[1] for row in organ_data if row[0].strip().lower() == 'antibiotic']

    # Create a new blanck figure
    plt.figure(figsize=(8, 6))

    # Trace the digram box in the positions : X=1 (Placebo) and X=2 (ABX)
    box = plt.boxplot(
        [placebo_vals, abx_vals],
        positions=[1, 2],
        widths=0.18,
        patch_artist=True,                  # Enable the color fill in the box
        showfliers=False,                   # Mask the artifact by default
        medianprops=dict(color='gray', linewidth=1.2),
        whiskerprops=dict(color='gray', linewidth=1.0),
        capprops=dict(color='gray', linewidth=1.0))

    # Set the color box rules (blue = Placebo and red = Antibiotic)
    colors = ['blue', 'red']
    for patch, color in zip(box['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_edgecolor(color)
        patch.set_alpha(0.25)

    # Add a horizontal jitter to avoid a point overlay
    random.seed(42)         # Fix a seed to have a deterministic point location
    jitter_plc = [1 + random.uniform(-0.04, 0.04) for _ in placebo_vals]
    jitter_abx = [2 + random.uniform(-0.04, 0.04) for _ in abx_vals]

    # Overlay each individual measures by mice
    plt.scatter(jitter_abx, abx_vals, color='red', alpha=0.28, s=45, label='ABX', zorder=3)
    plt.scatter(jitter_plc, placebo_vals, color='blue', alpha=0.28, s=45, label='Placebo', zorder=3)

    # Add the title, the axis name with units, the legend and a dotted grid
    plt.title(title, fontsize=14)
    plt.xlabel('Treatment', fontsize=11)
    plt.ylabel('log10(live bacteria/wet g)', fontsize=11)
    plt.xticks([1, 2], ['', ''])  # Hidden the groups name under graduations, color identify themself
    plt.xlim(0.5, 2.5)
    plt.grid(True, linestyle='--', color='gray', alpha=0.7)
    plt.legend(loc='center right')

    # Adjust the margines, save the picture (quality = 300 DPI) and close the
    # figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    """
    Orchestrates the entire program workflow:
    1. Verifies and creates output directories.
    2. Locates the input CSV file.
    3. Filters and transforms the raw data.
    4. Exports the 3 filtered CSV files.
    5. Generates and saves the 3 corresponding charts.
    """
    # Step 1 : Craet the 'output/' and 'images/' directories if needed
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)

    # Step 2 : Search all CSV files in the 'input/' directory
    csv_files = glob.glob(os.path.join(INPUT_DIR, '*.csv'))
    if not csv_files:
        print(f"Error: No CSV file found in the '{INPUT_DIR}' folder.")
        return

    # Select the first CSV file found
    filepath = csv_files[0]
    print(f"Processing file: {filepath}")

    # Step 3a : Read the raw CSV and split the lines per treatment and
    # anatomcal site
    abx_fecal, abx_ileum, abx_caecum, placebo_fecal, placebo_ileum, placebo_caecum = filter_treatment_and_site(filepath)

    # Step 3b : Build the data set with log10 transformation for each graph
    fecal_data = prepare_fecal_data(abx_fecal, placebo_fecal)
    ileal_data = prepare_organ_data(abx_ileum, placebo_ileum)
    caecal_data = prepare_organ_data(abx_caecum, placebo_caecum)

    # Step 4 : Export the data set in CSV file under the 'ouput' directory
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

    # Step 5 : Generate and save the graphs under the 'image' directory
    plot_fecal_graph(fecal_data, os.path.join(IMAGES_DIR, 'fecal_live_bacteria.png'))
    plot_organ_boxplot(ileal_data, 'Ileal live bacteria', os.path.join(IMAGES_DIR, 'ileal_live_bacteria.png'))
    plot_organ_boxplot(caecal_data, 'Caecal live bacteria', os.path.join(IMAGES_DIR, 'caecal_live_bacteria.png'))

    print(f"Done! Filtered CSVs saved in '{OUTPUT_DIR}/' and plots saved in '{IMAGES_DIR}/'.")


# Run the main()
if __name__ == '__main__':
    main()
