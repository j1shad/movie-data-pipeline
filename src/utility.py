import requests
import pandas as pd
import os
import json
import logging
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
from typing import List, Optional, Dict, Any
from requests.exceptions import RequestException

# Logging is configured in main.py, so we just get the logger
logger = logging.getLogger('movie_pipeline')

def fetch_movie_data(movie_ids: List[int], api_key: str, max_retries: int = 3) -> List[Dict[str, Any]]:
    """Fetches movie data from The Movie Database API for given movie IDs."""
    all_movies_data = []
    for movie_id in movie_ids:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&append_to_response=credits"
        for attempt in range(max_retries):
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                all_movies_data.append(response.json())
                logger.info(f"Successfully fetched data for movie ID {movie_id}")
                break
            except RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for movie ID {movie_id}: {e}")
                if attempt + 1 == max_retries:
                    logger.error(f"Movie ID {movie_id} could not be reached after {max_retries} attempts")
                    continue
    return all_movies_data