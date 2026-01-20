# Aadhar Insights: Unlocking Societal Trends via Biometric Big Data
# Corrected Implementation (Fixed Staffing Estimation & District-Specific Fraud Detection)

import pandas as pd
import os
import glob
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats
import json
import plotly.express as px

sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = [12, 6]

# Path Definitions
base_dir = 'data'
biometric_dir = os.path.join(base_dir, 'api_data_aadhar_biometric')
demographic_dir = os.path.join(base_dir, 'api_data_aadhar_demographic')
enrolment_dir = os.path.join(base_dir, 'api_data_aadhar_enrolment')

def load_all_data(directory, name):
    print(f"Loading {name} from {directory}...")
    files = glob.glob(os.path.join(directory, '*.csv'))
    if not files:
        print("No files found.")
        return pd.DataFrame()
    
    df_list = []
    for f in files:
        try:
            df = pd.read_csv(f)
            df_list.append(df)
        except Exception as e:
            print(f"Error: {e}")
            
    if df_list:
        combined = pd.concat(df_list, ignore_index=True)
        # Parse Dates
        combined['date'] = pd.to_datetime(combined['date'], format='%d-%m-%Y', errors='coerce')
        return combined
    return pd.DataFrame()

# Load Data
df_enrolment = load_all_data(enrolment_dir, "Enrolment")
df_biometric = load_all_data(biometric_dir, "Biometric")
df_demographic = load_all_data(demographic_dir, "Demographic")

# Preprocessing & Data Cleaning
def clean_data(df):
    if df.empty: return df
    df_clean = df.copy()
    
    # 1. Pincode artifact removal
    if 'pincode' in df_clean.columns:
        df_clean['pincode'] = pd.to_numeric(df_clean['pincode'], errors='coerce')
        df_clean = df_clean.dropna(subset=['pincode'])
    
    # 2. Handle negatives
    numeric_cols = df_clean.select_dtypes(include='number').columns
    for col in numeric_cols:
        df_clean[col] = df_clean[col].apply(lambda x: max(0, x))
        
    return df_clean

def aggregate_by_date(df, date_col='date'):
    if df.empty: return pd.DataFrame()
    numeric_cols = df.select_dtypes(include=['number']).columns
    cols_to_sum = [c for c in numeric_cols if c != 'pincode']
    daily = df.groupby(date_col)[cols_to_sum].sum().sort_index()
    return daily

print("Cleaning data...")
df_enrolment = clean_data(df_enrolment)
df_biometric = clean_data(df_biometric)
df_demographic = clean_data(df_demographic)

print("Aggregating daily trends...")
enrol_daily = aggregate_by_date(df_enrolment)
if not enrol_daily.empty:
    enrol_daily['Total Enrolments'] = enrol_daily.sum(axis=1)

bio_daily = aggregate_by_date(df_biometric)
if not bio_daily.empty:
    bio_daily['Total Biometric Updates'] = bio_daily.sum(axis=1)

demo_daily = aggregate_by_date(df_demographic)
if not demo_daily.empty:
    demo_daily['Total Demographic Updates'] = demo_daily.sum(axis=1)

# Create Master District Profile
print("Merging datasets to create District Profile...")
enrol_grp = df_enrolment.groupby(['state', 'district']).sum(numeric_only=True).drop(columns=['pincode'], errors='ignore').reset_index()
enrol_grp = enrol_grp.rename(columns={'age_0_5': 'Enrol_0_5', 'age_5_17': 'Enrol_5_17', 'age_18_greater': 'Enrol_18+'})

bio_grp = df_biometric.groupby(['state', 'district']).sum(numeric_only=True).drop(columns=['pincode'], errors='ignore').reset_index()
bio_grp = bio_grp.rename(columns={'bio_age_5_17': 'Bio_Update_5_17', 'bio_age_17_': 'Bio_Update_17+'})

demo_grp = df_demographic.groupby(['state', 'district']).sum(numeric_only=True).drop(columns=['pincode'], errors='ignore').reset_index()
demo_grp = demo_grp.rename(columns={'demo_age_5_17': 'Demo_Update_5_17', 'demo_age_17_': 'Demo_Update_17+'})

district_profile = pd.merge(enrol_grp, bio_grp, on=['state', 'district'], how='outer')
district_profile = pd.merge(district_profile, demo_grp, on=['state', 'district'], how='outer')
district_profile = district_profile.fillna(0)

district_profile['Total_Enrolments'] = district_profile['Enrol_0_5'] + district_profile['Enrol_5_17'] + district_profile['Enrol_18+']
district_profile['Total_Demo_Updates'] = district_profile['Demo_Update_5_17'] + district_profile['Demo_Update_17+']
district_profile['Total_Bio_Updates'] = district_profile['Bio_Update_5_17'] + district_profile['Bio_Update_17+']

# --- REAL CENSUS DATA INTEGRATION ---
census_path = os.path.join(base_dir, 'india-districts-census-2011.csv')

if os.path.exists(census_path):
    print(f"Loading Census Data from {census_path}...")
    df_census = pd.read_csv(census_path)
    # 1. Clean names for merge
    district_profile['district_clean'] = district_profile['district'].str.lower().str.strip()
    df_census['District_clean'] = df_census['District name'].str.lower().str.strip()
    
    # 2. Merge
    district_profile = pd.merge(district_profile, df_census[['District_clean', 'Population']], 
                                left_on='district_clean', right_on='District_clean', how='left')
    
    # 3. Fill missing population with NaNs
    district_profile['Estimated_Population'] = district_profile['Population']
    district_profile = district_profile.drop(columns=['district_clean', 'District_clean', 'Population'])
else:
    raise FileNotFoundError("Census Data Missing!")

# Calculate Density
district_profile['Enrolment_Density'] = (district_profile['Total_Enrolments'] / district_profile['Estimated_Population']) * 1000
district_profile['Demo_Update_Density'] = (district_profile['Total_Demo_Updates'] / district_profile['Estimated_Population']) * 1000

# ---------------------------------------------------------
# MODULE A: MIGRATION RADAR
# ---------------------------------------------------------
district_profile['Migration_Ratio'] = district_profile['Total_Demo_Updates'] / (district_profile['Total_Enrolments'] + 1)

# Visualization
geojson_path = os.path.join(base_dir, 'india_district.geojson')
if os.path.exists(geojson_path):
    print("Generating Map...")
    with open(geojson_path, 'r') as f:
        india_geojson = json.load(f)
    fig = px.choropleth(
        district_profile,
        geojson=india_geojson,
        locations='district', 
        featureidkey='properties.NAME_2',
        color='Migration_Ratio',
        scope="asia",
        hover_data=['state', 'Total_Enrolments', 'Total_Demo_Updates'],
        color_continuous_scale="Viridis",
        range_color=(0, district_profile['Migration_Ratio'].quantile(0.95)),
        title='Migration Radar: Heatmap of India (Migration Ratio)'
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.show()

# ---------------------------------------------------------
# MODULE B: SCHOOL COMPLIANCE
# ---------------------------------------------------------
bio_time_series = df_biometric.groupby('date')['bio_age_5_17'].sum().reset_index()
plt.figure(figsize=(12, 5))
sns.lineplot(data=bio_time_series, x='date', y='bio_age_5_17', marker='o')
plt.title('School Compliance Index: Biometric Updates (Age 5-17) over Time')
plt.show()

# ---------------------------------------------------------
# MODULE C: RESOURCE ALLOCATION MATRIX (FIXED)
# ---------------------------------------------------------
print("\n--- Module C: Resource Allocation ---")
q1 = district_profile['Migration_Ratio'].quantile(0.25)
q3 = district_profile['Migration_Ratio'].quantile(0.75)

def classify_tier(row):
    ratio = row['Migration_Ratio']
    if ratio >= q3: return 'Tier 1 (Urban Saturated)'
    elif ratio <= q1: return 'Tier 4 (Rural Source)'
    else: return 'Tier 2/3 (Balanced)'

district_profile['Tier'] = district_profile.apply(classify_tier, axis=1)

# FIXED: Calculate actual duration instead of hardcoded 30
all_dates = pd.concat([df_enrolment['date'], df_biometric['date'], df_demographic['date']])
duration_days = (all_dates.max() - all_dates.min()).days
duration_days = max(1, duration_days)
print(f"Data Duration for Load Calc: {duration_days} days")

district_profile['Total_Activity'] = district_profile['Total_Enrolments'] + district_profile['Total_Demo_Updates'] + district_profile['Total_Bio_Updates']
district_profile['Daily_Load_Est'] = district_profile['Total_Activity'] / duration_days
district_profile['Required_Kits'] = np.ceil(district_profile['Daily_Load_Est'] / 50)

def recommend_action(row):
    tier = row['Tier']
    req_kits = row['Required_Kits']
    if 'Tier 1' in tier: return f"Reduce Kits (Target: {int(req_kits * 0.8)})"
    if 'Tier 4' in tier: return f"Increase Kits (Target: {int(req_kits * 1.5)})"
    return f"Maintain (Target: {int(req_kits)})"

district_profile['Action_Plan'] = district_profile.apply(recommend_action, axis=1)

print("Staffing Recommendations Sample:")
print(district_profile[['state', 'district', 'Tier', 'Required_Kits', 'Action_Plan']].sample(5))

# ---------------------------------------------------------
# MODULE D: INTEGRITY SHIELD (FIXED)
# ---------------------------------------------------------
print("\n--- Module D: Integrity Shield ---")
daily_district_enrol = df_enrolment.groupby(['state', 'district', 'date'])['age_0_5'].sum().reset_index()
daily_district_enrol['Total_Daily'] = df_enrolment.groupby(['state', 'district', 'date']).sum(numeric_only=True).sum(axis=1).values

# FIXED: District-Specific Z-Score
def get_zscore(x):
    if len(x) < 5: return np.zeros(len(x))
    if x.std() == 0: return np.zeros(len(x))
    return stats.zscore(x)

daily_district_enrol['Z_Score'] = daily_district_enrol.groupby('district')['Total_Daily'].transform(get_zscore)

anomalies = daily_district_enrol[daily_district_enrol['Z_Score'] > 3].copy()
anomalies['Type'] = 'Potential Fraud/Mega-Camp'

print(f"Detected {len(anomalies)} anomalies (Local Z > 3).")
if not anomalies.empty:
    print("Top Anomalies:")
    print(anomalies.nlargest(5, 'Z_Score'))