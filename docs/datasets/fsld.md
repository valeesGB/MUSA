# Specifiche dei Dataset per il Modulo RAG Multimodale (MUSA)

## State

Audited library specification, with historical proposals retained below. The
[2026-11-05 audit](../experiments/2026-11-05-fsld-catalog-audit.md) measures 400 proxy
and 9,486 full rows/files, 2,936 human-annotated sounds and 6,550 full sounds without
human annotations. The published 9,455 count is traceable to source descriptions;
its 31-file difference from the archive remains unresolved. Annotation agreement
does not establish musical correctness.

## Current audit and evaluation use

Run `.venv/bin/python scripts/audit_fsld_catalogs.py --root . --output-dir
data/processed/fsld_audit` from the repository root. Outputs are ignored local
artifacts: see the [bundle and measured results](../experiments/2026-11-05-fsld-catalog-audit.md#outputs-and-observations).
Original catalogs, audio, annotations and sample IDs remain unchanged. Corrections
are separate CSV/Parquet exports and only change `key_gt` formatting: normalize
major/minor aliases and reject incomplete/invalid tonic/mode pairs.

Use `field_eligibility.parquet` with the **corrected** catalog for annotation-based
checks, joining by catalog and row (with sample ID for verification). Policy
`fsld-conservative-1` separately requires unanimous complete instrument flags,
exact finite positive BPM agreement with defined tempo, or matching valid pairs
from each record, with common audio/identity/discard/cut checks. Six documented
source instrument flags are required; optional `other` is retained and text values
exclude role evaluation. Single-annotator counts remain explicit. Keyword and
fallback roles, ties, multiple instruments and incomplete/conflicting values are
excluded per field. See the experiment for exact rules and counts.

`raw_annotations.parquet` retains member paths, directory source IDs, hashes,
input order and raw values. `field_provenance.parquet` retains votes, original and
corrected values, aggregation diagnostics and exclusion reasons. The identity
crosswalk retains hashes and both ID conventions. Seven duplicate-byte pairs
within the full catalog must remain available to later split design; perceptual
duplicates are outside this audit. Contracts and ID migration remain TASK-003.

The pipeline and Section 4 schema are proposals, not a complete description of
implemented fields. Proxy IDs are SHA-256 hashes; full IDs currently use
`fsld_full_<sound_id>`. Acoustic features and embeddings remain unimplemented.
The older 200–500 subset range has been replaced by the 400-loop proxy;
local extraction-time estimates and REAPER workflows are historical expectations.
License/redistribution statements below require per-file verification before reuse.

## Updated

2026-11-05.

## Related records

[Dataset index](index.md), [download evidence](../experiments/2026-11-05-fsld-download.md),
[design](../design/multimodal-retrieval.md), and [RM-001](../roadmaps/RM-001-multimodal-retrieval.md).

## Historical specification and proposed catalog fields

Questo documento descrive i dataset selezionati per l'indicizzazione, il recupero multimodale e la valutazione sperimentale del sistema MUSA.

> [!IMPORTANT]
> **Dataset Iniziale Consigliato per la Prototipazione Rapida: Freesound Loop Dataset (FSLD)**
> Per avviare lo sviluppo e i test senza introdurre complessità superflue, **si adotta FSLD come dataset primario ed esclusivo per la fase iniziale**:
> 1. **Zero slicing**: i file sono già singoli loop audio brevi (2–8 secondi), pronti all'inserimento diretto nella timeline di REAPER senza bisogno di separare stem o tagliare brani interi.
> 2. **Download immediato e licenza aperta**: scaricabile direttamente da Zenodo (licenze CC0/CC-BY), senza autorizzazioni accademiche (a differenza di MedleyDB) e senza il rischio di link non funzionanti (a differenza di MusicCaps su YouTube).
> 3. **Metadati già strutturati**: include file JSON/CSV con BPM, tonalità e ruolo strumentale già annotati.
> 4. **Starter Subset per test immediati**: la prototipazione iniziale viene condotta su un **sottoinsieme mirato di 200–500 loop** (es. 100 bassi, 100 batterie, 100 tastiere/accordi, 100 lead/chitarre), consentendo di completare l'estrazione con `librosa` e CLAP in pochi minuti su macchina locale.
> 
> *Gli altri dataset (MedleyDB, MusicCaps, SDD) rimangono opzioni secondarie o di estensione futura per confronti accademici a posteriori.*

---

## 1. Dataset Primario di Produzione: Freesound Loop Dataset (FSLD / FSL10K)

* **Riferimento accademico**: Ramires et al., *"The Freesound Loop Dataset and Annotation Tool"*, ISMIR 2020 (arXiv:2008.11507).
* **Hosting**: Zenodo (`Freesound Loop Dataset`).
* **Licenza**: Creative Commons (CC0, CC-BY) — completamente aperta e redistribuibile per ricerca.
* **Dimensione**: **9.455 loop audio musicali** pronti per la produzione in formato `.wav`.

### 1.1 Metadati e Ground Truth Disponibili
FSLD è stato curato dal Music Technology Group (MTG) dell'Universitat Pompeu Fabra ed è specificamente progettato per loop musicali:
* **Tempo (BPM)**: annotato da esperti e verificato dalla community (con tolleranza $\pm 4\%$).
* **Tonalità e Modo (Key / Scale)**: annotazione di tonica e modo (maggiore/minore) per i campioni armonici.
* **Metro / Time Signature**: indicazione della scansione ritmica (prevalentemente $4/4$).
* **Ruolo / Famiglia Strumentale**: categorizzazione per ruolo esecutivo (`drums`, `bass`, `keys`, `guitar`, `synth`, `fx`, `vocals`).
* **Tag e Descrittori Testuali**: genere musicale, aggettivi timbrici e descrizioni testuali fornite dagli utenti di Freesound.

### 1.2 Pipeline di Ingestione in MUSA
Ogni loop di FSLD viene processato offline secondo la pipeline descritta in [thesis/chapters/07-multimodal-retrieval.tex](../../thesis/chapters/07-multimodal-retrieval.tex):
1. **Analisi acustica con `librosa`**:
   * Stima e validazione del BPM (`librosa.beat.beat_track`) a confronto con il ground truth.
   * Calcolo del profilo armonico e cromagramma (`librosa.feature.chroma_cqt`).
   * Estrazione del **Low-Frequency Energy Ratio (LFER)** nella banda $20\text{--}250\text{ Hz}$ per quantificare l'enfasi sulle basse frequenze (*bass boost*).
   * Baricentro spettrale medio (*spectral centroid*) e rolloff per discriminare brillantezza/scurezza timbrica.
   * RMS e dinamica (`librosa.feature.rms`).
2. **Codifica Vettoriale (CLAP)**:
   * Generazione dell'embedding audio a 512 dimensioni tramite LAION-CLAP per ciascun loop.
3. **Indicizzazione Lessicale (BM25)**:
   * Costruzione dell'indice testuale su ruolo, tag di genere e descrizione.

---

## 2–3. Dataset secondari (rinviati)

Le descrizioni e la tabella storica delle priorità sono in [alternative](alternatives.md).

---

## 4. Schema dei Dati nel Catalogo Locale

Il catalogo locale di MUSA memorizza ciascun campione audio secondo una struttura tabellare coerente (SQLite / Parquet):

| Campo | Tipo | Origine | Descrizione |
| :--- | :--- | :--- | :--- |
| `sample_id` | `VARCHAR(64)` | Sistema | Hash SHA-256 univoco del file audio |
| `file_path` | `VARCHAR(255)` | File System | Percorso relativo al file originale `.wav` |
| `source_dataset` | `VARCHAR(32)` | Metadati | `FSLD` o `MedleyDB` |
| `role` | `VARCHAR(32)` | Ground Truth | Ruolo strumentale (`bass`, `drums`, `keys`, ecc.) |
| `bpm_gt` | `FLOAT` | Ground Truth | BPM annotato nel dataset di origine |
| `bpm_librosa` | `FLOAT` | `librosa` | BPM stimato tramite `librosa.beat.beat_track` |
| `key_gt` | `VARCHAR(8)` | Ground Truth | Tonalità e modo annotati (es. `Dm`, `C`, `F#m`) |
| `lfer` | `FLOAT` | `librosa` | Low-Frequency Energy Ratio ($20\text{--}250\text{ Hz} / \text{tot}$) |
| `spectral_centroid` | `FLOAT` | `librosa` | Baricentro spettrale medio (Hz) |
| `rms_mean` | `FLOAT` | `librosa` | Livello energetico RMS medio |
| `text_tags` | `TEXT` | Ground Truth | Concatenazione di tag di genere e aggettivi per BM25 |
| `embedding_id` | `INTEGER` | Vector DB | Indice del vettore CLAP 512-dim (Faiss / Chroma) |

---

## 5. Priorità attuale

FSLD è la sola libreria del primo deliverable: proxy di 400 loop, poi catalogo completo.
Vedere [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) per la sequenza di lavoro.
