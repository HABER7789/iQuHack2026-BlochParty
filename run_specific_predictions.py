import json
import pandas as pd
import joblib
import numpy as np
from feature_ext import extract_features
from pathlib import Path

def main():
    # Load Models & Features
    rf_thresh = joblib.load('models/rf_threshold.joblib')
    rf_time = joblib.load('models/rf_runtime.joblib')
    feat_cols = joblib.load('models/feature_cols.joblib')
    feat_cols_r = joblib.load('models/feature_cols_runtime.joblib')
    
    # Define the Requests
    # Block 1: Predict Threshold (Standard)
    block1 = [
        "graphstate_indep_qiskit_30.qasm",
        "pricingcall_indep_qiskit_25.qasm",
        "qnn_indep_qiskit_30.qasm",
        "shor_9_4_indep_qiskit_18.qasm"
    ]
    
    # Block 2: Predict Duration (Forced Thresholds)
    block2 = [
        ("graphstate_indep_qiskit_30.qasm", 16),
        ("pricingcall_indep_qiskit_25.qasm", 4),
        ("qnn_indep_qiskit_30.qasm", 32),
        ("shor_9_4_indep_qiskit_18.qasm", 16)
    ]
    
    print("--- 1. PREDICT THRESHOLD (Standard) ---")
    for fname in block1:
        res = predict(fname, forced_thresh=None, 
                      models=(rf_thresh, rf_time), cols=(feat_cols, feat_cols_r))
        print(f"{fname:<35} | Pred Thresh: {res['thresh']}")

    print("\n--- 2. PREDICT DURATION (Forced Thresholds) ---")
    for fname, forced_t in block2:
        res = predict(fname, forced_thresh=forced_t, 
                      models=(rf_thresh, rf_time), cols=(feat_cols, feat_cols_r))
        print(f"{fname:<35} | Forced Thresh: {forced_t:<3} | Pred Time: {res['time']:.4f}s")
        

def predict(filename, forced_thresh, models, cols):
    rf_t, rf_r = models
    c_t, c_r = cols
    
    path = Path("circuitsQR") / filename
    if not path.exists(): return {"thresh": "ERR", "time": 0}
    
    feats = extract_features(path)
    if not feats: return {"thresh": "ERR", "time": 0}
    
    # Prepare Vector - CRITICAL: Map feature_ext names to Model names!
    row = {k: v for k,v in feats.items() if k in c_t}
    
    # Mappings from predict.py/train_model.py
    row['n_gates'] = feats['gate_count']
    row['n_qubits'] = feats['num_qubits']
    row['depth'] = feats['depth']
    
    # Add Missing / Computed
    gates = feats.get('gates', {})
    for g, count in gates.items(): row[f'n_{g}'] = count
    
    n_2q = gates.get('cx',0) + gates.get('cz',0) + gates.get('cp',0)
    row['n_2q'] = n_2q
    row['entanglement_density'] = n_2q / feats['num_qubits'] if feats['num_qubits'] else 0
    row['q_depth'] = feats['num_qubits'] * feats['depth']
    row['q_gates'] = feats['num_qubits'] * feats['gate_count']
    
    # Hardware (CPU/Single)
    row['backend_cpu'] = 1
    row['precision_single'] = 1
    
    # Fill 0s
    for c in c_t:
        if c not in row: row[c] = 0
            
    df = pd.DataFrame([row])[c_t]
    
    # Threshold
    if forced_thresh is not None:
        thresh = forced_thresh
    else:
        thresh = int(rf_t.predict(df)[0])
        
    # Runtime
    row_r = row.copy()
    row_r['input_threshold'] = thresh
    for c in c_r:
        if c not in row_r: row_r[c] = 0
    
    df_r = pd.DataFrame([row_r])[c_r]
    log_time = rf_r.predict(df_r)[0]
    time = np.exp(log_time)
    
    return {"thresh": thresh, "time": time}

if __name__ == "__main__":
    main()
