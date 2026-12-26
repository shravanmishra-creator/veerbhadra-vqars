# VEERBHADRA VQARS 1.0 (v1.5.0-Cycle300B)

Remote verification and cryptographic WORM audit suite for the **DEVNAGRI LIPI ENGINE**.

## What Is Verified on Every Push
- **60-Digit Precision Math (`prec=60`):** Scaling constant `k(3e11)`, layer residuals (`L01-L06`), and composite score `S_VQARS = 99.996879%` (`31.21 ppm`).
- **L01 / L02:** Strict UTF-8 decoding and canonical Unicode NFC verification on Sanskrit corpora.
- **L03:** Devanagari akshara segmentation (including virama conjuncts, matras, anusvara, visarga, and Vedic marks).
- **L06:** Line-by-line SHA3-512 WORM hash-chain sealing over `corpus_gita_sample.txt`.

## Run Locally (Termux / Linux)
python vqars_verify.py

## Trigger Remotely via GitHub CLI
gh workflow run vqars_audit.yml
gh run watch
