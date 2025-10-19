from pandas import to_datetime, DataFrame
import matplotlib.pyplot as plt


def create_visualizations(df: DataFrame):
    """Create comprehensive visualizations"""

    # Calculate metrics
    df = df.copy()
    df['profit_musd'] = df['revenue_musd'] - df['budget_musd']
    df['roi'] = df['revenue_musd'] / df['budget_musd']
    df['year'] = to_datetime(df['release_date']).dt.year

    # Set style
    plt.style.use('seaborn-v0_8-darkgrid')
    plt.figure(figsize=(18, 12))

    # 1. Revenue vs Budget
    plt.subplot(2, 3, 1)
    df_plot = df.dropna(subset=['budget_musd', 'revenue_musd'])
    plt.scatter(df_plot['budget_musd'], df_plot['revenue_musd'],
                alpha=0.6, s=100, c=df_plot['vote_average'], cmap='viridis')
    plt.xlabel('Budget (Million USD)', fontsize=10)
    plt.ylabel('Revenue (Million USD)', fontsize=10)
    plt.title('Revenue vs Budget Trends', fontsize=12, fontweight='bold')
    plt.colorbar(label='Rating')

    # Add reference line
    max_val = max(df_plot['budget_musd'].max(), df_plot['revenue_musd'].max())
    plt.plot([0, max_val], [0, max_val], 'r--', alpha=0.5, label='Break-even')
    plt.legend()

    # 2. ROI Distribution by Genre
    plt.subplot(2, 3, 2)
    df_roi = df[df['budget_musd'] >= 10].dropna(subset=['roi'])

    # Extract primary genre
    df_roi['primary_genre'] = df_roi['genres'].fillna('Unknown').str.split('|').str[0]
    genre_roi = df_roi.groupby('primary_genre')['roi'].mean().sort_values(ascending=False).head(8)

    genre_roi.plot(kind='bar', color='skyblue', edgecolor='navy')
    plt.xlabel('Genre', fontsize=10)
    plt.ylabel('Mean ROI', fontsize=10)
    plt.title('ROI Distribution by Genre', fontsize=12, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    # 3. Popularity vs Rating
    plt.subplot(2, 3, 3)
    df_pop = df.dropna(subset=['popularity', 'vote_average'])
    plt.scatter(df_pop['popularity'], df_pop['vote_average'],
                alpha=0.6, s=100, c='coral', edgecolors='darkred')
    plt.xlabel('Popularity', fontsize=10)
    plt.ylabel('Average Rating', fontsize=10)
    plt.title('Popularity vs Rating', fontsize=12, fontweight='bold')

    # 4. Yearly Box Office Trends
    ax4 = plt.subplot(2, 3, 4)
    yearly = df.groupby('year').agg({
        'revenue_musd': 'sum',
        'budget_musd': 'sum'
    }).dropna()

    yearly.plot(kind='line', marker='o', linewidth=2, ax=ax4)
    plt.xlabel('Year', fontsize=10)
    plt.ylabel('Total Amount (Million USD)', fontsize=10)
    plt.title('Yearly Box Office Performance', fontsize=12, fontweight='bold')
    plt.legend(['Total Revenue', 'Total Budget'])
    plt.grid(True, alpha=0.3)

    # 5. Franchise vs Standalone
    ax5 = plt.subplot(2, 3, 5)
    df['is_franchise'] = df['belongs_to_collection'].notna()
    franchise_comp = df.groupby('is_franchise').agg({
        'revenue_musd': 'mean',
        'budget_musd': 'mean',
        'popularity': 'mean'
    }).T

    franchise_comp.columns = ['Standalone', 'Franchise']
    franchise_comp.plot(kind='bar', ax=ax5, color=['lightcoral', 'lightgreen'],
                        edgecolor='black', width=0.7)
    plt.xlabel('Metric', fontsize=10)
    plt.ylabel('Mean Value', fontsize=10)
    plt.title('Franchise vs Standalone Comparison', fontsize=12, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.legend()

    # 6. Rating Distribution
    ax6 = plt.subplot(2, 3, 6)
    df['vote_average'].dropna().hist(bins=20, color='purple', alpha=0.7,
                                     edgecolor='black', ax=ax6)
    plt.xlabel('Rating', fontsize=10)
    plt.ylabel('Frequency', fontsize=10)
    plt.title('Rating Distribution', fontsize=12, fontweight='bold')
    plt.axvline(df['vote_average'].mean(), color='red', linestyle='--',
                linewidth=2, label=f'Mean: {df["vote_average"].mean():.2f}')
    plt.legend()

    plt.tight_layout()
    plt.savefig('movie_analysis_visualizations.png', dpi=300, bbox_inches='tight')
    print("\nVisualizations saved as 'movie_analysis_visualizations.png'")
    plt.show()

