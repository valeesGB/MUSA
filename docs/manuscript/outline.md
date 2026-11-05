# Scaletta della Tesi di Laurea (MUSA)

## State

Writing proposal and page budget from 2026-11-04; not a report of completed experiments
or a verified university format. Preserve the roughly 40-page aim and 10-page
experimental chapter as recorded planning choices; exact institutional requirements
remain open in [context](../context.md).

The broader LLM planner, composition, REAPER workflow, qualitative listening,
500-loop example and assumed macOS setup below are historical proposals.
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md) narrows the first deliverable to
English text/constraints, a 400-loop proxy then the full library, and automatic-only
evaluation. Semantic targets are not results. TODO: align the chapter plan with
that scope when manuscript work resumes; this migration changes no LaTeX content.

## Updated

2026-11-05.

## Related records

[Manuscript index](index.md), [export instructions](exports.md), and
[evaluation proposals](../evaluation/index.md).

## Historical outline and page budget

**Titolo provvisorio**: *MUSA: Agente per la composizione musicale con RAG multimodale audio-testo e controllo della DAW tramite MCP*  
**Corso di Laurea**: Ingegneria Informatica (Laurea Triennale) — Università degli Studi di Napoli Federico II  
**Budget complessivo**: **~40 pagine di corpo testo**, di cui **10 pagine dedicate alla sezione sperimentale**.

---

## Ripartizione del Budget Pagine

| Sezione / Capitolo | Titolo | Pagine previste | Focus tematico |
| :--- | :--- | :---: | :--- |
| **Frontmatter** | Frontespizio, Indice, Abstract esteso | *(fuori conteggio)* | Già impaginato con figure pipeline e schemi TikZ |
| **Capitolo 1** | Introduzione e Obiettivi | **4 pag.** | Contesto, limiti dei modelli attuali, motivazione e proposta MUSA |
| **Capitolo 2** | Stato dell'Arte e Tecnologie Abilitanti | **7 pag.** | RAG, MIR & `librosa`, CLAP, MCP e REAPER |
| **Capitolo 3** | Architettura del Sistema MUSA | **11 pag.** | Indicizzazione, Query Planner LLM, Retrieval ibrido a 3 livelli |
| **Capitolo 4** | **Valutazione Sperimentale e Risultati** | **10 pag.** | **Dataset FSLD, metriche, ablazione a 4 vie e validazione DAW** |
| **Capitolo 5** | Conclusioni e Sviluppi Futuri | **3 pag.** | Sintesi risultati, limiti, estensioni (coerenza ensemble) |
| **Backmatter** | Bibliografia | **~2 pag.** | Riferimenti verificati |
| **TOTALE** | | **~37–40 pag.** | **Esattamente 10 pag. sperimentali** |

---

## Dettaglio dei Capitoli e delle Sezioni

### Capitolo 1 — Introduzione e Motivazione (~4 pagine)
* **1.1 Il contesto dell'AI generativa nella musica (1 pag.)**
  * Evoluzione dai modelli simbolici (MIDI) ai modelli generativi audio end-to-end (MusicLM, AudioLDM).
  * Il paradigma del produttore musicale: lavoro per tracce, loop, campioni e timeline in DAW.
* **1.2 Limiti degli approcci attuali (1 pag.)**
  * Modelli generativi black-box: rendering audio indivisibile, allucinazioni timbriche, impossibilità di editing chirurgico o riarrangiamento traccia per traccia.
  * Disconnessione tra modelli linguistici e strumenti di produzione professionale (DAW).
* **1.3 La proposta MUSA (1 pag.)**
  * Unire la pianificazione compositiva dell'LLM a un RAG multimodale su campioni reali e all'automazione DAW tramite Model Context Protocol (MCP) su REAPER.
* **1.4 Obiettivi della tesi e struttura dell'elaborato (1 pag.)**
  * Domande di ricerca, contributi specifici del lavoro e guida alla lettura dei capitoli.

---

### Capitolo 2 — Stato dell'Arte e Tecnologie Abilitanti (~7 pagine)
* **2.1 Retrieval-Augmented Generation e Ricerca Multimodale (1.5 pag.)**
  * Fondamenti di RAG testuale e passaggio al RAG multimodale audio-testo.
  * Fusione ibrida: ranking lessicale (BM25) vs vettoriale denso e Reciprocal Rank Fusion (RRF).
* **2.2 Music Information Retrieval (MIR) e Descrittori di Segnale (2 pag.)**
  * Rappresentazioni tempo-frequenza: STFT, Mel-Spectrogram, CQT.
  * Estrazione con `librosa`: stima di tempo/BPM, profili armonici (chroma), dinamica RMS.
  * Descrittori spettrali per proprietà timbriche: Low-Frequency Energy Ratio (LFER per il *bass boost*), Spectral Centroid e Rolloff.
* **2.3 Spazi Condivisi Audio-Testo: CLAP (1.5 pag.)**
  * Architettura Contrastive Language-Audio Pretraining (LAION-CLAP / MS-CLAP).
  * Capacità semantiche, generalizzazione zero-shot e limiti intrinseci nella stima di vincoli fisici continui.
* **2.4 Controllo della DAW e Model Context Protocol (MCP) (1 pag.)**
  * Automazione delle DAW tradizionali (ReaScript, OSC, MIDI) vs protocolli basati su agenti.
  * Il protocollo MCP come ponte tra LLM e le API di REAPER.
* **2.5 Sintesi dei limiti della letteratura e posizionamento di MUSA (1 pag.)**

---

### Capitolo 3 — Architettura e Metodologia di MUSA (~11 pagine)
* **3.1 Panoramica dell'Architettura (1.5 pag.)**
  * Descrizione del ciclo complessivo (riferimento alla pipeline generale del sistema).
  * Separazione tra fase offline (indicizzazione) e fase online (interazione, retrieval, composizione).
* **3.2 Ingestione della Libreria e Indicizzazione Offline (3 pag.)**
  * Granularità di campione: loop, one-shot e metadati tecnici.
  * Schema del catalogo: identificatore univoco `sample_id`, checksum, parametri di estrazione e tracciabilità.
  * Estrazione parallela: indici lessicali (tag di catalogo), vettoriali (CLAP) e tabellari (`librosa`).
  * Gestione dei valori mancanti e intervalli di confidenza.
* **3.3 Query Planning e Decomposizione con LLM (2.5 pag.)**
  * Ruolo dell'LLM come arrangiatore: traduzione dal prompt in linguaggio naturale (es. *«base jazz anni 80 bass boosted»*) a uno schema di sessione multitraccia.
  * Formalizzazione delle sotto-query per traccia: filtri rigidi di catalogo, vincoli acustici continui (soglie LFER e centroide) e prompt semantico per CLAP.
* **3.4 Motore di Retrieval Multimodale Ibrido (2.5 pag.)**
  * Fase 1: Filtraggio duro booleano (BPM, tonalità, ruolo strumentale).
  * Fase 2: Potatura acustica su descrittori di segnale (`librosa`).
  * Fase 3: Ricerca vettoriale CLAP e lessicale BM25 sui candidati ammissibili.
  * Fase 4: Fusione dei ranghi (RRF), deduplicazione e selezione top-$K$.
* **3.5 Integrazione con la DAW tramite MCP (1.5 pag.)**
  * Architettura del server MCP per REAPER.
  * Creazione tracce, instanziazione dei file audio come media item, time-stretching automatico e posizionamento temporale.

---

### Capitolo 4 — Valutazione Sperimentale e Risultati (10 PAGINE ESATTE)
* **4.1 Obiettivi della Valutazione e Domande di Ricerca (1 pag.)**
  * RQ1: Efficacia di `librosa` nel soddisfare vincoli fisici rispetto al solo CLAP.
  * RQ2: Ruolo della ricerca lessicale combinata a quella densa.
  * RQ3: Efficienza computazionale e latenza della pipeline ibrida.
* **4.2 Setup Sperimentale e Dataset (1.5 pag.)**
  * Il Freesound Loop Dataset (FSLD): caratteristiche, annotazioni ground truth e licenza.
  * Lo *Starter Subset* di 500 loop bilanciati (basso, batteria, tastiere, lead).
  * Setup hardware e software di test (ambiente macOS, REAPER, checkpoint CLAP).
* **4.3 Metriche di Valutazione Quantitative (1.5 pag.)**
  * Tempo Compliance Rate ($\text{TCR}_{\text{BPM}} \pm 4\%$) e Harmonic Compatibility Rate ($\text{HCR}$).
  * Acoustic Target Compliance: $\text{ATC}_{\text{bass}}$ (LFER) e Spectral Centroid.
  * Metriche IR: Role Precision $\text{P}@K$, Recall@K, $\text{MRR}$ e $\text{NDCG}@5$.
  * Misurazione della latenza end-to-end ($t_{\text{total}}$).
* **4.4 Studio di Ablazione delle Componenti (3 pag.)**
  * Confronto quantitativo sistematico tra le 4 configurazioni:
    * *Config A*: Baseline Solo CLAP.
    * *Config B*: Solo Metadati & `librosa`.
    * *Config C*: Ibrido Standard Testo-Audio (senza `librosa`).
    * *Config D*: MUSA Full Hybrid.
  * Tabella comparativa dei risultati numerici su tutte le metriche.
  * Analisi dettagliata sui prompt di test (es. analisi della traccia di basso per la query *«bass boosted»*).
* **4.5 Validazione Qualitativa del Workflow in REAPER (1.5 pag.)**
  * Caso studio reale: dal prompt utente all'apertura del progetto in REAPER.
  * Analisi della sessione generata: screenshot della timeline, allineamento dei loop, coerenza acustica all'ascolto.
* **4.6 Discussione e Limiti Riscontrati (1.5 pag.)**
  * Analisi dei casi di fallimento (es. errori di ottava sul tempo in loop sincopati, ambiguità timbriche).
  * Trade-off tra selettività dei filtri acustici e varietà semantica.

---

### Capitolo 5 — Conclusioni e Sviluppi Futuri (~3 pagine)
* **5.1 Sintesi del Lavoro e Risultati Raggiunti (1 pag.)**
  * Risposta alle domande di ricerca iniziali e bilancio del prototipo MUSA.
* **5.2 Implicazioni per la Produzione Musicale Assistita (0.5 pag.)**
  * Il valore del paradigma "campioni reali editabili" rispetto all'AI generativa black-box.
* **5.3 Sviluppi Futuri ed Estensioni (1.5 pag.)**
  * Metriche di ensemble e coerenza d'insieme (Arrangement Temporal Coherence e Spectral Masking Index).
  * Integrazione di dataset multitraccia completi (MedleyDB) e loop di feedback attivo dell'utente dalla DAW.

---

## Pagine Preliminari e Finali
* **Frontespizio e Dedica**: 2 pag.
* **MUSA / Abstract Esteso**: 5 pag. (già presente in `thesis/chapters/00-abstract.tex` con i diagrammi TikZ).
* **Indice generale**: 2 pag.
* **Bibliografia e Sitografia**: 2 pag. (riferimenti verificati con chiavi BibTeX conformi).
