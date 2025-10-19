
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler

STANDARD_FEATURES = [
    "HKA_deg","mLDFA_deg","MPTA_deg","JLCA_deg",
    "PCA_deg","TEA_deg","Femoral_Version_deg",
    "PTS_medial_deg","PTS_lateral_deg",
    "Medial_Femoral_Condyle_AP_mm","Lateral_Femoral_Condyle_AP_mm",
    "Medial_Tibial_Plateau_ML_mm","Lateral_Tibial_Plateau_ML_mm",
    "Intercondylar_Notch_Width_mm","Trochlear_Groove_Depth_mm",
    "Neck_Shaft_Angle_deg","Femoral_Head_Diameter_mm",
    "Tibial_Torsion_deg","Femoral_Torsion_Distal_deg",
    "Distal_Femoral_Valgus_Cut_Target_deg","Posterior_Condylar_Offset_mm",
    "Joint_Line_Height_mm","Patellar_Tendon_Offset_mm",
    "PCA_vs_PEA_deg","TEA_vs_APA_deg",
    "Medial_Posterior_Condylar_Offset_mm","Lateral_Posterior_Condylar_Offset_mm"
]

DEFAULT_THRESHOLDS = {
    "HKA_varus_cutoff_deg": -3.0,
    "HKA_valgus_cutoff_deg": 3.0,
    "PTS_medial_high_deg": 5.0,
    "PTS_lateral_high_deg": 5.0,
    "Femoral_Anteversion_high_deg": 20.0,
    "Flat_coronal_window_deg": 1.0
}

def rule_based_classify(row, thr=DEFAULT_THRESHOLDS):
    HKA = row.get("HKA_deg", np.nan)
    PTSm = row.get("PTS_medial_deg", np.nan)
    PTSl = row.get("PTS_lateral_deg", np.nan)
    ante = row.get("Femoral_Version_deg", np.nan)

    if pd.notna(HKA) and HKA <= thr["HKA_varus_cutoff_deg"]:
        if pd.notna(PTSm) and PTSm >= thr["PTS_medial_high_deg"]:
            return "Type1", {"reason": "varus with ↑ medial PTS"}
        return "Type1", {"reason": "varus alignment"}

    if pd.notna(HKA) and HKA >= thr["HKA_valgus_cutoff_deg"]:
        if (pd.notna(PTSl) and PTSl >= thr["PTS_lateral_high_deg"]) or (pd.notna(ante) and ante >= thr["Femoral_Anteversion_high_deg"]):
            return "Type3", {"reason": "valgus with ↑ lateral PTS / anteversion"}
        return "Type3", {"reason": "valgus alignment"}

    if pd.notna(HKA) and abs(HKA) <= thr["Flat_coronal_window_deg"]:
        if (pd.notna(PTSm) and PTSm <= 2.0) and (pd.notna(PTSl) and PTSl <= 2.0):
            return "Type4", {"reason": "near-neutral coronal with flat slopes"}

    return "Type2", {"reason": "neutral/wild-type"}

def centroid_match(row_df, centroids_df):
    feat_cols = [c for c in row_df.columns if c in centroids_df.columns]
    scaler = StandardScaler()
    combo = pd.concat([row_df[feat_cols], centroids_df[feat_cols]], ignore_index=True)
    combo = combo.fillna(combo.mean())
    scaler.fit(combo)
    Xz = scaler.transform(row_df[feat_cols].fillna(row_df[feat_cols].mean()))
    Cz = scaler.transform(centroids_df[feat_cols].fillna(centroids_df[feat_cols].mean()))
    import numpy as np
    dists = np.linalg.norm(Xz[:, None, :] - Cz[None, :, :], axis=2)[0]
    idx = int(dists.argmin())
    return f"Type{idx+1}", {f"Dist_Type{i+1}": float(d) for i, d in enumerate(dists)}

def classify(features: dict, centroids_df=None):
    row = {k: features.get(k, np.nan) for k in STANDARD_FEATURES}
    df = pd.DataFrame([row])
    if centroids_df is not None and not centroids_df.empty:
        try:
            label, info = centroid_match(df, centroids_df)
            return label, {"strategy": "centroid", **info}
        except Exception:
            pass
    label, info = rule_based_classify(row)
    info["strategy"] = "rules"
    return label, info
