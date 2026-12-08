"""Tái lập các ca thực nghiệm trong thư mục tạm, giữ nguyên mã đang làm việc."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ("syntax", "lint", "format", "tests")
CASES = {
    "TC01": (),
    "TC02": ("syntax",),
    "TC03": ("lint",),
    "TC04": ("format",),
    "TC05": ("tests",),
    "TC06": ("lint", "format", "tests"),
}
EXPECTED = {
    "TC01": set(),
    "TC02": {"syntax", "lint", "format"},
    "TC03": {"lint"},
    "TC04": {"format"},
    "TC05": {"tests"},
    "TC06": {"lint", "format", "tests"},
}


def insert_changes(root: Path, changes: tuple[str, ...]) -> None:
    if "syntax" in changes:
        (root / "app" / "syntax_demo.py").write_text("def broken(:\n", encoding="utf-8")
    if "lint" in changes:
        (root / "app" / "lint_demo.py").write_text("import math\n", encoding="utf-8")

    order_path = root / "app" / "order.py"
    source = order_path.read_text(encoding="utf-8")
    if "format" in changes:
        source = source.replace("unit_price * quantity", "unit_price*quantity")
    if "tests" in changes:
        source = source.replace("subtotal >= FREE_SHIPPING", "subtotal > FREE_SHIPPING")
    order_path.write_text(source, encoding="utf-8")


def main() -> None:
    destination = ROOT / "reports" / "demo"
    destination.mkdir(parents=True, exist_ok=True)
    rows = []
    mismatches = []
    for case, changes in CASES.items():
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for directory in ("app", "tests", "scripts"):
                shutil.copytree(
                    ROOT / directory,
                    root / directory,
                    ignore=shutil.ignore_patterns("__pycache__"),
                )
            shutil.copy2(ROOT / "pyproject.toml", root)
            insert_changes(root, changes)
            completed = subprocess.run(
                [sys.executable, "scripts/quality.py"], cwd=root, check=False
            )
            reports = root / "reports"
            with (reports / "results.csv").open(
                encoding="utf-8-sig", newline=""
            ) as file:
                codes = {
                    row["check"]: int(row["exit_code"]) for row in csv.DictReader(file)
                }
            failures = {check for check, code in codes.items() if code != 0}
            rows.append((case, *(codes[name] for name in CHECKS), completed.returncode))
            shutil.copytree(reports, destination / case, dirs_exist_ok=True)
            expected_exit = int(bool(EXPECTED[case]))
            if failures != EXPECTED[case] or completed.returncode != expected_exit:
                mismatches.append(case)

    with (destination / "scenarios.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow(("case", *CHECKS, "overall"))
        writer.writerows(rows)
        writer.writerow(
            ("failed_checks", *(sum(row[i] != 0 for row in rows) for i in range(1, 6)))
        )

    if mismatches:
        raise SystemExit(f"Sai khác so với kết quả mong đợi: {', '.join(mismatches)}")
    print(f"{len(rows)} kịch bản khớp kỳ vọng. Báo cáo: {destination}")


if __name__ == "__main__":
    main()
