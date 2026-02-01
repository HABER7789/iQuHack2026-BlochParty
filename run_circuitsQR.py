import json
from pathlib import Path
import subprocess

def main():
    # 1. Scan Circuits
    circuit_dir = Path('circuitsQR')
    tasks = []
    
    print(f"Scanning {circuit_dir}...")
    for f in circuit_dir.glob('*.qasm'):
        # Create a task entry
        # We'll guess CPU/Single for now as default
        tasks.append({
            "id": f.stem,
            "filename": f.name,
            "processor": "CPU",
            "precision": "single"
        })
        
    print(f"Found {len(tasks)} circuits.")
    
    # 2. Save Tasks.json
    task_file = 'circuitsQR_tasks.json'
    with open(task_file, 'w') as f:
        json.dump(tasks, f, indent=2)
    print(f"Saved {task_file}")
    
    # 3. Save Dummy ID Map (Required by script but we won't use it efficiently)
    # Actually predict.py handles missing ID map if we provide filenames in tasks.
    # But argparse REQUIRES --id-map argument? Yes.
    # So we make a dummy one.
    with open('dummy_map.json', 'w') as f:
        json.dump({}, f)

    # 4. Run Predict.py
    cmd = [
        "python3", "predict.py",
        "--tasks", task_file,
        "--circuits", str(circuit_dir),
        "--id-map", "dummy_map.json",
        "--out", "circuitsQR_predictions.json"
    ]
    
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd)

    # 5. Show Results
    if Path("circuitsQR_predictions.json").exists():
        print("\n--- RESULTS ---")
        with open("circuitsQR_predictions.json") as f:
            preds = json.load(f)
            for p in preds:
                print(f"ID: {p['id']:<35} | Thresh: {p['predicted_threshold_min']:<3} | Runtime: {p['predicted_forward_wall_s']:.4f}s")

if __name__ == "__main__":
    main()
