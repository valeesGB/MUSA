"""Unit tests for ZenodoClient and remote ZIP directory parsing."""

import io
import struct
import zipfile
import pytest
from musa.data.zenodo_client import ZenodoClient


def test_parse_zip_central_directory():
    # Create an in-memory zip file
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("metadata.json", b'{"key": "value"}')
        z.writestr("audio/wav/12345_user.wav.wav", b"RIFF dummy audio data")

    raw_zip = buf.getvalue()

    # Find the central directory using EOCD
    eocd_pos = raw_zip.rfind(b"PK\x05\x06")
    assert eocd_pos != -1
    cd_size = struct.unpack("<I", raw_zip[eocd_pos + 12 : eocd_pos + 16])[0]
    cd_offset = struct.unpack("<I", raw_zip[eocd_pos + 16 : eocd_pos + 20])[0]

    cd_bytes = raw_zip[cd_offset : cd_offset + cd_size]

    client = ZenodoClient()
    entries = client.parse_zip_central_directory(cd_bytes)

    assert "metadata.json" in entries
    assert "audio/wav/12345_user.wav.wav" in entries

    meta_entry = entries["metadata.json"]
    assert meta_entry.uncompressed_size == len(b'{"key": "value"}')
    assert meta_entry.compression_method == 8
