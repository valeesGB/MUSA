"""Zenodo HTTP and Remote Zip client with HTTP Range request support.

Allows streaming and extracting specific subsets of files from multi-gigabyte ZIP archives
(such as FSL10K.zip) without downloading the entire archive.
"""

import os
import struct
import time
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import requests
from tqdm import tqdm

from musa.core.logging import get_logger

logger = get_logger("musa.zenodo_client")


@dataclass(frozen=True)
class RemoteZipEntry:
    """Metadata for an entry in a remote ZIP archive."""

    filename: str
    compression_method: int  # 0 = stored, 8 = deflated
    compressed_size: int
    uncompressed_size: int
    local_header_offset: int


class ZenodoClient:
    """Client for interacting with Zenodo API and remote dataset files."""

    def __init__(self, timeout: int = 30, max_retries: int = 7):
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "MUSA-Research-Agent/1.0 (academic data engineering)"})

    def get_record(self, record_id: str) -> dict:
        """Fetch metadata for a Zenodo record."""
        url = f"https://zenodo.org/api/records/{record_id}"
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self.session.get(url, timeout=self.timeout)
                resp.raise_for_status()
                return resp.json()
            except (requests.RequestException, ValueError) as err:
                if attempt == self.max_retries:
                    raise RuntimeError(f"Failed to fetch Zenodo record {record_id} after {attempt} attempts: {err}")
                sleep_time = 2**attempt
                logger.warning(f"Error fetching record {record_id} (attempt {attempt}/{self.max_retries}). Retrying in {sleep_time}s: {err}")
                time.sleep(sleep_time)

    def download_file(
        self,
        url: str,
        dest_path: Path,
        expected_size: Optional[int] = None,
        show_progress: bool = True,
    ) -> Path:
        """Stream and download an entire file with atomic save and progress reporting."""
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = dest_path.with_suffix(dest_path.suffix + ".tmp")

        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Downloading {url} -> {dest_path.name}")
                with self.session.get(url, stream=True, timeout=self.timeout) as resp:
                    resp.raise_for_status()
                    total_bytes = int(resp.headers.get("content-length", 0)) or expected_size or 0

                    with open(tmp_path, "wb") as f:
                        if show_progress and total_bytes > 0:
                            with tqdm(total=total_bytes, unit="B", unit_scale=True, desc=dest_path.name) as pbar:
                                for chunk in resp.iter_content(chunk_size=64 * 1024):
                                    if chunk:
                                        f.write(chunk)
                                        pbar.update(len(chunk))
                        else:
                            for chunk in resp.iter_content(chunk_size=64 * 1024):
                                if chunk:
                                    f.write(chunk)

                # Validate size if known
                downloaded_size = tmp_path.stat().st_size
                if expected_size and downloaded_size != expected_size:
                    raise IOError(f"Downloaded size {downloaded_size} does not match expected {expected_size}")

                # Atomic replace
                os.replace(tmp_path, dest_path)
                logger.info(f"Successfully saved {dest_path} ({downloaded_size:,} bytes)")
                return dest_path

            except Exception as err:
                if tmp_path.exists():
                    tmp_path.unlink()
                if attempt == self.max_retries:
                    raise RuntimeError(f"Failed to download {url} after {attempt} attempts: {err}")
                sleep_time = 2**attempt
                logger.warning(f"Download attempt {attempt} failed: {err}. Retrying in {sleep_time}s...")
                time.sleep(sleep_time)

    def download_file_resumable(
        self,
        url: str,
        dest_path: Path,
        expected_size: Optional[int] = None,
        chunk_size: int = 1024 * 1024,
    ) -> Path:
        """Stream and download a large file with support for resuming interrupted downloads."""
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        if dest_path.exists() and (expected_size is None or dest_path.stat().st_size == expected_size):
            logger.info(f"Target file already completely downloaded: {dest_path} ({dest_path.stat().st_size:,} bytes)")
            return dest_path

        part_path = dest_path.with_suffix(dest_path.suffix + ".part")
        downloaded_bytes = part_path.stat().st_size if part_path.exists() else 0

        if expected_size and downloaded_bytes == expected_size:
            os.replace(part_path, dest_path)
            logger.info(f"Finalized completed download: {dest_path}")
            return dest_path

        for attempt in range(1, self.max_retries + 1):
            try:
                headers = {}
                if downloaded_bytes > 0:
                    headers["Range"] = f"bytes={downloaded_bytes}-"
                    logger.info(f"Resuming download of {dest_path.name} from byte {downloaded_bytes:,} / {expected_size or 'unknown'}...")
                    mode = "ab"
                else:
                    logger.info(f"Starting download of {dest_path.name} ({expected_size or 'unknown'} bytes)...")
                    mode = "wb"

                with self.session.get(url, headers=headers, stream=True, timeout=self.timeout) as resp:
                    if resp.status_code == 429:
                        retry_after = int(resp.headers.get("Retry-After", 2**attempt))
                        sleep_time = max(retry_after, 2**attempt)
                        logger.warning(f"Rate limited (429). Retrying in {sleep_time}s...")
                        time.sleep(sleep_time)
                        continue

                    if downloaded_bytes > 0 and resp.status_code == 200:
                        logger.warning("Server ignored Range header; restarting download from byte 0")
                        downloaded_bytes = 0
                        mode = "wb"

                    resp.raise_for_status()
                    total_size = expected_size or (int(resp.headers.get("content-length", 0)) + downloaded_bytes)

                    with open(part_path, mode) as f, tqdm(
                        total=total_size,
                        initial=downloaded_bytes,
                        unit="B",
                        unit_scale=True,
                        desc=dest_path.name,
                    ) as pbar:
                        for chunk in resp.iter_content(chunk_size=chunk_size):
                            if chunk:
                                f.write(chunk)
                                downloaded_bytes += len(chunk)
                                pbar.update(len(chunk))

                # Check completeness
                final_size = part_path.stat().st_size
                if expected_size and final_size != expected_size:
                    raise IOError(f"Part file size {final_size} does not match expected {expected_size}")

                os.replace(part_path, dest_path)
                logger.info(f"Successfully downloaded {dest_path} ({final_size:,} bytes)")
                return dest_path

            except Exception as err:
                if attempt == self.max_retries:
                    raise RuntimeError(f"Failed to download {dest_path.name} after {attempt} attempts: {err}")
                downloaded_bytes = part_path.stat().st_size if part_path.exists() else 0
                sleep_time = 2**attempt
                logger.warning(f"Download attempt {attempt} failed ({err}). Resuming in {sleep_time}s...")
                time.sleep(sleep_time)

    def fetch_range(self, url: str, start_byte: int, end_byte: int) -> bytes:
        """Fetch a specific byte range over HTTP with retries and 429 rate limit handling."""
        headers = {"Range": f"bytes={start_byte}-{end_byte}"}
        expected_len = end_byte - start_byte + 1

        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self.session.get(url, headers=headers, timeout=self.timeout)
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", 2**attempt))
                    sleep_time = max(retry_after, 2**attempt)
                    logger.warning(f"Rate limited (429) for range {start_byte}-{end_byte}. Sleeping for {sleep_time}s (attempt {attempt}/{self.max_retries})...")
                    time.sleep(sleep_time)
                    continue

                resp.raise_for_status()
                content = resp.content
                if len(content) == expected_len:
                    return content
                if resp.status_code == 200:
                    # In case server ignored range and sent whole response (fallback slice)
                    return content[start_byte : end_byte + 1]
                return content
            except Exception as err:
                if attempt == self.max_retries:
                    raise RuntimeError(f"Failed range request {start_byte}-{end_byte} after {attempt} attempts: {err}")
                sleep_time = 2**attempt
                logger.warning(f"Range request attempt {attempt} failed: {err}. Retrying in {sleep_time}s...")
                time.sleep(sleep_time)

    def parse_zip_central_directory(self, cd_bytes: bytes) -> Dict[str, RemoteZipEntry]:
        """Parse central directory byte buffer into a dictionary of RemoteZipEntry."""
        entries: Dict[str, RemoteZipEntry] = {}
        idx = 0
        n = len(cd_bytes)

        while idx + 46 <= n:
            sig = cd_bytes[idx : idx + 4]
            if sig != b"PK\x01\x02":
                break

            method = struct.unpack("<H", cd_bytes[idx + 10 : idx + 12])[0]
            comp_size, uncomp_size = struct.unpack("<II", cd_bytes[idx + 20 : idx + 28])
            name_len, extra_len, comment_len = struct.unpack("<HHH", cd_bytes[idx + 28 : idx + 34])
            rel_offset = struct.unpack("<I", cd_bytes[idx + 42 : idx + 46])[0]

            name_bytes = cd_bytes[idx + 46 : idx + 46 + name_len]
            filename = name_bytes.decode("utf-8", errors="replace")

            extra = cd_bytes[idx + 46 + name_len : idx + 46 + name_len + extra_len]

            # Check ZIP64 extra field (Header ID 0x0001) if 32-bit values overflowed
            if rel_offset == 0xFFFFFFFF or comp_size == 0xFFFFFFFF or uncomp_size == 0xFFFFFFFF:
                e_idx = 0
                while e_idx + 4 <= len(extra):
                    header_id, data_size = struct.unpack("<HH", extra[e_idx : e_idx + 4])
                    pos = e_idx + 4
                    if header_id == 0x0001:
                        if uncomp_size == 0xFFFFFFFF and pos + 8 <= e_idx + 4 + data_size:
                            uncomp_size = struct.unpack("<Q", extra[pos : pos + 8])[0]
                            pos += 8
                        if comp_size == 0xFFFFFFFF and pos + 8 <= e_idx + 4 + data_size:
                            comp_size = struct.unpack("<Q", extra[pos : pos + 8])[0]
                            pos += 8
                        if rel_offset == 0xFFFFFFFF and pos + 8 <= e_idx + 4 + data_size:
                            rel_offset = struct.unpack("<Q", extra[pos : pos + 8])[0]
                            pos += 8
                    e_idx += 4 + data_size

            entry = RemoteZipEntry(
                filename=filename,
                compression_method=method,
                compressed_size=comp_size,
                uncompressed_size=uncomp_size,
                local_header_offset=rel_offset,
            )
            entries[filename] = entry

            idx += 46 + name_len + extra_len + comment_len

        return entries

    def get_zip_central_directory(
        self,
        zip_url: str,
        total_zip_size: int,
        cache_path: Optional[Path] = None,
    ) -> Dict[str, RemoteZipEntry]:
        """Fetch or load the ZIP central directory without downloading the whole zip."""
        if cache_path and cache_path.exists():
            logger.info(f"Loading central directory from cache: {cache_path}")
            with open(cache_path, "rb") as f:
                cd_bytes = f.read()
            return self.parse_zip_central_directory(cd_bytes)

        logger.info(f"Scanning remote ZIP end-of-directory ({total_zip_size:,} bytes)...")
        # Tail 128KB is plenty to find Zip64 EOCD and locator
        tail_size = min(128 * 1024, total_zip_size)
        tail_start = total_zip_size - tail_size
        tail_bytes = self.fetch_range(zip_url, tail_start, total_zip_size - 1)

        # Locate ZIP64 locator: PK\x06\x07
        loc_pos = tail_bytes.rfind(b"PK\x06\x07")
        if loc_pos != -1:
            # Zip64 locator layout: sig (4), disk_num (4), eocd_offset (8), total_disks (4)
            eocd_offset = struct.unpack("<Q", tail_bytes[loc_pos + 8 : loc_pos + 16])[0]
            # Fetch zip64 EOCD record
            eocd_bytes = self.fetch_range(zip_url, eocd_offset, eocd_offset + 56)
            assert eocd_bytes[:4] == b"PK\x06\x06", "Corrupt ZIP64 EOCD record"
            cd_size = struct.unpack("<Q", eocd_bytes[40:48])[0]
            cd_offset = struct.unpack("<Q", eocd_bytes[48:56])[0]
        else:
            # Standard EOCD: PK\x05\x06
            eocd_pos = tail_bytes.rfind(b"PK\x05\x06")
            if eocd_pos == -1:
                raise ValueError("Could not find EOCD record in ZIP tail")
            cd_size = struct.unpack("<I", tail_bytes[eocd_pos + 12 : eocd_pos + 16])[0]
            cd_offset = struct.unpack("<I", tail_bytes[eocd_pos + 16 : eocd_pos + 20])[0]

        logger.info(f"Central directory located: offset={cd_offset:,}, size={cd_size:,} bytes")
        cd_bytes = self.fetch_range(zip_url, cd_offset, cd_offset + cd_size - 1)

        if cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(cache_path, "wb") as f:
                f.write(cd_bytes)
            logger.info(f"Cached central directory to {cache_path}")

        return self.parse_zip_central_directory(cd_bytes)

    def extract_entry_from_remote_zip(
        self,
        zip_url: str,
        entry: RemoteZipEntry,
        dest_path: Path,
    ) -> Path:
        """Download and decompress a single entry directly from a remote ZIP archive."""
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        # Fetch local header + compressed payload + buffer for header length (30 + max name/extra)
        # Header min size 30 bytes + name/extra usually <= 512 bytes
        fetch_len = 30 + 512 + entry.compressed_size
        range_data = self.fetch_range(zip_url, entry.local_header_offset, entry.local_header_offset + fetch_len - 1)

        sig = range_data[:4]
        if sig != b"PK\x03\x04":
            raise ValueError(f"Invalid local header signature for {entry.filename}: {sig}")

        name_len, extra_len = struct.unpack("<HH", range_data[26:30])
        data_start = 30 + name_len + extra_len
        compressed_payload = range_data[data_start : data_start + entry.compressed_size]

        if entry.compression_method == 0:
            payload = compressed_payload
        elif entry.compression_method == 8:
            payload = zlib.decompress(compressed_payload, -15)
        else:
            raise NotImplementedError(f"Unsupported compression method: {entry.compression_method}")

        tmp_dest = dest_path.with_suffix(dest_path.suffix + ".tmp")
        with open(tmp_dest, "wb") as f:
            f.write(payload)
        os.replace(tmp_dest, dest_path)

        return dest_path
