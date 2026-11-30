#!/usr/bin/env python3
"""Sum up 29 November 2026's world news in one image.

The entry image is held in this repository as entry.png.b64 (base64 text,
so every file in the repo is plain text). This program decodes it and
writes the exact PNG bytes to /output/entry.png. Stdlib only, no network,
identical bytes on every run.
"""
import base64
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png.b64"), "r", encoding="ascii") as f:
        png_bytes = base64.b64decode(f.read())
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.png")
        with open(out_path, "wb") as out:
            out.write(png_bytes)
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.png")
        with open(out_path, "wb") as out:
            out.write(png_bytes)
    print(f"wrote {out_path} ({len(png_bytes)} bytes)")


if __name__ == "__main__":
    main()
