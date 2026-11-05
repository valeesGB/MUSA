# Specifiche dei Dataset per il Modulo RAG Multimodale (MUSA)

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
Ogni loop di FSLD viene processato offline secondo la pipeline descritta in [thesis/chapters/07-multimodal-retrieval.tex](file:///Users/valeriolisita/Projects/bsc-thesis/thesis/chapters/07-multimodal-retrieval.tex):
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

## 2. Dataset Secondario di Validazione Multitraccia: MedleyDB

* **Riferimento accademico**: Bittner et al., *"MedleyDB: A Multitrack Dataset for Annotation-Intensive MIR Research"*, ISMIR 2014.
* **Hosting**: NYU Music and Audio Research Laboratory (MARL).
* **Licenza**: Non commerciale per ricerca accademica.
* **Dimensione**: 108 brani musicali completi registrati in multitraccia, suddivisi per genere (incluso **Jazz**, Rock, Pop, Classica).

### 2.1 Ruolo in MUSA
Mentre FSLD raccoglie loop eterogenei, MedleyDB fornisce **stem isolati provenienti dalla stessa registrazione musicale** (es. traccia di contrabbasso jazz registrata in simultanea con batteria jazz a spazzole e pianoforte):
* **Ground Truth di Compatibilità Armonica e Stilistica**: consente di verificare se, a fronte di una richiesta di arrangiamento completo (es. *"base jazz"*), il sistema recupera stem che provengono dallo stesso brano o da contesti musicalmente compatibili.
* **Valutazione di Mascheramento Spettrale**: fornisce registrazioni reali bilanciate per testare l'indice di sovrapposizione spettrale ($\text{SMI}$) descritto nelle estensioni future di [docs/experiments/retrieval-metrics.md](file:///Users/valeriolisita/Projects/bsc-thesis/docs/experiments/retrieval-metrics.md).

---

## 3. Dataset per i Baseline di Retrieval Vettoriale Cross-Modale

Per validare la correttezza del solo encoder CLAP prima della fusione ibrida, si utilizzano i benchmark accademici standard di information retrieval audio-testo:

### 3.1 MusicCaps (Google)
* **Descrizione**: 5.521 clip musicali da 10 secondi con descrizioni in linguaggio naturale redatte da musicisti professionisti.
* **Utilizzo**: test di confronto per calcolare $R@1$, $R@5$, $R@10$ e confrontarli direttamente con i valori di letteratura dei modelli CLAP (LAION-CLAP, MS-CLAP, CLaMP).

### 3.2 Song Describer Dataset (SDD)
* **Descrizione**: ~1.100 brani da Jamendo con oltre 1.000 descrizioni testuali controllate prive di sovrapposizioni con i dataset di pre-training di CLAP (zero data contamination).
* **Utilizzo**: benchmark zero-shot non contaminato per confermare le metriche $R@1 \approx 5.7\%$ e $R@10 \approx 24.1\%$.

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

## 5. Sintesi della Priorità dei Dataset

| Dataset | Tipologia Campioni | Priorità e Ruolo nel Progetto | Metriche associate |
| :--- | :--- | :--- | :--- |
| **FSLD (Starter subset 200–500)** | Loop isolati | **Priorità 1 (Immediata)**: prototipazione rapida end-to-end (LLM $\rightarrow$ RAG $\rightarrow$ REAPER) | $\text{TCR}_{\text{BPM}}$, $\text{ATC}_{\text{bass}}$, $\text{P}@K$, $\text{NDCG}@5$, Latenza |
| **FSLD (Full 9.455 loop)** | Loop isolati | **Priorità 2**: benchmark definitivo a catalogo completo | Stesse metriche su larga scala |
| **MedleyDB** | Stem multitraccia (108 brani) | **Priorità 3 (Opzionale)**: validazione compatibilità armonica d'insieme | Coerenza tra tracce provenienti dallo stesso brano |
| **MusicCaps / SDD** | Clip musicali complete (10s) | **Priorità 4 (Opzionale)**: confronto teorico baseline CLAP con la letteratura | $R@1$, $R@5$, $R@10$, $\text{MRR}$ |
