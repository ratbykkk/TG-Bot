import logging

logger = logging.getLogger(__name__)

import json

file_path = "data.json"

def get_films():
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        logger.info ("File was read:")
    return data

if __name__ == "__main__":
    print(get_films())

    import json

def get_films():
     
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def make_json_backup(all_films):
    
    pass

file_path = "data.json"

def add_film(new_film: dict) -> None:
    """
    Add film data to 'data.json'
    """
    all_films = get_films()
    all_films.append(new_film)
    make_json_backup(all_films)
    
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(all_films, file, indent=4)

