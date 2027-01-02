#!/usr/bin/env python3
"""Deploy StartPilot to the existing free Vercel project via the connector CLI.

Why not inline everything / gzip loader: the connector CLI takes
--arguments-json as one argv string, capped by the kernel at 128 KiB.
The built JS bundle is ~350 KiB, so a gzip-part HTML loader was used before
and broke (Promise.all(1,2,3.map(...)) stuck on "Loading StartPilot").

This script instead:
  1. builds the frontend (npm run build),
  2. uploads CSS, PNGs and JS-bundle parts individually with upload_file
     (each call < 128 KiB), splitting the JS into assets-parts/part-*.txt,
  3. creates a production deployment referencing those files by SHA1+size,
     with a real index.html referencing normal /assets/*.js|css URLs;
     /assets/*.js rewrites to api/asset.py which reassembles the parts.
Backend .py files are referenced by SHA (uploaded in earlier deployments);
pass --upload-backend to upload them all first if Vercel reports missing files.
"""
import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEAM_ID = "team_jG9sEKzoByiAPAHUcszZB0HR"
PROJECT_ID = "prj_0qZKjiGWvAPkCQbK0ECj2sHfIMDv"
PART_SIZE = 70_000  # raw bytes; base64 payload stays under the 128 KiB argv cap


def call(tool: str, payload: dict) -> dict:
    body = json.dumps(payload)
    assert len(body) < 120_000, f"{tool} payload {len(body)} bytes too large"
    r = subprocess.run(
        ["/opt/hatch/bin/vercel", "call-tool", "--name", tool,
         "--arguments-json", body],
        capture_output=True, text=True, timeout=300,
    )
    if r.returncode != 0:
        raise SystemExit(f"{tool} failed: {r.stdout} {r.stderr}")
    return json.loads(r.stdout)


def upload(data: bytes) -> dict:
    sha = hashlib.sha1(data).hexdigest()
    call("upload_file", {
        "teamId": TEAM_ID, "xVercelDigest": sha,
        "contentLength": len(data),
        "requestBody": base64.b64encode(data).decode(),
    })
    return {"sha": sha, "size": len(data)}


def ref(path: str, data: bytes, do_upload: bool) -> dict:
    info = upload(data) if do_upload else {
        "sha": hashlib.sha1(data).hexdigest(), "size": len(data)}
    return {"file": path, **info}


def main() -> None:
    upload_backend = "--upload-backend" in sys.argv
    subprocess.run(["npm", "run", "build"], cwd=ROOT / "frontend", check=True)
    dist = ROOT / "frontend" / "dist"
    files: list[dict] = []

    def inline(path: str, data: bytes) -> None:
        files.append({"file": path, "data": data.decode(), "encoding": "utf-8"})

    inline("index.html", (dist / "index.html").read_bytes())
    for p in sorted((dist / "assets").iterdir()):
        if p.suffix == ".js":
            data = p.read_bytes()
            for i in range(0, len(data), PART_SIZE):
                part = data[i:i + PART_SIZE]
                files.append(ref(f"assets-parts/part-{i // PART_SIZE:03d}.txt",
                                 part, do_upload=True))
            print(f"JS {p.name}: {len(data)} bytes in "
                  f"{(len(data) + PART_SIZE - 1) // PART_SIZE} parts")
        else:
            files.append(ref(f"assets/{p.name}", p.read_bytes(), do_upload=True))
    for p in sorted(dist.iterdir()):
        if p.is_file() and p.name != "index.html":
            files.append(ref(p.name, p.read_bytes(), do_upload=True))

    inline("api/index.py", (ROOT / "api/index.py").read_bytes())
    inline("api/asset.py", (ROOT / "api/asset.py").read_bytes())
    inline("requirements.txt", (ROOT / "requirements.txt").read_bytes())
    for p in sorted((ROOT / "backend/app").rglob("*.py")):
        files.append(ref(str(p.relative_to(ROOT)), p.read_bytes(),
                         do_upload=upload_backend))

    vercel_json = {
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "framework": None,
        "functions": {
            "api/index.py": {"maxDuration": 60, "includeFiles": "backend/app/**"},
            "api/asset.py": {"maxDuration": 10, "includeFiles": "assets-parts/**"},
        },
        "rewrites": [
            {"source": "/api/(.*)", "destination": "/api/index.py"},
            {"source": "/health", "destination": "/api/index.py"},
            {"source": "/assets/(.*).js", "destination": "/api/asset.py"},
            {"source": "/(.*)", "destination": "/index.html"},
        ],
    }
    inline("vercel.json", json.dumps(vercel_json, indent=2).encode())

    result = call("create_deployment", {
        "teamId": TEAM_ID, "forceNew": "1",
        "requestBody": {
            "name": "startpilot", "project": PROJECT_ID,
            "target": "production",
            "projectSettings": {
                "framework": None, "buildCommand": None,
                "installCommand": None, "outputDirectory": ".",
                "rootDirectory": None,
            },
            "files": files,
            "meta": {"fix": "normal static assets; no gzip loader"},
        },
    })
    print(json.dumps(result, indent=2)[:4000])


if __name__ == "__main__":
    main()
