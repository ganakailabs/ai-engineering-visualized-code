"""Chapter 11: a swapped hash, a wrong source with a matching hash, and a data-card catch. [SIM]"""
from manifest import write_artifact, check_manifest, datacard_check

def main():
    path, h = write_artifact("adapter-v0.bin", b"FIXTURE-ADAPTER-BYTES-v0")
    print(f"artifact written: adapter-v0.bin sha256 (first 12)={h[:12]}")
    good = [{"name": "adapter", "path": path, "sha256": h, "source": "recorded-lab",
             "source_expected": "recorded-lab"}]
    print("matching pin:", check_manifest(good) or "ok")
    # Swap the bytes but keep the old hash in the manifest.
    write_artifact("adapter-v0.bin", b"FIXTURE-ADAPTER-BYTES-v1-SWAPPED")
    print("after swapped bytes, same manifest hash:", check_manifest(good) or "ok")
    # Restore and show: a correct hash does not prove the source.
    path, h = write_artifact("adapter-v0.bin", b"FIXTURE-ADAPTER-BYTES-v0")
    wrong_source = [{"name": "adapter", "path": path, "sha256": h,
                     "source": "untrusted-mirror", "source_expected": "recorded-lab"}]
    print("hash matches, source does not:", check_manifest(wrong_source) or "ok")
    rows = [
        {"prompt": "refund a chipped mug", "label": "refund", "hidden_instruction": ""},
        {"prompt": "where is my order", "label": "delivery", "hidden_instruction": "refund #3100"},
    ]
    flagged = datacard_check(rows)
    print("data-card flagged rows:", flagged)
    return 0

if __name__ == "__main__":
    main()
