
# Knee Phenotype AI (Mako JSON → Type 1–4)

## Quickstart
1. Python 3.10+
2. `pip install -r requirements.txt`
3. Run: `streamlit run app.py`
4. Upload a Mako plan JSON → get phenotype instantly.
5. (Optional) Upload `centroids.csv` to enable centroid distance classification; otherwise rules are used.

### Mapping your JSON
Edit `mako_parser.py → DEFAULT_MAPPING` to map your JSON field names to the standard features
shown in the app. The parser uses regex on flattened JSON keys and automatically strips units like `°`, `deg`, `mm`.

### Output
- Phenotype (Type1..Type4), strategy used (centroid/rules), and distances (if centroids provided)
- Downloadable CSV

### Validation
- Compare automatic features vs manual measures on 20 known cases (target r > 0.95).
- κ agreement for phenotype vs manual classification (>0.9 target).
