"""Compare ONNX CPU and RKNN NPU on the same public input probes on ROCK 4D."""
import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from driver_monitor.config import load_config
from driver_monitor.diagnostics import preflight_report
from driver_monitor.models import Classifier, artifact_path, sha256


def measure(classifier, images):
    for image in images[:3]:
        classifier.predict(image)
    predictions, milliseconds = [], []
    for image in images:
        start = time.perf_counter()
        predictions.append(classifier.predict(image))
        milliseconds.append((time.perf_counter() - start) * 1000)
    return predictions, {
        "mean_ms": float(np.mean(milliseconds)),
        "median_ms": float(np.median(milliseconds)),
        "p95_ms": float(np.percentile(milliseconds, 95)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(ROOT / "configs/driver_monitor.yaml"))
    parser.add_argument("--probes", default=str(ROOT / "models/npu_probes.npz"))
    parser.add_argument("--output", default=str(ROOT / "reports/npu_board_check.json"))
    args = parser.parse_args()
    if platform.system() != "Linux" or platform.machine().lower() not in ("arm64", "aarch64"):
        parser.error("Run on Linux ARM64 ROCK 4D")
    compatible = Path("/proc/device-tree/compatible").read_bytes()
    if b"rk3576" not in compatible:
        parser.error("The model targets RK3576")
    config = load_config(args.config, backend="rknn")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    inventory = preflight_report(config, output.with_name("npu_preflight.json"))
    report = {
        "target": "rk3576",
        "system": inventory["system"],
        "timing_scope": "Classifier predict calls including preprocessing; excludes camera and YuNet",
        "classifiers": {},
        "npu_inference_tested": False,
    }
    with np.load(args.probes, allow_pickle=False) as probes:
        for name in ("eye", "yawn"):
            cpu = Classifier(config.manifest, name, "onnx", config.cpu_threads)
            npu = None
            try:
                npu = Classifier(config.manifest, name, "rknn", config.cpu_threads)
                # Public probes contain RGB images prepared on the conversion host.
                # Equal 224-square shape makes prepare_rgb resize an identity operation.
                images = [image[:, :, ::-1].copy() for image in probes[name]]
                expected, cpu_times = measure(cpu, images)
                actual, npu_times = measure(npu, images)
                labels = cpu.spec["classes"]
                errors = [max(abs(a[label] - b[label]) for label in labels)
                          for a, b in zip(expected, actual)]
                agreement = sum(max(a, key=a.get) == max(b, key=b.get)
                                for a, b in zip(expected, actual))
                artifact = npu.spec["artifacts"]["rknn"]
                row = {
                    "samples": len(images),
                    "label_matches": agreement,
                    "max_probability_error": max(errors),
                    "cpu": cpu_times,
                    "npu": npu_times,
                    "artifact_sha256": sha256(artifact_path(config.manifest, artifact)),
                    "parity_passed": agreement == len(images) and max(errors) <= .02,
                }
                report["classifiers"][name] = row
                print(name, json.dumps(row), flush=True)
            finally:
                cpu.close()
                if npu is not None:
                    npu.close()
            output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    report["npu_inference_tested"] = True
    report["passed"] = all(row["parity_passed"] for row in report["classifiers"].values())
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
