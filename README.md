# Aadhar Insights: Governance through Data

## Project Idea
Aadhar Insights is a data analytics framework designed to unlock societal trends from biometric and demographic transactional logs. While traditional dashboards focus on system health (server uptime, packet counts), this project treats Aadhaar data as a digital proxy for human behavior. By correlating disparate data points—biometric updates, demographic changes, and fresh enrolments—we derive actionable intelligence regarding internal migration patterns, education adherence, and administrative efficiency.

## Implementation Details
The solution is implemented as a modular Python (comments included for explanation) featuring four analytical engines:

1.  **Migration Radar**: This module identifies migration corridors by calculating the ratio of Demographic Updates (specifically address changes) to fresh Enrolments. A high ratio indicates an urban region while a low ratio indicates a rural region.
2.  **School Compliance Index**: This module monitors time-series trends in biometric updates for the 5-17 age group. It detects deviations from the standard academic calendar (April-June), helping policymakers identify regions with potential school enrolment gaps.
3.  **Resource Allocation Matrix**: Moving away from raw volume-based metrics, this module calculates "Saturation Density" (Activity per Capita) using Census 2011 data. It classifies districts into Tiers to recommend precise resource shifts (e.g., moving kits from saturated Tier 1 cities to underserved Tier 4 villages).
4.  **Integrity Shield**: This module employs statistical anomaly detection (Z-Score analysis) localized to each district's historical baseline. It distinguishes between valid high-throughput events (Mega-Camps) and statistically impossible anomalies (potential operator fraud).

## Tech Stack
*   **Language**: Python 3.10+
*   **Data Manipulation**: Pandas, NumPy
*   **Statistical Analysis**: SciPy (Z-Score calculation)
*   **Visualization**: Plotly Express (Interactive Geospatial Maps), Seaborn, Matplotlib

## Features
*   **Geospacial Visualization**: Interactive Choropleth maps of India showing migration intensity.
*   **Time-Series Analysis**: Seasonality detection for biometric updates.
*   **Automated tier-based classification**: Algorithmically generated staffing recommendations.
*   **Statistical Fraud Detection**: Robust outlier detection minimizing false positives.

## Datasets
**Note:** The dataset files are too large to be hosted directly on GitHub. Please download them from the following link and place them in the `data/` directory:
**[Download Data from Google Drive](https://drive.google.com/drive/folders/1QTx0li2bMNyDRumMCIOTLiLKJkfs-fUM?usp=sharing)**

The analysis utilizes the following datasets:
1.  **UIDAI Enrolment Data**: Daily enrolment counts by district and age group.
2.  **UIDAI Biometric Update Data**: Daily biometric update counts by district.
3.  **UIDAI Demographic Update Data**: Daily demographic update counts by district.
4.  **Census 2011 Data**: District-level population data for normalization (External).
5.  **India District GeoJSON**: Geospatial boundaries for map rendering (External).

## How to Run

1.  **Install Dependencies**:
    Ensure Python is installed, then run:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Data Setup**:
    Ensure the `data/` directory is structured as follows:
    ```
    data/
    ├── api_data_aadhar_biometric/      # CSV files
    ├── api_data_aadhar_demographic/    # CSV files
    ├── api_data_aadhar_enrolment/      # CSV files
    ├── india-districts-census-2011.csv # Census Data
    └── india_district.geojson          # Map Data
    ```

3.  **Execution**:
    Open `aadhar_analysis.ipynb` in VS Code or Jupyter Notebook and execute the cells sequentially to generate insights and visualizations.

## Acknowledgements
We sincerely thank the Unique Identification Authority of India (UIDAI) for providing the problem statement and the anonymized datasets necessary for this analysis. We also acknowledge the Office of the Registrar General & Census Commissioner, India, for the public Census 2011 data used for population normalization.
