import base64
import csv
import hashlib
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = REPOSITORY_ROOT / "notebooks" / "traveltide_customer_segmentation.ipynb"
METRICS_PATH = REPOSITORY_ROOT / "results" / "metrics.json"
CONSISTENCY_PATH = REPOSITORY_ROOT / "results" / "consistency_report.json"

SOURCE_NOTEBOOK_SHA256 = "9586f1a6e2ddf87afdd5df5df80b3f1fb1ac28a48f66eb90a3ddf6197a38c732"
SOURCE_CODE_SHA256 = "9a8851884291e488f5872fc3aad3c09c288bc167d4d37f7310b8c63622815816"
RETAINED_CELLS_SHA256 = "0d17135f1aff26f85fc335277bbee199010f64825a2251958d0c5518fab710e6"
SOURCE_METADATA_SHA256 = "1551452e009ea0994a8004a903a7b6110e48ecd11830452377ccb6d700734cc0"

PUBLIC_PDF_HASHES = {
    "presentation/TravelTide_Rewards_Presentation.pdf":
        "7219143afc0c4dc12ccf7ab317ddbfe1ca7fd63af8bf3c0ce7cb2fea7060b49d",
    "docs/Projektzusammenfassung_TravelTide.pdf":
        "18dbcebd38002ebd4c5386e08d283d73cfb3a571f568180f899bcb3f9295b3d6",
    "docs/README_TravelTide_Bonusprogramm.pdf":
        "191acb12496c4a2ac38b942cdb57403f24e29091505e17062d6df899baf4ad69",
}


def source_text(cell):
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else str(source)


def output_text(output):
    values = []
    if "text" in output:
        value = output["text"]
        values.append("".join(value) if isinstance(value, list) else str(value))
    for mime, value in output.get("data", {}).items():
        if mime.startswith("text/") or mime == "application/json":
            values.append("".join(value) if isinstance(value, list) else str(value))
    return "\n".join(values)


def decoded_text_values(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from decoded_text_values(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from decoded_text_values(item)


def canonical_hash(value):
    payload = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_tree_files():
    for parent, directories, filenames in REPOSITORY_ROOT.walk():
        if parent == REPOSITORY_ROOT:
            directories[:] = [
                name for name in directories
                if name not in {".git", ".venv"} and not name.startswith(".venv.")
            ]
        for name in filenames:
            yield parent / name


class PortfolioRepositoryContractTests(unittest.TestCase):
    def load_notebook(self):
        return json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))

    def load_metrics(self):
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))

    def load_consistency_report(self):
        return json.loads(CONSISTENCY_PATH.read_text(encoding="utf-8"))

    def test_required_public_artifacts_exist(self):
        required = {
            ".gitattributes",
            ".gitignore",
            "README.md",
            ".python-version",
            "pyproject.toml",
            "uv.lock",
            "data/README.md",
            "docs/Projektzusammenfassung_TravelTide.pdf",
            "docs/README_TravelTide_Bonusprogramm.pdf",
            "presentation/TravelTide_Rewards_Presentation.pdf",
            "notebooks/traveltide_customer_segmentation.ipynb",
            "results/cluster_summary.csv",
            "results/consistency_report.json",
            "results/metrics.json",
            "results/model_parameters.json",
            "results/model_selection.csv",
            "results/model_selection_inertia.png",
            "results/model_selection_silhouette.png",
            "results/pca_explained_variance.png",
            "tests/test_repository_contract.py",
        }
        existing = {
            path.relative_to(REPOSITORY_ROOT).as_posix()
            for path in public_tree_files()
            if not path.name.startswith(".tmp")
        }
        self.assertTrue(required.issubset(existing), required - existing)

    def test_notebook_is_valid_complete_and_retains_the_evaluated_outputs(self):
        notebook = self.load_notebook()
        cells = notebook["cells"]
        code_cells = [cell for cell in cells if cell.get("cell_type") == "code"]
        outputs = [output for cell in code_cells for output in cell.get("outputs", [])]

        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(len(cells), 248)
        self.assertEqual(len(code_cells), 110)
        self.assertEqual(sum(cell.get("cell_type") == "markdown" for cell in cells), 138)
        self.assertEqual(
            [cell.get("execution_count") for cell in code_cells],
            list(range(1, 111)),
        )
        self.assertEqual(sum(bool(cell.get("outputs")) for cell in code_cells), 93)
        self.assertEqual(len(outputs), 176)
        self.assertEqual(sum("image/png" in output.get("data", {}) for output in outputs), 32)
        self.assertEqual(
            sum("application/javascript" in output.get("data", {}) for output in outputs),
            16,
        )
        self.assertEqual(
            sum(
                output.get("output_type") == "stream" and output.get("name") == "stderr"
                for output in outputs
            ),
            1,
        )
        self.assertEqual(sum(output.get("output_type") == "error" for output in outputs), 0)
        self.assertEqual(sum("data:image/" in source_text(cell) for cell in cells), 3)

    def test_only_the_connection_cell_differs_from_the_evaluated_notebook(self):
        notebook = self.load_notebook()
        metrics = self.load_metrics()
        retained_cells = [
            cell for index, cell in enumerate(notebook["cells"]) if index != 17
        ]
        retained_hash = canonical_hash(retained_cells)
        metadata_hash = canonical_hash(notebook.get("metadata", {}))

        self.assertEqual(retained_hash, RETAINED_CELLS_SHA256)
        self.assertEqual(metadata_hash, SOURCE_METADATA_SHA256)
        self.assertEqual(metrics["provenance"]["retained_cells_sha256"], retained_hash)
        self.assertEqual(metrics["provenance"]["source_notebook_sha256"], SOURCE_NOTEBOOK_SHA256)
        self.assertEqual(metrics["provenance"]["source_code_sources_sha256"], SOURCE_CODE_SHA256)
        self.assertEqual(metrics["publication_sanitization"]["changed_cell_indexes"], [17])
        self.assertEqual(metrics["publication_sanitization"]["cleared_output_cells"], [])
        self.assertEqual(notebook["cells"][17].get("execution_count"), 3)
        self.assertEqual(len(notebook["cells"][17].get("outputs", [])), 1)

    def test_public_notebook_hashes_are_traceable(self):
        notebook = self.load_notebook()
        metrics = self.load_metrics()
        code_sources = [
            source_text(cell)
            for cell in notebook["cells"]
            if cell.get("cell_type") == "code"
        ]
        public_code_hash = hashlib.sha256("\x1e".join(code_sources).encode("utf-8")).hexdigest()

        self.assertEqual(metrics["provenance"]["public_code_sources_sha256"], public_code_hash)
        self.assertEqual(metrics["provenance"]["public_notebook_sha256"], file_hash(NOTEBOOK_PATH))
        self.assertNotEqual(public_code_hash, SOURCE_CODE_SHA256)
        self.assertFalse(metrics["provenance"]["model_reproduced"])

    def test_connection_cell_uses_environment_configuration_without_literals(self):
        notebook = self.load_notebook()
        source = source_text(notebook["cells"][17])
        saved_output = "\n".join(
            output_text(output) for output in notebook["cells"][17].get("outputs", [])
        )

        for variable in (
            "TT_DB_USER",
            "TT_DB_HOST",
            "TT_DB_NAME",
            "TT_DB_PASSWORD",
            "TT_DB_SSLMODE",
        ):
            self.assertIn(variable, source)
        self.assertIn("URL.create", source)
        self.assertNotRegex(source, r"(?i)postgres(?:ql)?://[^\s]+")
        self.assertNotRegex(source, r"(?im)^\s*(?:password|host|user|db)\s*=\s*['\"][^'\"]+['\"]")
        self.assertNotRegex(source, r"(?i)[a-z0-9-]+\.(?:neon\.tech|amazonaws\.com)")
        self.assertNotRegex(saved_output, r"(?i)(?:postgres(?:ql)?|https?)://")

    def test_public_text_contains_no_known_secret_shapes_or_private_course_links(self):
        scan_paths = [
            REPOSITORY_ROOT / ".gitattributes",
            REPOSITORY_ROOT / ".gitignore",
            REPOSITORY_ROOT / "README.md",
            REPOSITORY_ROOT / ".python-version",
            REPOSITORY_ROOT / "pyproject.toml",
            REPOSITORY_ROOT / "uv.lock",
            REPOSITORY_ROOT / "data" / "README.md",
            NOTEBOOK_PATH,
            *sorted((REPOSITORY_ROOT / "results").glob("*.json")),
            *sorted((REPOSITORY_ROOT / "results").glob("*.csv")),
        ]
        patterns = {
            "credential URL": r"(?i)postgres(?:ql)?://[^:\s]+:[^@\s]+@",
            "literal password": r"(?im)^\s*(?:password|api[_-]?key|token|secret)\s*=\s*['\"][^'\"]{4,}['\"]",
            "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
            "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
            "private key": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            "private course link": r"(?i)(?:drive\.google\.com|notion\.so)",
        }
        findings = []
        for path in scan_paths:
            if path == NOTEBOOK_PATH:
                content = "\n".join(decoded_text_values(self.load_notebook()))
            else:
                content = path.read_text(encoding="utf-8", errors="replace")
            for rule, pattern in patterns.items():
                if re.search(pattern, content):
                    findings.append((path.name, rule))
        self.assertEqual(findings, [])

    def test_final_documents_are_byte_identical_to_the_approved_sources(self):
        actual = {
            relative_path: file_hash(REPOSITORY_ROOT / relative_path)
            for relative_path in PUBLIC_PDF_HASHES
        }
        self.assertEqual(actual, PUBLIC_PDF_HASHES)
        self.assertEqual(self.load_metrics()["approved_artifacts"], PUBLIC_PDF_HASHES)

    def test_model_selection_metrics_match_the_saved_notebook_output(self):
        expected = [
            (3, 0.194, 103385),
            (4, 0.135, 95424),
            (5, 0.142, 89983),
            (6, 0.117, 85146),
            (7, 0.113, 82239),
            (8, 0.119, 79700),
            (9, 0.122, 77485),
            (10, 0.123, 75197),
        ]
        with (REPOSITORY_ROOT / "results" / "model_selection.csv").open(
            encoding="utf-8", newline=""
        ) as handle:
            rows = list(csv.DictReader(handle))
        actual = [
            (int(row["k"]), float(row["silhouette_score"]), int(row["inertia"]))
            for row in rows
        ]
        self.assertEqual(actual, expected)

        selection = self.load_metrics()["model_selection"]
        self.assertEqual(selection["best_k_by_silhouette"], 3)
        self.assertEqual(selection["selected_k_for_business_analysis"], 5)
        self.assertEqual(selection["best_silhouette_score"], 0.194)
        self.assertEqual(selection["selected_silhouette_score"], 0.142)

        notebook_output = "\n".join(
            output_text(output)
            for output in self.load_notebook()["cells"][221].get("outputs", [])
        )
        output_rows = [
            (int(k), float(score), int(inertia))
            for k, score, inertia in re.findall(
                r"k=(\d+): Silhouette=([0-9.]+), Inertia=(\d+)", notebook_output
            )
        ]
        self.assertEqual(output_rows, expected)

    def test_cluster_summary_is_aggregated_and_mathematically_consistent(self):
        expected_counts = {0: 1183, 1: 451, 2: 1718, 3: 2560, 4: 86}
        with (REPOSITORY_ROOT / "results" / "cluster_summary.csv").open(
            encoding="utf-8", newline=""
        ) as handle:
            rows = list(csv.DictReader(handle))

        actual_counts = {int(row["cluster"]): int(row["count"]) for row in rows}
        self.assertEqual(actual_counts, expected_counts)
        self.assertEqual(sum(actual_counts.values()), 5998)
        for row in rows:
            cluster = int(row["cluster"])
            self.assertAlmostEqual(
                float(row["share"]),
                expected_counts[cluster] / 5998,
                places=12,
            )

        metric_counts = {
            int(row["cluster"]): int(row["count"])
            for row in self.load_metrics()["selected_model"]["cluster_sizes"]
        }
        self.assertEqual(metric_counts, expected_counts)

        notebook_output = "\n".join(
            output_text(output)
            for output in self.load_notebook()["cells"][224].get("outputs", [])
        )
        output_counts = {
            int(cluster): int(count)
            for cluster, count in re.findall(r"(?m)^\s*(\d+)\s+(\d+)\s*$", notebook_output)
        }
        self.assertEqual(output_counts, expected_counts)

    def test_phase_7_exports_prove_notebook_and_perk_consistency(self):
        report = self.load_consistency_report()
        expected_counts = {"0": 1183, "1": 451, "2": 1718, "3": 2560, "4": 86}
        expected_upstream = {
            "session_base_Phase_7.csv": {
                "rows": 49211,
                "columns": 41,
                "sha256": "80f45e1520712b151df048cf73f260d0c4761a82420a15eeff89385ae040dd18",
            },
            "df_session_clean_Phase_7.csv": {
                "rows": 49211,
                "columns": 42,
                "sha256": "b4e8c5cf3e98ff96030863333c7e77981a8d557cd74f5c2d1f8ad274ed2bdf65",
            },
            "not_canceled_trips_Phase_7.csv": {
                "rows": 15489,
                "columns": 42,
                "sha256": "f4ca39229a6b95f8c9a23b83daa731a2d10f01af411721cf7f45db6cf52b691e",
            },
            "df_nights_problem_Phase_7.csv": {
                "rows": 1335,
                "columns": 7,
                "sha256": "c0a4d75a12bb95904c3ac47041157af3af8b82794c323bcce1702210dfb46fa1",
            },
        }

        self.assertEqual(report["status"], "consistent_with_phase7_exports")
        self.assertEqual(report["notebook_saved_output"]["cluster_counts"], expected_counts)
        self.assertEqual(report["phase7_user_segments"]["rows"], 5998)
        self.assertEqual(report["phase7_user_segments"]["unique_users"], 5998)
        self.assertEqual(
            report["phase7_user_segments"]["sha256"],
            "c73fd526ead8f6ca3121b3ba1f9930dfbd0ccccfe9405baee6c069822983c8a8",
        )
        self.assertEqual(
            report["phase7_user_perks"]["sha256"],
            "0fe3d7947c373199f52b24f388e7843c6d8de31eb56419793814c25964391a3c",
        )
        self.assertEqual(report["phase7_user_base"]["rows"], 5998)
        self.assertEqual(report["phase7_user_base"]["unique_users"], 5998)
        self.assertEqual(report["phase7_user_base"]["columns"], 34)
        self.assertEqual(
            report["phase7_user_base"]["sha256"],
            "08e506f95366e7db138ed67737698d6c0f9cf250d6830e6cfb1cf18993b2afc2",
        )
        self.assertEqual(report["phase7_upstream_exports"], expected_upstream)
        self.assertEqual(report["phase7_user_segments"]["cluster_counts"], expected_counts)
        self.assertEqual(report["phase7_user_perks"]["cluster_counts"], expected_counts)
        self.assertEqual(report["checks"]["exports_have_same_user_ids"], True)
        self.assertEqual(report["checks"]["user_base_has_same_user_ids"], True)
        self.assertEqual(report["checks"]["exports_have_same_cluster_assignment"], True)
        self.assertEqual(report["checks"]["notebook_matches_phase7_exports"], True)
        self.assertEqual(report["checks"]["perk_mapping_matches_all_rows"], True)
        self.assertEqual(report["checks"]["cluster_profiles_match_notebook_output"], True)
        self.assertEqual(report["checks"]["complete_phase7_export_chain_documented"], True)
        self.assertEqual(
            self.load_metrics()["provenance"]["phase7_session_base_sha256"],
            expected_upstream["session_base_Phase_7.csv"]["sha256"],
        )
        self.assertEqual(
            self.load_metrics()["provenance"]["phase7_clean_sessions_sha256"],
            expected_upstream["df_session_clean_Phase_7.csv"]["sha256"],
        )
        self.assertEqual(
            self.load_metrics()["provenance"]["phase7_not_canceled_trips_sha256"],
            expected_upstream["not_canceled_trips_Phase_7.csv"]["sha256"],
        )
        self.assertEqual(
            self.load_metrics()["provenance"]["phase7_nights_problem_sha256"],
            expected_upstream["df_nights_problem_Phase_7.csv"]["sha256"],
        )
        self.assertTrue(self.load_metrics()["selected_model"]["perk_labels_validated"])
        self.assertFalse(report["publication_decision"]["row_level_exports_published"])

    def test_result_files_are_valid_and_contain_only_aggregates(self):
        for path in sorted((REPOSITORY_ROOT / "results").glob("*.json")):
            json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((REPOSITORY_ROOT / "results").glob("*.csv")):
            with path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
            self.assertGreaterEqual(len(rows), 2, path.name)
            self.assertLessEqual(len(rows), 10, path.name)
            self.assertNotIn("user_id", [value.lower() for value in rows[0]], path.name)
        for path in sorted((REPOSITORY_ROOT / "results").glob("*.png")):
            self.assertTrue(path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), path.name)

    def test_published_result_graphics_match_the_saved_notebook_outputs(self):
        notebook = self.load_notebook()

        def png_outputs(cell_index):
            return [
                base64.b64decode("".join(output["data"]["image/png"]))
                for output in notebook["cells"][cell_index].get("outputs", [])
                if "image/png" in output.get("data", {})
            ]

        self.assertEqual(
            (REPOSITORY_ROOT / "results" / "pca_explained_variance.png").read_bytes(),
            png_outputs(217)[0],
        )
        silhouette, inertia = png_outputs(222)
        self.assertEqual(
            (REPOSITORY_ROOT / "results" / "model_selection_silhouette.png").read_bytes(),
            silhouette,
        )
        self.assertEqual(
            (REPOSITORY_ROOT / "results" / "model_selection_inertia.png").read_bytes(),
            inertia,
        )

    def test_public_tree_excludes_private_and_row_level_source_artifacts(self):
        forbidden_names = {
            "Bewertung_TravelTide.txt",
            "Mastery_Projekt_Original.zip",
            "Mastery_Projekt_Final_Learning_Journey.ipynb",
            "df_nights_problem.csv",
            "df_nights_problem_Phase_7.csv",
            "df_session_clean.csv",
            "df_session_clean_Phase_7.csv",
            "not_canceled_trips.csv",
            "not_canceled_trips_Phase_7.csv",
            "session_base.csv",
            "session_base_Phase_7.csv",
            "user_base.csv",
            "user_perks_final.csv",
            "user_perks_final_Phase_7.csv",
            "user_segments.csv",
            "user_segments_Phase_7.csv",
        }
        files = list(public_tree_files())
        published_names = {path.name for path in files}

        self.assertTrue(forbidden_names.isdisjoint(published_names))
        self.assertEqual(
            [path.name for path in (REPOSITORY_ROOT / "data").glob("*") if path.is_file()],
            ["README.md"],
        )
        self.assertEqual(
            {path.relative_to(REPOSITORY_ROOT).as_posix() for path in files if path.suffix.lower() == ".pdf"},
            set(PUBLIC_PDF_HASHES),
        )
        self.assertEqual([path for path in files if path.suffix.lower() == ".zip"], [])

    def test_local_readme_links_resolve_to_public_files(self):
        readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        raw_targets = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", readme)
        local_targets = []
        for raw_target in raw_targets:
            target = raw_target.strip().split("#", 1)[0]
            if not target or re.match(r"^(?:https?://|mailto:)", target):
                continue
            local_targets.append(unquote(target))

        self.assertGreater(len(local_targets), 0)
        missing = [
            target for target in local_targets if not (REPOSITORY_ROOT / target).exists()
        ]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
