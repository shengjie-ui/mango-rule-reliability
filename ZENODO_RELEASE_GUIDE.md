# GitHub Release (`v4.2.0`) & Zenodo Permanent DOI Guide

Follow these 3 steps to mint a permanent, citable Zenodo DOI for the *Agriculture* (MDPI) Data Availability Statement:

1. **Push `repo_v4.2` to GitHub** (`https://github.com/shengjie-ui/mango-rule-reliability`) and verify `python -B run_all.py` passes cleanly.
2. **Connect Zenodo to GitHub (one-time)**:
   - Sign in to [https://zenodo.org](https://zenodo.org) with your GitHub account.
   - Go to **Settings → GitHub**, toggle **`shengjie-ui/mango-rule-reliability`** to **ON**.
3. **Publish GitHub Release `v4.2.0`**:
   - In GitHub, click **Releases → Draft a new release**, set tag `v4.2.0` and title `v4.2.0 — MDPI Agriculture Revision Package (Prompts, 126-Item Index, 5 Samples, A700 27-Source Protocol & DUA)`.
   - Click **Publish release**. Within ~1 minute, Zenodo automatically archives the snapshot and mints a permanent DOI (`10.5281/zenodo.xxxxxxx`).
   - Copy that Zenodo DOI into:
     - `CITATION.cff` (`doi:` field)
     - Main manuscript `v1.4` Data Availability Statement (`【待填：Zenodo永久DOI】`).
