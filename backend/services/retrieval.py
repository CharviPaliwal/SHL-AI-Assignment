from pathlib import Path
import pickle

import faiss
import numpy as np

from services.catalog import load_catalog
from services.embeddings import embed

BASE_DIR = Path(__file__).parent.parent
CACHE_DIR = BASE_DIR / "data" / "cache"

INDEX_FILE = CACHE_DIR / "index.faiss"
CATALOG_FILE = CACHE_DIR / "catalog.pkl"

CACHE_DIR.mkdir(exist_ok=True)

catalog = load_catalog()


def build_document(item):
    return f"""
    Name: {item.get('name','')}

    Description:
    {item.get('description','')}

    Skills:
    {item.get('keys','')}

    Job Levels:
    {item.get('job_levels_raw','')}

    Languages:
    {item.get('languages_raw','')}

    Duration:
    {item.get('duration','')}
    """


if INDEX_FILE.exists() and CATALOG_FILE.exists():

    index = faiss.read_index(str(INDEX_FILE))

    with open(CATALOG_FILE, "rb") as f:
        catalog = pickle.load(f)

else:

    documents = [build_document(item) for item in catalog]

    embeddings = np.array(
        [embed(doc) for doc in documents],
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    faiss.write_index(index, str(INDEX_FILE))

    with open(CATALOG_FILE, "wb") as f:
        pickle.dump(catalog, f)


def search(query: str, k: int = 5):

    vector = np.array(
        [embed(query)],
        dtype="float32"
    )

    distances, indices = index.search(vector, k)

    results = []

    for idx in indices[0]:

        if idx != -1:

            results.append(catalog[idx])

    return results