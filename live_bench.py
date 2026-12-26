import re
import struct
import time
import unicodedata
from pathlib import Path

AKSHARA_RE = re.compile(
    r"(?:[\u0915-\u0939\u0958-\u095F]\u094D)*"
    r"[\u0904-\u0939\u0958-\u0961]"
    r"[\u093A-\u094F\u0951-\u0957\u0962-\u0963\u0900-\u0903\u1CD0-\u1CFF]*"
)

def run_live_benchmark(path: Path, iterations: int = 10000):
    text = path.read_text(encoding="utf-8")
    utf8_bytes = text.encode("utf-8")

    # Tokenize into alternating (non-akshara, akshara) lossless stream
    tokens = []
    pos = 0
    for m in AKSHARA_RE.finditer(text):
        if m.start() > pos:
            tokens.append(("LIT", text[pos:m.start()]))
        tokens.append(("AK", m.group(0)))
        pos = m.end()
    if pos < len(text):
        tokens.append(("LIT", text[pos:]))

    # Build 16-bit Akshara symbol table
    unique_ak = sorted({val for kind, val in tokens if kind == "AK"})
    ak_to_id = {ak: i + 1 for i, ak in enumerate(unique_ak)}
    id_to_ak = {i + 1: ak for i, ak in enumerate(unique_ak)}

    # Encode only Devanagari aksharas to fixed 16-bit vs their raw UTF-8 bytes
    ak_only_utf8 = sum(len(val.encode("utf-8")) for kind, val in tokens if kind == "AK")
    ak_only_packed = sum(2 for kind, _ in tokens if kind == "AK")
    ak_count = sum(1 for kind, _ in tokens if kind == "AK")

    # Lossless round-trip verification (10,000 iterations for stable CPU timing)
    t0 = time.perf_counter()
    for _ in range(iterations):
        packed = [ak_to_id[val] for kind, val in tokens if kind == "AK"]
        raw_bin = struct.pack(f"<{len(packed)}H", *packed)
    t1 = time.perf_counter()

    for _ in range(iterations):
        unpacked_ids = struct.unpack(f"<{len(packed)}H", raw_bin)
        decoded_ak = [id_to_ak[i] for i in unpacked_ids]
    t2 = time.perf_counter()

    # Exact string equality check
    rebuilt = []
    ak_iter = iter(decoded_ak)
    for kind, val in tokens:
        rebuilt.append(next(ak_iter) if kind == "AK" else val)
    rebuilt_text = "".join(rebuilt)
    assert rebuilt_text == text, "ROUND-TRIP MISMATCH!"
    assert unicodedata.is_normalized("NFC", rebuilt_text), "NFC VIOLATION!"

    cr = ak_only_utf8 / ak_only_packed
    savings_pct = (1 - (ak_only_packed / ak_only_utf8)) * 100
    enc_ms = ((t1 - t0) / iterations) * 1000
    dec_ms = ((t2 - t1) / iterations) * 1000
    ak_per_sec = (ak_count * iterations) / (t1 - t0)

    print("=== VEERBHADRA VQARS 1.0 LIVE BENCHMARK ===")
    print(f"Corpus:                  {path.name} ({len(utf8_bytes)} total UTF-8 bytes)")
    print(f"Unique Aksharas (Dict):  {len(unique_ak)}")
    print(f"Total Aksharas Packed:   {ak_count}")
    print(f"Akshara UTF-8 Size:      {ak_only_utf8} bytes")
    print(f"Akshara-16 Packed Size:  {ak_only_packed} bytes (2 bytes/akshara)")
    print(f"MEASURED Compression:    {cr:.2f}x ({savings_pct:.1f}% reduction)")
    print(f"Round-Trip Lossless:     PASS (0 byte loss, NFC verified)")
    print(f"Encode Latency (avg):    {enc_ms:.4f} ms / corpus")
    print(f"Decode Latency (avg):    {dec_ms:.4f} ms / corpus")
    print(f"Encode Throughput:       {ak_per_sec:,.0f} aksharas/sec")

if __name__ == "__main__":
    run_live_benchmark(Path("Bhagavadgita_Devanagari.txt"))
