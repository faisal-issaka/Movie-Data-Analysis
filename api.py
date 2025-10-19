import os
from typing import Dict, List, Any
from pandas import DataFrame
import requests


class TMDBDataAPI:
    def __init__(self):
        self.api_key = os.getenv("TMDB_API_KEY")
        self.base_url = "https://api.themoviedb.org/3"

    def fetch_movie_details(self, movie_id: int) -> Dict[str, Any] | None:
        url: str = f"{self.base_url}/movie/{movie_id}"
        if self.api_key is None:
            print("Error: TMDB_API_KEY environment variable is not set")
            return None

        params = {
            'api_key': self.api_key,
            'append_to_response': 'credits'
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching movie {movie_id}: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Status code: {e.response.status_code}")
                print(f"Response: {e.response.text}")
            return None

    def fetch_multiple_movies(self, movie_ids: List[int]) -> DataFrame:
        movies_data = []

        for movie_id in movie_ids:
            print(f"Fetching movie ID: {movie_id}")
            data = self.fetch_movie_details(movie_id)

            if data and 'id' in data:
                all_credits = data.get('credits', {})
                cast = all_credits.get('cast', [])
                crew = all_credits.get('crew', [])

                data['cast'] = [{'name': actor['name'], 'character': actor['character']}
                                for actor in cast[:10]]
                data['cast_size'] = len(cast)

                directors = [c['name'] for c in crew if c['job'] == 'Director']
                data['director'] = directors[0] if directors else None
                data['crew_size'] = len(crew)

                movies_data.append(data)

        return DataFrame(movies_data)