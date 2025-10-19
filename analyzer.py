from pandas import DataFrame, Series, isna


class MovieKPIAnalyzer:
    """Analyze movie performance with various KPIs"""

    def __init__(self, df: DataFrame):
        self.df = df.copy()
        # Calculate derived metrics
        self.df['profit_musd'] = self.df['revenue_musd'] - self.df['budget_musd']
        self.df['roi'] = self.df['revenue_musd'] / self.df['budget_musd']

    def rank_movies(self, metric: str, ascending: bool = False,
                    filter_condition: Series = None, top_n: int = 10) -> DataFrame:
        """
        User-defined function to rank movies by any metric

        Parameters:
        - metric: Column name to rank by
        - ascending: Sort order (False = highest first)
        - filter_condition: Boolean series to filter data
        - top_n: Number of top results to return
        """
        df_filtered = self.df.copy()

        if filter_condition is not None:
            df_filtered = df_filtered[filter_condition]

        # Remove NaN values for the metric
        df_filtered = df_filtered.dropna(subset=[metric])

        # Sort and return top N
        result = df_filtered.sort_values(by=metric, ascending=ascending).head(top_n)

        return result[['title', 'release_date', metric, 'genres', 'director']]

    def analyze_best_worst(self):
        """Identify best and worst performing movies"""

        print("\n" + "=" * 80)
        print("MOVIE PERFORMANCE RANKINGS")
        print("=" * 80)

        # Highest Revenue
        print("\n1. HIGHEST REVENUE MOVIES:")
        print(self.rank_movies('revenue_musd', ascending=False, top_n=5))

        # Highest Budget
        print("\n2. HIGHEST BUDGET MOVIES:")
        print(self.rank_movies('budget_musd', ascending=False, top_n=5))

        # Highest Profit
        print("\n3. HIGHEST PROFIT MOVIES:")
        print(self.rank_movies('profit_musd', ascending=False, top_n=5))

        # Lowest Profit
        print("\n4. LOWEST PROFIT MOVIES:")
        print(self.rank_movies('profit_musd', ascending=True, top_n=5))

        # Highest ROI (Budget >= 10M)
        print("\n5. HIGHEST ROI MOVIES (Budget >= $10M):")
        high_budget = self.df['budget_musd'] >= 10
        print(self.rank_movies('roi', ascending=False, filter_condition=high_budget, top_n=5))

        # Lowest ROI (Budget >= 10M)
        print("\n6. LOWEST ROI MOVIES (Budget >= $10M):")
        print(self.rank_movies('roi', ascending=True, filter_condition=high_budget, top_n=5))

        # Most Voted
        print("\n7. MOST VOTED MOVIES:")
        print(self.rank_movies('vote_count', ascending=False, top_n=5))

        # Highest Rated (>= 10 votes)
        print("\n8. HIGHEST RATED MOVIES (≥10 votes):")
        min_votes = self.df['vote_count'] >= 10
        print(self.rank_movies('vote_average', ascending=False, filter_condition=min_votes, top_n=5))

        # Lowest Rated (>= 10 votes)
        print("\n9. LOWEST RATED MOVIES (≥10 votes):")
        print(self.rank_movies('vote_average', ascending=True, filter_condition=min_votes, top_n=5))

        # Most Popular
        print("\n10. MOST POPULAR MOVIES:")
        print(self.rank_movies('popularity', ascending=False, top_n=5))

    def advanced_search(self):
        """Advanced filtering and search queries"""

        print("\n" + "=" * 80)
        print("ADVANCED MOVIE SEARCH")
        print("=" * 80)

        # Search 1: Best-rated Sci-Fi Action movies with Bruce Willis
        print("\n1. Best-rated Science Fiction Action movies starring Bruce Willis:")

        # Filter conditions
        has_scifi = self.df['genres'].fillna('').str.contains('Science Fiction', case=False)
        has_action = self.df['genres'].fillna('').str.contains('Action', case=False)

        # Check cast for Bruce Willis
        def has_actor(cast_list, actor_name):
            if cast_list is None or (isinstance(cast_list, (list, str)) and not cast_list):
                return False
            if isinstance(cast_list, str):
                try:
                    import ast
                    cast_list = ast.literal_eval(cast_list)
                except (ValueError, SyntaxError):
                    return False
            if isinstance(cast_list, list):
                return any(
                    isinstance(actor, dict) and
                    'name' in actor and
                    actor_name.lower() in actor['name'].lower()
                    for actor in cast_list
                )
            return False

        has_willis = self.df['cast'].apply(lambda x: has_actor(x, 'Bruce Willis'))

        search1 = self.df[has_scifi & has_action & has_willis].sort_values(
            'vote_average', ascending=False
        )[['title', 'vote_average', 'genres', 'cast', 'release_date']]

        print(search1 if not search1.empty else "No movies found matching criteria")

        # Search 2: Uma Thurman + Quentin Tarantino movies
        print("\n2. Movies starring Uma Thurman, directed by Quentin Tarantino:")

        has_thurman = self.df['cast'].apply(lambda x: has_actor(x, 'Uma Thurman'))
        has_tarantino = self.df['director'].fillna('').str.contains('Quentin Tarantino', case=False)

        search2 = self.df[has_thurman & has_tarantino].sort_values(
            'runtime', ascending=True
        )[['title', 'runtime', 'director', 'cast', 'release_date']]

        print(search2 if not search2.empty else "No movies found matching criteria")

    def franchise_analysis(self):
        """Compare franchise vs standalone movie performance"""

        print("\n" + "=" * 80)
        print("FRANCHISE VS STANDALONE ANALYSIS")
        print("=" * 80)

        # Create franchise indicator
        self.df['is_franchise'] = self.df['belongs_to_collection'].notna()

        # Group by franchise status
        comparison = self.df.groupby('is_franchise').agg({
            'revenue_musd': 'mean',
            'roi': 'median',
            'budget_musd': 'mean',
            'popularity': 'mean',
            'vote_average': 'mean'
        }).round(2)

        comparison.index = ['Standalone', 'Franchise']
        comparison.columns = ['Mean Revenue ($M)', 'Median ROI', 'Mean Budget ($M)',
                              'Mean Popularity', 'Mean Rating']

        print("\n", comparison)

        return comparison

    def franchise_rankings(self):
        """Find most successful franchises"""

        print("\n" + "=" * 80)
        print("MOST SUCCESSFUL FRANCHISES")
        print("=" * 80)

        # Filter franchise movies only
        franchise_df = self.df[self.df['belongs_to_collection'].notna()].copy()

        if franchise_df.empty:
            print("No franchise movies found in dataset")
            return

        # Group by collection
        franchise_stats = franchise_df.groupby('belongs_to_collection').agg({
            'title': 'count',
            'budget_musd': ['sum', 'mean'],
            'revenue_musd': ['sum', 'mean'],
            'vote_average': 'mean'
        }).round(2)

        # Flatten column names
        franchise_stats.columns = ['Movie Count', 'Total Budget ($M)', 'Mean Budget ($M)',
                                   'Total Revenue ($M)', 'Mean Revenue ($M)', 'Mean Rating']

        # Sort by total revenue
        franchise_stats = franchise_stats.sort_values('Total Revenue ($M)', ascending=False)

        print("\n", franchise_stats)

        return franchise_stats

    def director_rankings(self):
        """Find most successful directors"""

        print("\n" + "=" * 80)
        print("MOST SUCCESSFUL DIRECTORS")
        print("=" * 80)

        # Filter movies with directors
        director_df = self.df[self.df['director'].notna()].copy()

        if director_df.empty:
            print("No director information found in dataset")
            return

        # Group by director
        director_stats = director_df.groupby('director').agg({
            'title': 'count',
            'revenue_musd': 'sum',
            'vote_average': 'mean'
        }).round(2)

        director_stats.columns = ['Movie Count', 'Total Revenue ($M)', 'Mean Rating']

        # Sort by total revenue
        director_stats = director_stats.sort_values('Total Revenue ($M)', ascending=False)

        print("\n", director_stats.head(10))

        return director_stats
