# Specifiche dei Dataset per il Modulo RAG Multimodale (MUSA)

## State

Working dataset specification with historical proposals, not an annotation audit.
Confirmed use: a 400-loop proxy followed by the full FSLD library. The download
record reports 9,486 WAV files; the historical description below says 9,455.
TODO: reconcile those counts and annotation coverage/provenance in
[TASK-001](../tasks/TASK-001-catalog-audit.md). Integrity verification does not
establish musical ground truth. In particular, role mappings may be inferred;
BPM/key coverage and consolidation rules are unaudited.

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
