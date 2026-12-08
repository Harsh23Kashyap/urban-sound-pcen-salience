# validate

Written without importing src/ or scripts/.

- `validate_extension.py [run_dir] [out_json]`: refits both classifiers on the saved features and recomputes every reported number; also plants 5 corruptions and checks each is rejected. Takes several minutes.
- `compare_rerun.py`: compares results/rerun-1/ with results/extension/ and writes results/rerun.json.
