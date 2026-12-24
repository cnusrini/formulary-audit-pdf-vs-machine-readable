# SPDX-License-Identifier: Apache-2.0
"""Optional rx-arrow 0.1.0 bundle membership check before a normalized audit.

Install rx-arrow separately; it is not a formulary-audit runtime dependency.
A bundle lookup establishes membership in that bundle, not clinical correctness.
"""

import argparse
from pathlib import Path

from formulary_audit import Audit
from formulary_audit.io.loaders import InputError, load_tables
from formulary_audit.io.validate import validate_tables
from formulary_audit.reports.output import write_audit, write_json


def audit_with_rx_arrow(folder: Path, bundle: Path, out: Path) -> None:
    from rx_arrow import RxGraph
    from rx_arrow.exceptions import ConceptNotFoundError

    if out.exists():
        raise InputError(f"Destination exists: {out}; choose a new directory")
    tables, hashes = load_tables(folder)
    validate_tables(tables)
    identifiers = sorted(
        {
            row["rxnorm_id"]
            for source in ("src_pdf", "src_json", "src_policy")
            for row in tables[source]
            if row["rxnorm_id"] is not None
        }
    )
    concepts = []
    missing = []
    with RxGraph.load(bundle) as graph:
        manifest = graph.manifest
        for identifier in identifiers:
            try:
                concept = graph.lookup(identifier)
            except ConceptNotFoundError:
                missing.append(identifier)
                continue
            # lookup also accepts names; require an exact RxCUI identity here.
            if concept.rxcui != identifier:
                raise InputError(f"Bundle returned a different identifier for {identifier}")
            concepts.append(concept.model_dump())
    if missing:
        raise InputError(f"IDs absent from the selected RxNorm bundle: {', '.join(missing)}")
    with Audit.from_dir(folder) as audit:
        if audit.metadata["input_sha256"] != hashes:
            raise InputError("Inputs changed after terminology checking; retry with stable inputs")
        write_audit(audit, out)
    write_json(
        out / "rx-arrow-validation.json",
        {"bundle_manifest": manifest, "input_sha256": hashes, "concepts": concepts},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    audit_with_rx_arrow(args.folder, args.bundle, args.out)
