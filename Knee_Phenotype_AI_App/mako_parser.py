
import re

DEFAULT_MAPPING = {
    "HKA_deg": [r"\bHKA\b", r"hip[-_ ]?knee[-_ ]?ankle.*deg"],
    "mLDFA_deg": [r"\bmLDFA\b", r"mechanical.*distal.*femoral.*angle"],
    "MPTA_deg": [r"\bMPTA\b", r"medial.*proximal.*tibial.*angle"],
    "JLCA_deg": [r"\bJLCA\b", r"joint.*line.*convergence.*angle"],
    "PCA_deg": [r"\bPCA\b", r"posterior.*condyl.*axis.*(deg)?"],
    "TEA_deg": [r"\bTEA\b", r"trans[- ]?epicondyl.*axis"],
    "Femoral_Version_deg": [r"femoral.*version", r"anteversion"],
    "PTS_medial_deg": [r"posterior.*tibial.*slope.*med"],
    "PTS_lateral_deg": [r"posterior.*tibial.*slope.*lat"],
    "Medial_Femoral_Condyle_AP_mm": [r"medial.*femoral.*condyle.*AP.*mm"],
    "Lateral_Femoral_Condyle_AP_mm": [r"lateral.*femoral.*condyle.*AP.*mm"],
    "Medial_Tibial_Plateau_ML_mm": [r"medial.*tibial.*plateau.*ML.*mm"],
    "Lateral_Tibial_Plateau_ML_mm": [r"lateral.*tibial.*plateau.*ML.*mm"],
    "Intercondylar_Notch_Width_mm": [r"intercondyl.*notch.*width"],
    "Trochlear_Groove_Depth_mm": [r"trochlear.*groove.*depth"],
    "Neck_Shaft_Angle_deg": [r"neck[-_ ]?shaft.*angle"],
    "Femoral_Head_Diameter_mm": [r"femoral.*head.*diameter"],
    "Tibial_Torsion_deg": [r"tibial.*torsion"],
    "Femoral_Torsion_Distal_deg": [r"distal.*femoral.*torsion|rotation"],
    "Distal_Femoral_Valgus_Cut_Target_deg": [r"distal.*femoral.*valgus.*cut"],
    "Posterior_Condylar_Offset_mm": [r"posterior.*condyl.*offset"],
    "Joint_Line_Height_mm": [r"joint.*line.*height"],
    "Patellar_Tendon_Offset_mm": [r"patellar.*tendon.*offset"],
    "PCA_vs_PEA_deg": [r"PCA.*PEA"],
    "TEA_vs_APA_deg": [r"TEA.*APA"],
    "Medial_Posterior_Condylar_Offset_mm": [r"medial.*posterior.*condyl.*offset"],
    "Lateral_Posterior_Condylar_Offset_mm": [r"lateral.*posterior.*condyl.*offset"],
}

def _flatten_json(obj, prefix=""):
    items = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            items.update(_flatten_json(v, f"{prefix}{k}."))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            items.update(_flatten_json(v, f"{prefix}{i}."))
    else:
        items[prefix[:-1]] = obj
    return items

def _coerce_float(v):
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v)
    s = s.replace("°","").replace("deg","").replace("mm","")
    import re
    m = re.findall(r"[-+]?\d*\.?\d+", s)
    return float(m[0]) if m else None

def parse_mako_json(json_obj, mapping=None):
    mapping = mapping or DEFAULT_MAPPING
    flat = _flatten_json(json_obj)
    norm = {k.lower(): v for k, v in flat.items()}
    out = {}
    import re
    for std_name, patterns in mapping.items():
        val = None
        for pat in patterns:
            rx = re.compile(pat, re.IGNORECASE)
            for k, v in norm.items():
                if rx.search(k):
                    f = _coerce_float(v)
                    if f is not None:
                        val = f
                        break
            if val is not None:
                break
        out[std_name] = val
    return out
