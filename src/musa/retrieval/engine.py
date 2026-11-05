"""Reusable strict retrieval over portable, verified artifacts."""
from pathlib import Path

from .contracts import Manifest, Query, RankedResult, Response, resolve_path, validate_artifact
from .dense import DenseIndex, verify_query_encoder
from .fusion import rank_hybrid


class RetrievalEngine:
    def __init__(self, bundle: Path, audio_root: Path, *, catalog='proxy',
                 descriptor_manifest=None, descriptor_root=None,
                 descriptor_input_root=None, encoder=None):
        if catalog not in ('proxy', 'full'):
            raise ValueError('catalog must be proxy or full')
        self.bundle = Path(bundle)
        self.dense_index = DenseIndex(self.bundle, Path(audio_root), catalog=catalog)
        self.artifact_failures = tuple(self.dense_index.manifest.failures)
        self.catalog = catalog
        self.encoder = encoder
        self._encoder_verified = False
        self.descriptors = ()
        self.artifact_references = [str(self.bundle/'audio.manifest.json'),
                                    str(self.bundle/'samples.manifest.json')]
        if descriptor_manifest is not None:
            path = Path(descriptor_manifest)
            manifest = Manifest.model_validate_json(path.read_text())
            if manifest.kind != 'descriptors':
                raise ValueError('descriptor manifest must have kind descriptors')
            self.descriptors = tuple(validate_artifact(
                manifest, Path(descriptor_root) if descriptor_root else path.parent,
                input_root=Path(descriptor_input_root) if descriptor_input_root else None,
                samples=self.dense_index.samples))
            self.artifact_references.append(str(path))

    def verify_encoder(self):
        """Verify compatibility once; callers may time this as initialization."""
        if self.encoder is None:
            raise ValueError("encoder verification requires an encoder")
        if not self._encoder_verified:
            self.encoder_agreement = verify_query_encoder(self.bundle, self.encoder)
            self._encoder_verified = True
        return self.encoder_agreement

    def encode_query(self, query: Query):
        query = Query.model_validate(query.model_dump())
        if not query.text:
            return None
        if self.encoder is None:
            raise ValueError('text query requires an encoder; provide ClapEncoder with the pinned checkpoint')
        self.verify_encoder()
        return self.encoder.text([query.text])[0]

    def retrieve(self, query: Query, *, query_vector=None, use_bm25=True) -> Response:
        query = Query.model_validate(query.model_dump())
        if query.text and query_vector is None:
            query_vector = self.encode_query(query)
        outcome = rank_hybrid(query, self.dense_index, catalog=self.catalog,
                              descriptors=self.descriptors, query_vector=query_vector,
                              use_bm25=use_bm25)
        results = []
        for rank, hit in enumerate(outcome.hits[:query.top_k], 1):
            c = hit.candidate
            path = resolve_path(self.dense_index.audio_root, c.labels.audio_path)
            if not path.is_file():
                raise ValueError(f'missing result audio: {c.labels.audio_path}; check --audio-root')
            results.append(RankedResult(sample_id=c.sample_id, audio_path=c.labels.audio_path,
                rank=rank, labels=c.labels, descriptors=c.descriptors,
                observations=list(c.observations), dense_score=hit.dense_score,
                bm25_score=hit.bm25_score, fused_score=hit.fused_score))
        return Response(query=query, artifact_references=self.artifact_references,
            configuration_reference='musa:strict-hybrid-v1' if use_bm25 else 'musa:strict-dense-v1',
            ranking_score=('fused_score' if use_bm25 else 'dense_score') if query.text else None,
            candidate_count=outcome.filters.candidate_count, results=results,
            diagnostics=list(outcome.filters.diagnostics))
