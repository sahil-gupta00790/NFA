"""
setup.py - Downloads the project zip from a URL (GitHub Release asset), unzips it, and runs docker-compose up --build.

Usage:
    python setup.py --url <DOWNLOAD_URL> [--dest <destination_folder>]

Example (GitHub Release asset):
    python setup.py --url https://github.com/<user>/<repo>/releases/download/<tag>/NF-NFGP-deploy.zip

Requirements:
    None (uses stdlib urllib)
"""

import argparse
import os
import subprocess
import sys
import urllib.request
import zipfile

def download_from_url(url: str, output_path: str):
    print(f"Downloading from {url} ...")

    def progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            pct = min(downloaded / total_size * 100, 100)
            print(f"\r  {pct:.1f}%  ({downloaded // (1024*1024)} MB / {total_size // (1024*1024)} MB)", end="", flush=True)

    urllib.request.urlretrieve(url, output_path, reporthook=progress)
    print(f"\nDownloaded to: {output_path}")


def unzip(zip_path: str, dest_dir: str):
    print(f"Unzipping {zip_path} -> {dest_dir}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_dir)
    print("Unzip complete.")


def find_compose_dir(dest_dir: str) -> str:
    """Walk dest_dir to find the folder containing docker-compose.yml."""
    for root, _, files in os.walk(dest_dir):
        if "docker-compose.yml" in files or "docker-compose.yaml" in files:
            return root
    raise FileNotFoundError("docker-compose.yml not found in extracted contents.")


def run_docker_compose(compose_dir: str):
    print(f"Running docker-compose up --build in: {compose_dir}")
    subprocess.run(
        ["docker-compose", "up", "--build"],
        cwd=compose_dir,
        check=True,
    )


def main():
    parser = argparse.ArgumentParser(description="Download, unzip, and start the project via docker-compose.")
    parser.add_argument("--url", required=True, help="Direct download URL of the project zip (e.g. GitHub Release asset URL).")
    parser.add_argument("--dest", default="NF-NFGP-", help="Destination folder to extract into (default: NF-NFGP-).")
    args = parser.parse_args()

    zip_path = args.dest + ".zip"

    # 1. Download
    download_from_url(args.url, zip_path)

    # 2. Unzip
    os.makedirs(args.dest, exist_ok=True)
    unzip(zip_path, args.dest)

    # 3. Find docker-compose location and bring up
    compose_dir = find_compose_dir(args.dest)
    run_docker_compose(compose_dir)


if __name__ == "__main__":
    main()
