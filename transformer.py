from pandas import DataFrame, isna, to_numeric, to_datetime
from numpy import nan

def clean_movie_data(df: DataFrame) -> DataFrame:

    df = df.copy()

    # 1. Drop irrelevant columns
    cols_to_drop = ['adult', 'imdb_id', 'original_title', 'video', 'homepage',
                    'backdrop_path', 'credits']
    df = df.drop(columns=[col for col in cols_to_drop if col in df.columns], errors='ignore')

    # 2-3. Extract and clean JSON-like columns

    # Collection name
    def extract_collection(x):
        if isinstance(x, str):
            try:
                import ast
                x = ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return None

        if x is None or (hasattr(x, '__len__') and len(x) == 0):
            return None

        if isinstance(x, dict):
            return x.get('name')
        return None

    if 'belongs_to_collection' not in df.columns:
        df['belongs_to_collection'] = None

    df['belongs_to_collection'] = df['belongs_to_collection'].apply(extract_collection)

    # Genre names
    def extract_genres(x):
        if isinstance(x, str):
            try:
                import ast
                x = ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return None

        if x is None or (hasattr(x, '__len__') and len(x) == 0):
            return None

        if isinstance(x, list):
            return '|'.join([str(g.get('name', '')) for g in x if isinstance(g, dict) and 'name' in g])
        return None

    df['genres'] = df['genres'].apply(extract_genres)

    # Spoken languages
    def extract_languages(x):
        if isinstance(x, str):
            try:
                import ast
                x = ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return None

        if x is None or (hasattr(x, '__len__') and len(x) == 0):
            return None

        if isinstance(x, list):
            return '|'.join(
                [str(lang.get('english_name', '')) for lang in x if isinstance(lang, dict) and 'english_name' in lang])
        return None

    df['spoken_languages'] = df['spoken_languages'].apply(extract_languages)

    # Production countries
    def extract_countries(x):
        if isinstance(x, str):
            try:
                import ast
                x = ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return None

        if x is None or (hasattr(x, '__len__') and len(x) == 0):
            return None

        if isinstance(x, list):
            return '|'.join([str(c.get('name', '')) for c in x if isinstance(c, dict) and 'name' in c])
        return None

    df['production_countries'] = df['production_countries'].apply(extract_countries)

    # Production companies
    def extract_companies(x):
        if isinstance(x, str):
            try:
                import ast
                x = ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return None

        if x is None or (hasattr(x, '__len__') and len(x) == 0):
            return None

        if isinstance(x, list):
            return '|'.join([str(c.get('name', '')) for c in x if isinstance(c, dict) and 'name' in c])
        return None

    df['production_companies'] = df['production_companies'].apply(extract_companies)

    # 5. Convert datatypes
    df['budget'] = to_numeric(df['budget'], errors='coerce')
    df['revenue'] = to_numeric(df['revenue'], errors='coerce')
    df['id'] = to_numeric(df['id'], errors='coerce')
    df['popularity'] = to_numeric(df['popularity'], errors='coerce')
    df['runtime'] = to_numeric(df['runtime'], errors='coerce')
    df['vote_count'] = to_numeric(df['vote_count'], errors='coerce')
    df['vote_average'] = to_numeric(df['vote_average'], errors='coerce')
    df['release_date'] = to_datetime(df['release_date'], errors='coerce')

    # 6. Replace unrealistic values
    # Budget/Revenue = 0 → NaN
    df.loc[df['budget'] == 0, 'budget'] = nan
    df.loc[df['revenue'] == 0, 'revenue'] = nan
    df.loc[df['runtime'] == 0, 'runtime'] = nan

    # Convert to millions USD
    df['budget_musd'] = df['budget'] / 1_000_000
    df['revenue_musd'] = df['revenue'] / 1_000_000

    # Handle vote_count = 0
    df.loc[df['vote_count'] == 0, 'vote_average'] = nan

    # Replace placeholders in text fields
    df['overview'] = df['overview'].replace(['No Data', 'N/A', ''], nan)
    df['tagline'] = df['tagline'].replace(['No Data', 'N/A', ''], nan)

    # 7. Remove duplicates and unknown id/title
    df = df.drop_duplicates(subset=['id'], keep='first')
    df = df.dropna(subset=['id', 'title'])

    # 8. Keep rows with at least 10 non-NaN values
    df = df[df.notna().sum(axis=1) >= 10]

    # 9. Filter only 'Released' movies
    if 'status' in df.columns:
        df = df[df['status'] == 'Released']
        df = df.drop(columns=['status'])

    # 10. Reorder columns
    desired_order = [
        'id', 'title', 'tagline', 'release_date', 'genres', 'belongs_to_collection',
        'original_language', 'budget_musd', 'revenue_musd', 'production_companies',
        'production_countries', 'vote_count', 'vote_average', 'popularity', 'runtime',
        'overview', 'spoken_languages', 'poster_path', 'cast', 'cast_size',
        'director', 'crew_size'
    ]

    # Only keep columns that exist
    available_cols = [col for col in desired_order if col in df.columns]
    df = df[available_cols]

    # 11. Reset index
    df = df.reset_index(drop=True)

    return df
