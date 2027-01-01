"""Fetch or copy the pinned ARM64 RustDesk archive into a fresh directory."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

URL = "https://github.com/rustdesk/rustdesk-server/releases/download/1.1.16/rustdesk-server-linux-arm64v8.zip"
SHA256 = "6a4ae3c5ca257a4278ded72fd17eb2ca4eeb0356a5425e63a3e7fcb0ec6c155c"


def stage(output, local=None):
    with output.open("xb") as dest:
        try:
            if local is None:
                subprocess.run(["curl", "-fsSL", "--proto", "=https", "--proto-redir",
                                "=https", "--retry", "3", "--max-time", "180", URL],
                               stdout=dest, check=True)
            else:
                with local.open("rb") as source:
                    shutil.copyfileobj(source, dest)
            dest.flush()
            with output.open("rb") as source:
                digest = hashlib.sha256()
                for block in iter(lambda: source.read(65536), b""):
                    digest.update(block)
            if digest.hexdigest() != SHA256:
                raise ValueError("RustDesk archive checksum mismatch")
        except BaseException:
            output.unlink(missing_ok=True)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--offline", type=Path)
    args = parser.parse_args()
    try:
        stage(args.output, args.offline)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
