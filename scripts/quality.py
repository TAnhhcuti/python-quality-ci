"""Chạy các kiểm tra, lưu log và tổng hợp trạng thái của mỗi bước."""

import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
CHECKS = {
    "syntax": ("compileall", "-q", "-f", "app", "tests", "scripts"),
    "lint": ("ruff", "check", "app", "tests", "scripts"),
    "format": ("ruff", "format", "--check", "app", "tests", "scripts"),
    "tests": ("pytest", "-q", "--junitxml=reports/pytest.xml"),
}


def main() -> int:
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "pytest.xml").unlink(missing_ok=True)
    results = []
    for name, arguments in CHECKS.items():
        completed = subprocess.run(
            [sys.executable, "-m", *arguments],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        log = f"{name} | exit code: {completed.returncode}\n{completed.stdout}"
        (REPORTS / f"{name}.log").write_text(log, encoding="utf-8")
        print(log, flush=True)
        status = "ĐẠT" if completed.returncode == 0 else "LỖI"
        results.append((name, status, completed.returncode))

    with (REPORTS / "results.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("check", "status", "exit_code"))
        writer.writerows(results)

    failed = sum(code != 0 for _, _, code in results)
    lines = [
        "## Kết quả kiểm tra chất lượng mã nguồn",
        "",
        f"**Kết luận: {'THẤT BẠI' if failed else 'THÀNH CÔNG'}**",
        "",
        f"Số bước đạt: {len(results) - failed}/{len(results)}. Số bước lỗi: {failed}.",
        "",
        "| Bước kiểm tra | Trạng thái | Mã thoát |",
        "| --- | --- | ---: |",
    ]
    lines.extend(f"| {name} | {status} | {code} |" for name, status, code in results)
    summary = "\n".join(lines) + "\n"
    (REPORTS / "summary.md").write_text(summary, encoding="utf-8")
    if summary_file := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary_file).open("a", encoding="utf-8") as file:
            file.write(summary)
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
