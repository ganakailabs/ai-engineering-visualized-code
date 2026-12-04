"""Chapter 13: licence checks on a release folder, and a cost worksheet with your inputs."""
import os
import shutil

import licence

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "runs", "ch13-release")


def main():
    if os.path.exists(D):
        shutil.rmtree(D)
    os.makedirs(D)
    print("empty folder, name 'NorthwindTriage':")
    for w in licence.check_release_folder(D, "NorthwindTriage", distributed=True):
        print("  -", w)
    open(os.path.join(D, "LICENSE"), "w").write("(copy of the Llama 3.2 Community License goes here)\n")
    open(os.path.join(D, "Notice"), "w").write(licence.NOTICE + "\n")
    open(os.path.join(D, "README.md"), "w").write("# Llama-Northwind-Triage\n\nBuilt with Llama\n")
    print("after adding files, name 'Llama-Northwind-Triage-1b-v0':")
    for w in licence.check_release_folder(D, "Llama-Northwind-Triage-1b-v0", distributed=True) or ["ok"]:
        print("  -", w)
    total, missing = licence.worksheet({"train_hours_per_run": None})
    print("worksheet with no inputs: missing", missing)


if __name__ == "__main__":
    main()
