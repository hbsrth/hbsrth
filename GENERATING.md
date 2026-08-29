# Regenerating the profile

Install the pinned dependency and run the deterministic generator from the repository root:

```powershell
python -m pip install -r requirements.txt
python tools/profile_experience.py
python -m unittest tests.test_profile_experience -v
```

The generator replaces the five cinematic GIFs in `assets/` and rebuilds the root `README.md`. Commit both the source and generated artifacts together.
