
import streamlit as st
import json, pandas as pd
from phenotype_core import classify, STANDARD_FEATURES
from mako_parser import parse_mako_json

st.set_page_config(page_title="Knee Phenotype AI (Mako JSON → Type 1–4)", layout="centered")
st.title("Knee Phenotype AI")
st.caption("Upload a Mako plan JSON export. The app classifies the knee into Woo et al. phenotypes (Type 1–4).")

uploaded = st.file_uploader("Upload Mako plan JSON", type=["json"])
centroids_file = st.file_uploader("Optional: Centroids CSV (rows: Type1..Type4; columns: standard features)", type=["csv"])

with st.expander("Show expected standard features"):
    st.write(pd.DataFrame({"Feature": STANDARD_FEATURES}))

if uploaded:
    try:
        data = json.loads(uploaded.read().decode("utf-8"))
    except Exception as e:
        st.error(f"Could not read JSON: {e}")
        st.stop()

    features = parse_mako_json(data)
    st.subheader("Parsed Features")
    st.write(pd.DataFrame([features]).T.rename(columns={0:"Value"}))

    centroids_df = None
    if centroids_file:
        try:
            centroids_df = pd.read_csv(centroids_file)
        except Exception as e:
            st.warning(f"Could not read centroids CSV: {e}")

    label, info = classify(features, centroids_df)
    st.markdown(f"### **Phenotype: {label}**")
    st.write("Details:", info)

    res_df = pd.DataFrame([{"Phenotype": label, **features, **info}])
    st.download_button("Download result CSV", res_df.to_csv(index=False).encode("utf-8"), file_name="phenotype_result.csv", mime="text/csv")

st.markdown("---")
st.markdown("Tip: If some values are missing, adjust `mako_parser.py → DEFAULT_MAPPING` to match your JSON keys.")
