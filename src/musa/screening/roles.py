"""Frozen prompt-blind musical-function similarities with unconditional abstention."""
from pathlib import Path
import numpy as np
from musa.retrieval.clap import settings, unit_vectors
from musa.retrieval.contracts import configuration_hash, file_hash
from .models import ROLES, RolePrediction

DESCRIPTIONS = (
    'An audio loop providing the low-pitched bass foundation.',
    'An audio loop providing the rhythmic percussion part.',
    'An audio loop providing chordal harmonic accompaniment.',
    'An audio loop playing the main lead melody.',
)
POLICY = 'clap-musical-function-abstain-v1'
REASON = 'Experimental scores; decision policy awaiting generated-data validation.'


def configuration(encoder, policy=POLICY):
    if policy != POLICY:
        raise ValueError('unknown decision policy')
    return dict(policy=policy, reason=REASON, descriptions=dict(zip(ROLES, DESCRIPTIONS)),
                label_order=list(ROLES), encoder=settings(), execution_device=str(getattr(encoder, 'device', 'injected')),
                batch_implementation_sha256=file_hash(Path(__file__).with_name('batch.py')),
                schema_implementation_sha256=file_hash(Path(__file__).with_name('models.py')),
                tokenizer_fingerprint=encoder.tokenizer_fingerprint,
                implementation_sha256=file_hash(Path(__file__)),
                encoder_implementation_sha256=file_hash(Path(__file__).parents[1]/'retrieval/clap.py'),
                scoring='float64 dot product of normalized CLAP embeddings; cosine similarity, not probability',
                abstention='always; no threshold or argmax decision',
                shared_representation='Uses the same CLAP representation as MUSA retrieval; not independent evaluation evidence')


class RoleScorer:
    def __init__(self, encoder, policy=POLICY):
        self.configuration = configuration(encoder, policy)
        self.encoder = encoder
        self.text = unit_vectors(encoder.text(DESCRIPTIONS), rows=4).astype(np.float64)

    def score(self, waveform):
        audio = unit_vectors(self.encoder.audio(waveform), rows=1).astype(np.float64)
        scores = (audio @ self.text.T)[0]
        return RolePrediction(scores=dict(zip(ROLES, map(float, scores))),
                              score_semantics='cosine_similarity', decision=None,
                              status='abstained', reason=REASON)


def failed(reason):
    return RolePrediction(scores=dict.fromkeys(ROLES), score_semantics='cosine_similarity',
                          decision=None, status='failed', reason=reason)
