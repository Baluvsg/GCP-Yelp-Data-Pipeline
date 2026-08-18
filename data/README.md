# Dataset

This project uses the **Yelp Open Dataset** (the "business" subset), a
public dataset released by Yelp for academic and educational use. It is
**not included in this repository** because Yelp's dataset terms do not
permit redistribution — you need to download it yourself.

## How to get it

1. Go to https://www.yelp.com/dataset and accept Yelp's Dataset License
   Agreement.
2. Download the dataset archive and extract `yelp_academic_dataset_business.json`.
3. Convert it to CSV (or adapt `src/publisher.ipynb` to read JSON directly —
   the original coursework version did have an earlier JSON-based draft;
   see `experiments/pubsub_pub.ipynb`).
4. Place the resulting file where `src/publisher.ipynb` expects it (set the
   `YELP_CSV_PATH` environment variable, default `yelp_academic_dataset_business.csv`).

## Expected columns (business subset)

```
business_id, name, address, city, state, postal_code, latitude, longitude,
stars, review_count, is_open, attributes, categories, hours
```

## Restrictions

Per Yelp's terms, this dataset is for personal, educational, and academic
use only — it may not be used commercially or redistributed. Do not commit
the raw dataset (or any full export of it) to this repository or any public
location.
