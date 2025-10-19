

import pandas as pd
import warnings

from dotenv import load_dotenv

from analyzer import MovieKPIAnalyzer
from api import TMDBDataAPI
from constants import MOVIE_IDS
from transformer import clean_movie_data
from visualizer import create_visualizations

load_dotenv()

warnings.filterwarnings('ignore')

# Set display options
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

# =============================================================================
# API FETCHING
# =============================================================================

# Fetch data
fetcher = TMDBDataAPI()
df_raw = fetcher.fetch_multiple_movies(MOVIE_IDS)

print(f"\nFetched {len(df_raw)} movies")
print(f"Columns: {df_raw.columns.tolist()}")


# =============================================================================
# DATA CLEANING
# =============================================================================

# Apply cleaning
df_clean = clean_movie_data(df_raw)

print("\n" + "=" * 80)
print("DATA CLEANING COMPLETE")
print("=" * 80)
print(f"Shape: {df_clean.shape}")
print("\nFirst few rows:")
print(df_clean.head())
print("\nData types:")
print(df_clean.dtypes)
print("\nMissing values:")
print(df_clean.isnull().sum())


# =============================================================================
# ANALYSIS
# =============================================================================

# Run KPI Analysis
analyzer = MovieKPIAnalyzer(df_clean)
analyzer.analyze_best_worst()
analyzer.advanced_search()
franchise_comp = analyzer.franchise_analysis()
franchise_ranks = analyzer.franchise_rankings()
director_ranks = analyzer.director_rankings()


# =============================================================================
# VISUALIZATION
# =============================================================================


# Create visualizations
create_visualizations(df_clean)

# =============================================================================
# FINAL SUMMARY REPORT
# =============================================================================

print("\n" + "=" * 80)
print("FINAL SUMMARY REPORT")
print("=" * 80)

print(f"""
Dataset Overview:
- Total movies analyzed: {len(df_clean)}
- Date range: {df_clean['release_date'].min()} to {df_clean['release_date'].max()}
- Total revenue: ${df_clean['revenue_musd'].sum():.2f}M
- Total budget: ${df_clean['budget_musd'].sum():.2f}M
- Average rating: {df_clean['vote_average'].mean():.2f}/10

Key Insights:
1. Highest grossing movie: {df_clean.loc[df_clean['revenue_musd'].idxmax(), 'title']}
2. Most profitable movie: {df_clean.loc[(df_clean['revenue_musd'] - df_clean['budget_musd']).idxmax(), 'title']}
3. Highest rated movie: {df_clean.loc[df_clean['vote_average'].idxmax(), 'title']}
4. Most popular movie: {df_clean.loc[df_clean['popularity'].idxmax(), 'title']}

Data Quality:
- Complete records: {df_clean.notna().all(axis=1).sum()} movies
- Missing budget: {df_clean['budget_musd'].isna().sum()} movies
- Missing revenue: {df_clean['revenue_musd'].isna().sum()} movies
""")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)