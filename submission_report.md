# Aadhar Insights - Project Submission

## 1. Problem Statement and Approach

**Problem Statement:**
Aadhaar generates massive volumes of transactional logs (enrolments, biometric updates, demographic changes). Currently, this data is primarily used for system diagnostics (server load, success rates). There is a missed opportunity to utilize this data as a "digital proxy" for real-time societal trends, such as internal migration, education adherence, and administrative efficiency.

**Approach:**
We propose "Aadhar Insights," a data-science framework that transforms static logs into dynamic governance intelligence. Instead of just counting "how many updates happened," we analyze "why they happened" and "where they are moving." Our approach revolves around four key pillars:
1.  **Migration Tracking:** Using the ratio of demographic updates (address changes) to fresh enrolments to identify migration corridors.
2.  **Education Monitoring:** Analyzing seasonality in biometric updates for the 5-17 age group to check compliance with academic calendars.
3.  **Resource Optimization:** Moving from volume-based to value-based resource allocation using saturation density metrics.
4.  **Fraud Detection:** Implementing statistical anomaly detection (Z-Scores) to identify high-throughput events that deviate from natural patterns.

---

## 2. Datasets Used

The analysis integrates UIDAI provided datasets with external public datasets for normalization and visualization.

*   **Primary Datasets (UIDAI Provided):**
    *   **Demographic Updates:** (`api_data_aadhar_demographic`)
        *   Columns: `date`, `state`, `district`, `pincode`, `demo_age_5_17`, `demo_age_17_`
    *   **Biometric Updates:** (`api_data_aadhar_biometric`)
        *   Columns: `date`, `state`, `district`, `pincode`, `bio_age_5_17`, `bio_age_17_`
    *   **Enrolments:** (`api_data_aadhar_enrolment`)
        *   Columns: `date`, `state`, `district`, `pincode`, `age_0_5`, `age_5_17`, `age_18_greater`

*   **Secondary Datasets:**
    *   **Census 2011 Data:** Used for normalizing metrics by population (`Enrolment_Density`).
    *   **India District GeoJSON:** Used for geospatial visualization (Choropleth mapping).

---

## 3. Methodology

**1. Data Cleaning & Preprocessing:**
*   **Artifact Removal:** Rows with invalid or non-numeric `pincode` values were filtered out to ensure geospatial accuracy.
*   **Sanitization:** Negative values (system errors) were clamped to zero.
*   **Date Parsing:** All datasets were standardized to datetime objects for time-series analysis.

**2. Data Aggregation:**
*   **Temporal:** Data was aggregated daily to create time-series profiles for trend detection.
*   **Spatial:** Data was grouped by `State` and `District` to create a "Master District Profile," merging all three primary sources.

**3. Metric Engineering:**
*   **Migration Ratio:** Defined as `Total Demographic Updates / Total New Enrolments`. A high ratio indicates an inflow of existing members (Migration Magnet), while a low ratio indicates purely natural growth (Source Region).
*   **Compliance Index:** A temporal analysis of biometric updates for the 5-17 age bracket, checking for correlation with the April-June academic admission cycle.
*   **Saturation Index:** Calculated as `Total Activity / District Population`.
*   **Z-Score (Integrity):** Calculated per district based on daily historical variance to detect statistical anomalies.

---

## 4. Data Analysis and Visualisation (with Code)

### Module A: The "Migration Radar"
**Finding:** Urban hubs exhibit a disproportionately high number of demographic updates compared to fresh enrolments, validating the hypothesis that address changes are a proxy for migration.
**Visualization:** A Choropleth map of India highlighting migration hotspots.

**Code:**
```python
# Compute Migration Ratio
district_profile['Migration_Ratio'] = district_profile['Total_Demo_Updates'] / (district_profile['Total_Enrolments'] + 1)

# Visualization
fig = px.choropleth(
    district_profile,
    geojson=india_geojson,
    locations='district',
    featureidkey='properties.NAME_2',
    color='Migration_Ratio',
    scope="asia",
    title='Migration Radar: Heatmap of India'
)
```

### Module B: School Compliance Index
**Finding:** Biometric updates for children (5-17) show distinct seasonality. deviations from this pattern can indicate regions where school admission mandates are not being strictly enforced.
**Visualization:** Time-series line plot of daily biometric updates.

**Code:**
```python
# Seasonality Check
bio_time_series = df_biometric.groupby('date')['bio_age_5_17'].sum().reset_index()
sns.lineplot(data=bio_time_series, x='date', y='bio_age_5_17')
```

### Module C: Resource Allocation Matrix
**Finding:** Many districts with high raw volume are actually "saturated" (Tier 1) relative to their population. Resources should be diverted to "Underserved" (Tier 4) regions where density is low but population is high.
**Visualization:** Scatter plot of Enrolment Density vs. Update Density, color-coded by allocated Tier.

**Code:**
```python
# Tiered Classification Logic
def classify_tier(row):
    ratio = row['Migration_Ratio']
    if ratio >= q3: return 'Tier 1 (Urban Saturated)'
    elif ratio <= q1: return 'Tier 4 (Rural Source)'
    else: return 'Tier 2/3 (Balanced)'

district_profile['Tier'] = district_profile.apply(classify_tier, axis=1)
```

### Module D: Integrity Shield
**Finding:** By applying Z-Score analysis localized to each district's history, we successfully isolated specific dates where enrolment spikes were statistically impossible (Z > 3), flagging potential operator fraud or unauthorized "Mega-Camps."

**Code:**
```python
# Localized Z-Score Calculation
def safe_zscore(x):
    if x.std(ddof=0) == 0: return np.zeros_like(x)
    return (x - x.mean()) / x.std(ddof=0)

daily_district['Z_Score'] = daily_district.groupby(['state', 'district'])['Total'].transform(safe_zscore)
anomalies = daily_district[daily_district['Z_Score'] > 3]
```
