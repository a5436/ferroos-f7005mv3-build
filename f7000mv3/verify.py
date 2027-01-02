"""Check F7000MV3 sysupgrade metadata, target, and payloads."""

import json
import struct
import sys
import tarfile
import zlib
from pathlib import Path


def require(condition, message):
    if not condition:
        raise SystemExit(message)


image = Path(sys.argv[1])
data = image.read_bytes()
magic, crc, kind, length = struct.unpack(">4I", data[-16:])
require((magic, kind) == (0x46577830, 0x01000000), "Missing fwtool metadata")
require(24 < length < len(data), "Invalid fwtool metadata size")
require(crc == (zlib.crc32(data[:-16]) ^ 0xFFFFFFFF), "Invalid fwtool checksum")
metadata = json.loads(data[-length + 8:-16])
require(metadata["supported_devices"] == ["zte,f7000mv3"], "Incorrect supported devices")

prefix = "sysupgrade-zte_f7000mv3/"
with tarfile.open(image) as archive:
    require(archive.extractfile(prefix + "CONTROL").read() == b"BOARD=zte_f7000mv3\n",
            "Unexpected board identifier")
    require(archive.getmember(prefix + "kernel").size <= 16 * 1024 * 1024,
            "FIT kernel exceeds its partition")
    require(archive.extractfile(prefix + "root").read(4) == b"hsqs",
            "Missing SquashFS root filesystem")
