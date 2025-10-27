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

def save_raw_data(all_movies_data: List[Dict[str, Any]], csv_path: str, json_path: str) -> Optional[pd.DataFrame]:
    """Converts movie data to a DataFrame and saves it to CSV and JSON."""
    if not all_movies_data:
        logger.error("No movie data fetched. Skipping save.")
        return None
    try:
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    except OSError as e:
        logger.error(f"Failed to create directory for {csv_path}: {e}")
        return None
    try:
        df = pd.json_normalize(all_movies_data)
    except Exception as e:
        logger.error(f"Failed to normalize movie data: {e}")
        return None
    try:
        df.to_csv(csv_path, index=False)
        df.to_json(json_path, orient='records', indent=4)
        logger.info(f"Saved raw data to {csv_path} and {json_path}")
        return df
    except Exception as e:
        logger.error(f"Failed to save raw data to CSV/JSON: {e}")
        return None

def load_data(csv_path: str, json_path: str) -> Optional[pd.DataFrame]:
    """Loads data from CSV or JSON with fallback mechanism."""
    try:
        dtypes = {'id': 'int32', 'budget': 'float32', 'revenue': 'float32', 'vote_count': 'int32',
                  'vote_average': 'float32', 'popularity': 'float32', 'runtime': 'float32'}
        return pd.read_csv(csv_path, dtype=dtypes, low_memory=False).pipe(
            lambda x: logger.info(f"Loaded data from {csv_path}") or x
        )
    except FileNotFoundError:
        logger.warning(f"CSV not found at {csv_path}. Attempting to load JSON.")
        try:
            return pd.read_json(json_path, dtype=dtypes).pipe(
                lambda x: logger.info(f"Loaded data from {json_path}") or x
            )
        except FileNotFoundError:
            logger.error(f"JSON not found at {json_path}")
            return None
        except Exception as e:
            logger.error(f"Failed to load JSON data: {e}")
            return None
    except pd.errors.EmptyDataError:
        logger.error(f"CSV file at {csv_path} is empty")
        return None
    except Exception as e:
        logger.error(f"Failed to load CSV data: {e}")
        return None