import re
import json
from pathlib import Path
from typing import Dict, Any, Iterable, Tuple, Optional

import pandas as pd
import numpy as np


# ----------------------------
# Helpers to parse CSV taxonomy
# ----------------------------

_LAYER_MAP = {
    "1": "L1",
    "23": "L23",
    "4": "L4",
    "5": "L5",
    "6": "L6",
}



def _extract_layer_and_marker(pop_name: str, ei: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """
    Parse the layer and marker from pop_name of the form:
      e23Rorb, e5Rbp4, i23Sst, i6Pvalb, i23_5HT3Ar, etc.
    We accept either concatenated or underscore-separated formats.
    """
    if not isinstance(pop_name, str) or len(pop_name) < 2:
        return None, None

    # Strip the leading ei letter if present; prefer explicit `ei` column for robustness
    p = pop_name
    if ei in {"e", "i"} and p and p[0] in {"e", "i"}:
        p = p[1:]  # remove the first char (e/i)

    # Now expect "<layer><marker>" or "<layer>_<marker>"
    m = re.match(r"^(?P<layer>23|1|4|5|6)[_\-]?(?P<marker>.*)$", p)
    if not m:
        return None, None

    layer_raw = m.group("layer")
    marker = m.group("marker").strip()

    layer = _LAYER_MAP.get(layer_raw)
    if not marker:
        marker = None

    return layer, marker


def _csv_row_to_target_mclasses(ei: str, layer: Optional[str], marker: Optional[str]) -> Iterable[str]:
    """
    Convert one CSV row's ei/layer/marker into one or more target `mclass` values
    according to your spec:

    - Excitatory: collapse all subtypes to L{layer}_EXC
    - Inhibitory Sst: L{layer}_Sst
    - Inhibitory Pvalb: L{layer}_Pvalb
    - Inhibitory 5HT3Ar: both L{layer}_Vip and L{layer}_Lamp5 (same model)
    """
    if not layer:
        return []  # cannot map without layer

    if ei == "e":
        yield f"{layer}_EXC"
        return

    if ei == "i" and isinstance(marker, str):
        if marker == 'Htr3a':
            yield f"{layer}_Vip"
            yield f"{layer}_Lamp5"
        else:
            yield f"{layer}_{marker}"
    # If inhibitory but unknown marker, we can't assign; return empty iterator


def build_mclass_to_json_lookup(df: str) -> Dict[str, str]:
    """
    Build a mapping { mclass -> params_file JSON filename } using v1_node_types(1).csv.
    If multiple rows map to the same mclass, the first occurrence is kept.
    """

    required_cols = {"ei", "pop_name", "params_file"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    mclass_to_json: Dict[str, str] = {}

    for _, row in df.iterrows():
        ei = str(row["ei"]).strip().lower() if pd.notna(row["ei"]) else None
        pop_name = str(row["pop_name"]).strip() if pd.notna(row["pop_name"]) else None
        dyn = str(row["params_file"]).strip() if pd.notna(row["params_file"]) else None

        if not ei or not pop_name or not dyn:
            continue
 
        layer, marker = _extract_layer_and_marker(pop_name, ei)

        for mclass in _csv_row_to_target_mclasses(ei, layer, marker):
            # Keep the first mapping we find (stable preference)
            if mclass not in mclass_to_json:
                mclass_to_json[mclass] = []
            mclass_to_json[mclass].append(dyn)

    return mclass_to_json


# ----------------------------
# JSON cache loader
# ----------------------------

def load_json_params_cached(json_filenames: Iterable[str], base_dir: str = ".") -> Dict[str, Dict[str, Any]]:
    """
    Load JSON parameter files once and cache them.
    Returns { params_file filename -> dict }
    """
    cache: Dict[str, Dict[str, Any]] = {}
    for fn in set(json_filenames):
        path = Path(base_dir) / fn
        if not path.exists():
            # Be permissive: skip missing files but warn.
            print(f"[WARN] params_file file not found: {path}")
            continue
        try:
            with open(path, "r") as f:
                cache[fn] = json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load JSON {path}: {e}")
    return cache


# ----------------------------
# Main entry point
# ----------------------------

def replace_glif_params_with_node_types(
    neuron_df: pd.DataFrame,
    node_types_csv_path: str,
    json_base_dir: str = ".",
    mclass_col: str = "mclass",
    node_id_col: str = "node_id",
) -> pd.DataFrame:
    """
    Given a DataFrame with columns:
      - mclass (e.g., L23_EXC, L4_Sst, L5_Pvalb, L6_Vip, L1_Lamp5, ...)
      - node_id
      - plus any existing GLIF parameter columns (which will be overwritten)
    produce a new DataFrame where parameter columns are replaced by those from
    the correct JSON file, determined by v1_node_types(1).csv.

    Notes:
      - Excitatory subtypes in CSV are collapsed to L{layer}_EXC.
      - CSV '5HT3Ar' inhibitory models are used for BOTH Vip and Lamp5 mclasses.
      - Layer '23' in CSV maps to 'L23' mclass layer.
      - Missing JSON files are warned and rows using them will NOT be updated with params.
    """
    if mclass_col not in neuron_df.columns or node_id_col not in neuron_df.columns:
        raise ValueError(f"Input neuron_df must contain columns '{mclass_col}' and '{node_id_col}'")

    # 1) Build mapping from CSV taxonomy to your mclass
    node_types = df = pd.read_csv(node_types_csv_path, delimiter=" ")
    mclass_to_json = build_mclass_to_json_lookup(node_types)

    # 2) Load JSONs once (cache)
    json_cache = load_json_params_cached(node_types['params_file'], base_dir=json_base_dir)

    # 3) Apply params to rows
    rows_out = []
    for _, row in neuron_df.iterrows():
        mclass_val = row[mclass_col]
        out_row = row.to_dict()
        dyn_fn = mclass_to_json.get(mclass_val)
        dyn_fn = np.random.choice(dyn_fn)
        if not dyn_fn:
            # No mapping found — leave row as-is but warn.
            print(f"[WARN] No params_file mapping for mclass '{mclass_val}'")
            rows_out.append(out_row)
            continue

        params = json_cache.get(dyn_fn)
        if params is None:
            # JSON not loaded (missing or failed) — leave as-is but warn.
            print(f"[WARN] No JSON params loaded for file '{dyn_fn}' (mclass '{mclass_val}')")
            rows_out.append(out_row)
            continue

        # Overwrite/insert all parameter keys from JSON
        for k, v in params.items():
            out_row[k] = v

        # Optionally track which file was used
        out_row["_params_file"] = dyn_fn

        rows_out.append(out_row)

    return pd.DataFrame(rows_out)


# ----------------------------
# Example usage (remove or adapt)
# ----------------------------
if __name__ == "__main__":
    # Example neuron table (replace with your actual DataFrame)
    import bluepysnap as bp
    import sys
    neurons = bp.Circuit(sys.argv[1]).nodes['VISp_neurons'].get()
    neurons['node_id'] = neurons.index
    neurons['rheobase'] = (neurons['V_th'] - neurons['E_L']) * neurons['g_m']
    ogr = neurons.groupby('mclass')
    #print(pd.DataFrame({'min': ogr.min(), 'mean': ogr.mean(), 'max': ogr.max()}))
    # Paths
    csv_path = "billeh_files/glif_node_types.csv"
    json_dir = "billeh_files/"          

    # Replace parameters
    out = replace_glif_params_with_node_types(neurons, csv_path, json_base_dir=json_dir)

    # Show result
    print(out.head())
    out['rheobase'] = (out['V_th'] - out['E_L']) * out['g_m']

    plotspath = Path("ephys-compared-to-allen")
    plotspath.mkdir(exist_ok=True)
    out_grouped = out.groupby('mclass')
    import matplotlib.pyplot as plt
    for mc, data in ogr:
        outres =  out_grouped.get_group(mc)
        if mc == 'L4_EXC':
            import pdb; pdb.set_trace()
        plt.clf()
        # TODO: axis labels
        plt.hist(data['rheobase'], label='database', density=True)
        plt.hist(outres['rheobase'], alpha=0.8, label='billeh2020', density=True)
        plt.xlabel('rheobase (pA)')
        plt.legend()
        plt.savefig(plotspath / f'Ith_{mc}.png')
        plt.clf()
        plt.hist(data['C_m'], label='database', density=True)
        plt.hist(outres['C_m'], alpha=0.8, label='billeh2020', density=True)
        plt.xlabel('capacitance (pF)')
        plt.legend()
        plt.savefig(plotspath / f'C_m{mc}.png')
        plt.clf()
        plt.hist(data['V_th'], label='database', density=True)
        plt.hist(outres['V_th'], alpha=0.8, label='billeh2020', density=True)
        plt.xlabel('threshold potential (mV)')
        plt.legend()
        plt.savefig(plotspath / f'V_th{mc}.png')
        plt.clf()
        plt.hist(data['E_L'], label='database', density=True)
        plt.hist(outres['E_L'], alpha=0.8, label='billeh2020', density=True)
        plt.legend()
        plt.xlabel('resting potential (mV)')
        plt.savefig(plotspath / f'V_l{mc}.png')

    #ogr = out.groupby('mclass')['rheobase']
    #print(pd.DataFrame({'min': ogr.min(), 'mean': ogr.mean(), 'max': ogr.max()}))
    from sonata_writer import write_sonata
    write_sonata.write_nodes({'VISp_neurons': out}, 'Allenlike.h5')