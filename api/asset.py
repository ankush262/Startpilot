"""Serve the built JS bundle reassembled from uploaded parts.

The Vercel connector CLI passes arguments as a single argv string, which the
kernel caps at 128 KiB, so the ~350 KiB JS bundle cannot be inlined or
uploaded in one call. scripts/deploy_vercel.py splits it into
assets-parts/part-*.txt, uploads each part by SHA, and rewrites
/assets/*.js here. In a normal Git build the real static JS file exists and
Vercel serves it before this rewrite, so this function is only a fallback
for connector deployments.
"""
from pathlib import Path

PARTS_DIR = Path(__file__).resolve().parents[1] / "assets-parts"
_cache: bytes | None = None


def _bundle() -> bytes:
    global _cache
    if _cache is None:
        parts = sorted(PARTS_DIR.glob("part-*.txt"))
        _cache = b"".join(p.read_bytes() for p in parts)
    return _cache


async def app(scope, receive, send):
    if scope["type"] != "http":
        return
    body = _bundle()
    if not body:
        await send({
            "type": "http.response.start",
            "status": 404,
            "headers": [(b"content-type", b"text/plain")],
        })
        await send({"type": "http.response.body", "body": b"bundle parts missing"})
        return
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [
            (b"content-type", b"application/javascript; charset=utf-8"),
            (b"cache-control", b"public, max-age=31536000, immutable"),
            (b"content-length", str(len(body)).encode()),
        ],
    })
    await send({"type": "http.response.body", "body": body})
