import json
from pathlib import Path
from typing import Iterator

import httpx

from .catalog import (
    DOWNLOAD_CONFIG_NAMES,
    DOWNLOAD_SUFFIXES,
    fetch_model_metadata,
    get_model_cache_dir,
)


def curated_download_plan(repo: str) -> list[tuple[str, int | None]]:
    metadata = fetch_model_metadata(repo)
    plan: list[tuple[str, int | None]] = []
    for sibling in metadata["siblings"]:
        rfilename = sibling["rfilename"].replace("\\", "/")
        name = rfilename.rsplit("/", 1)[-1]
        if name not in DOWNLOAD_CONFIG_NAMES and not rfilename.lower().endswith(DOWNLOAD_SUFFIXES):
            continue
        if rfilename.startswith("/") or ".." in rfilename.split("/"):
            continue
        size = sibling.get("size")
        plan.append((rfilename, size if isinstance(size, int) and size >= 0 else None))
    if not plan:
        raise RuntimeError("The Hugging Face repository has no supported weight or configuration files.")
    return plan


def model_download_dir(repo: str) -> Path:
    return get_model_cache_dir() / "models" / repo.replace("/", "--")


def stream_curated_download(repo: str) -> Iterator[bytes]:
    try:
        plan = curated_download_plan(repo)
        target_dir = model_download_dir(repo)
        target_dir.mkdir(parents=True, exist_ok=True)
        total = sum(size or 0 for _, size in plan)
        downloaded_before = 0
        yield (json.dumps({"event": "started", "file_count": len(plan), "total": total}) + "\n").encode()

        with httpx.Client(timeout=httpx.Timeout(600.0, connect=15), follow_redirects=True) as client:
            for rfilename, expected_size in plan:
                target = (target_dir / Path(*rfilename.split("/"))).resolve()
                if not target.is_relative_to(target_dir.resolve()):
                    raise RuntimeError("Unsafe model file path was rejected.")
                target.parent.mkdir(parents=True, exist_ok=True)
                temp = target.with_suffix(target.suffix + ".part")
                if target.is_file() and target.stat().st_size > 0:
                    size = target.stat().st_size
                    downloaded_before += size
                    yield (json.dumps({"event": "file", "path": rfilename, "downloaded": size, "total": expected_size or size, "cached": True}) + "\n").encode()
                    continue

                url = f"https://huggingface.co/{repo}/resolve/main/{rfilename}"
                received = 0
                with client.stream("GET", url) as response:
                    response.raise_for_status()
                    with temp.open("wb") as output:
                        for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                            if not chunk:
                                continue
                            output.write(chunk)
                            received += len(chunk)
                            yield (json.dumps({"event": "progress", "path": rfilename, "downloaded": received, "total": expected_size or received, "cache_downloaded": downloaded_before}) + "\n").encode()
                if expected_size is not None and received != expected_size:
                    temp.unlink(missing_ok=True)
                    raise RuntimeError(f"Downloaded size mismatch for {rfilename}.")
                temp.replace(target)
                downloaded_before += received
    except (httpx.HTTPError, OSError) as exc:
        yield (json.dumps({"event": "error", "error": "Model download failed. Check your connection and try again."}) + "\n").encode()
        return
    except RuntimeError as exc:
        yield (json.dumps({"event": "error", "error": str(exc)}) + "\n").encode()
        return
    except Exception:
        yield (json.dumps({"event": "error", "error": "Model download failed unexpectedly."}) + "\n").encode()
        return
    yield (json.dumps({"event": "complete", "downloaded": downloaded_before}) + "\n").encode()
