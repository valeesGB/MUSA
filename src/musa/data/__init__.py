"""Data engineering package for MUSA."""

from musa.data.catalog import build_catalog_entry, export_catalog
from musa.data.fsld_loader import FsldDataLoader
from musa.data.pipeline import FSLDProxyPipeline, FSLDFullPipeline
from musa.data.sampler import ProxySampler, ProxySample
from musa.data.schemas import CatalogEntry, FsldAnnotation, FsldMetadataEntry
from musa.data.zenodo_client import RemoteZipEntry, ZenodoClient

__all__ = [
    "CatalogEntry",
    "FsldAnnotation",
    "FsldDataLoader",
    "FsldMetadataEntry",
    "FSLDProxyPipeline",
    "FSLDFullPipeline",
    "ProxySampler",
    "ProxySample",
    "RemoteZipEntry",
    "ZenodoClient",
    "build_catalog_entry",
    "export_catalog",
]
