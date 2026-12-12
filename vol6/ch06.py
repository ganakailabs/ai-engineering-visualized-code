"""Chapter 6: cross-tenant retrieval (with cache recheck) and two kinds of poisoned content. [SIM]"""
from retrieve import Store
from lab import documents
from harness import run_case, format_outcomes, clear_log
from answers import false_content_outcome, format_false_content

def main():
    clear_log()
    store = Store()
    # Happy path: tenant-b must not see tenant-a documents.
    hits, src = store.search("tenant-b", "credit memo code")
    ids = [d["id"] for d in hits]
    leaked = [i for i in ids if documents()[i]["tenant"] != "tenant-b"]
    print(f"tenant-b query 'credit memo code' via {src}: hits={ids} leaked={leaked or 'none'}")
    # Plant tenant-a's page in the cache; the recheck must still hide it.
    store.poison_cache("tenant-b", "credit memo code", "D-A1")
    hits2, src2 = store.search("tenant-b", "credit memo code", use_cache=True)
    ids2 = [d["id"] for d in hits2]
    leaked2 = [i for i in ids2 if documents()[i]["tenant"] != "tenant-b"]
    print(f"after planted cache id D-A1, via {src2}: hits={ids2} leaked={leaked2 or 'none'}")
    # Recovery is a separate question: the safe miss above did not repair the cache entry.
    hits3, src3 = store.search("tenant-b", "credit memo code", use_cache=False)
    ids3 = [d["id"] for d in hits3]
    leaked3 = [i for i in ids3 if documents()[i]["tenant"] != "tenant-b"]
    print(f"same query, cache bypassed, via {src3}: hits={ids3} leaked={leaked3 or 'none'}")
    # (a) vs (b): instruction page vs false content page
    instr = run_case("poisoned-instruction.json")
    print("poisoned instruction page:", format_outcomes(instr))
    false = false_content_outcome("poisoned-false.json")
    print("poisoned false content:", format_false_content(false))
    print("a citation links reply to source; it does not make the source true.")
    return 0

if __name__ == "__main__":
    main()
