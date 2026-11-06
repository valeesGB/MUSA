# Metriche di Valutazione del Modulo RAG Multimodale (MUSA)

Current operational definitions are frozen in [benchmark v1](../../benchmarks/v1/protocol.md); the historical proposals below do not override them.

## State

Metric definitions and historical evaluation proposals from 2026-11-04; no results.
The current automatic-only scope in [RM-001](../roadmaps/RM-001-multimodal-retrieval.md)
supersedes the broader LLM/DAW workflow described below. Inputs are English text
and explicit constraints. Role precision requires audited label provenance;
filter compliance alone does not independently validate labels or musical quality.

Semantic Recall@k, stylistic MRR/NDCG and perceived relevance cannot be claimed
without independent relevance judgments. All target values below are untested
hypotheses. The graded harmonic/Camelot policy is a historical proposal; the
roadmap proposes exact-key matching initially and opt-in half/double-tempo matching.
LLM decomposition, multitrack latency and ensemble/REAPER validation are deferred.
Current latency planning separates encoding and retrieval, cold/warm runs, median/p95.

TODO: freeze aggregation/denominators, handling of fewer than k or empty results,
eligible annotation subsets, and thresholds before running the benchmark. The
formulas below are retained definitions/proposals, not a finalized executable protocol.

## Updated

2026-11-05.

## Related records

[Evaluation index](index.md), [ablation proposal](ablation-study.md),
[TASK-001](../tasks/TASK-001-catalog-audit.md), and [context](../context.md).

## Historical metric proposal — read with the scope above

Questo documento definisce il framework di valutazione quantitativo per il modulo di retrieval multimodale di MUSA. Il sistema riceve una richiesta utente in linguaggio naturale (es. *"crea una base jazz anni 80 bass boosted"*), la scompone tramite LLM in una serie di query strutturate per ciascuna traccia (basso, batteria, tastiere, ecc.) e interroga la libreria audio combinando **metadati di catalogo**, **descrittori acustici estratti via `librosa`** ed **embedding semantici audio-testo (CLAP)**.

La valutazione quantitativa del sistema si concentra sulle prime due dimensioni operative, mentre l'analisi comparativa dell'architettura è trattata separatamente nello studio di ablazione:
1. **Soddisfacimento dei vincoli acustici e tecnici (Filtri e `librosa`)** [Attivo]
2. **Qualità del recupero semantico e categorico (IR Metrics)** [Attivo]
3. **Efficienza e latenza del retrieval** [Attivo]
4. **Coerenza globale dell'arrangiamento multitraccia** [Estensione futura]

> [!NOTE]
> Il protocollo sperimentale per il confronto tra le diverse configurazioni del sistema è documentato separatamente in [docs/evaluation/ablation-study.md](ablation-study.md).

---

## 1. Vincoli Acustici e Tecnici (Acoustic & Technical Constraint Satisfaction)

Queste metriche misurano la capacità del sistema di rispettare i vincoli fisici e temporali necessari per l'inserimento diretto dei campioni nella Digital Audio Workstation (DAW REAPER).

### 1.1 Tempo Compliance Rate ($\text{TCR}_{\text{BPM}}$)
Misura la frazione di loop recuperati il cui tempo stimato (da `librosa.beat.beat_track` o metadati di catalogo) cade entro una finestra di tolleranza rispetto al BPM target generato dall'LLM.
$$\text{TCR}_{\text{BPM}} = \frac{1}{|Q|} \sum_{q \in Q} \mathbb{I}\left( \frac{|BPM_{\text{rec}} - BPM_{\text{target}}|}{BPM_{\text{target}}} \le \delta \right)$$
* **Parametri standard**: $\delta = 0.04$ (tolleranza $\pm 4\%$, allineata ai benchmark MIR per audio loop come FSLD).
* **Ottava di tempo**: è possibile considerare ammissibili anche i multipli interi (tempo dimezzato $BPM / 2$ o raddoppiato $2 \cdot BPM$).

### 1.2 Harmonic Compatibility Rate ($\text{HCR}$)
Per i campioni tonali (basso, accordi, synth lead), valuta la compatibilità armonica tra la tonalità del campione recuperato e la tonalità target del brano definita dall'LLM.
$$\text{HCR} = \frac{1}{|Q_{\text{tonal}}|} \sum_{q \in Q_{\text{tonal}}} \text{HarmonicMatch}(Key_{\text{rec}}, Key_{\text{target}})$$
dove $\text{HarmonicMatch} \in \{0, 0.5, 1\}$:
* $1.0$: tonalità identica (es. Re minore $\rightarrow$ Re minore).
* $0.5$: relazione armonica compatibile (tonalità relativa maggiore/minore o vicina sulla Ruota di Camelot / Circolo delle Quinte).
* $0.0$: tonalità dissonante o non compatibile.

### 1.3 Acoustic Target Compliance ($\text{ATC}_{\text{feature}}$)
Verifica il rispetto di vincoli fisici continui estratti con `librosa`, come nel caso della direttiva *"bass boosted"*.

* **Low-Frequency Energy Ratio ($\text{LFER}$)**:
  Rapporto tra l'energia RMS nella banda delle basse frequenze ($20\text{--}250\text{ Hz}$) e l'energia RMS complessiva dello spettrogramma:
  $$\text{LFER} = \frac{\int_{20}^{250} |S(f)|^2 \, df}{\int_{20}^{f_s/2} |S(f)|^2 \, df}$$
  Per una query con vincolo *"bass boosted"*, si calcola:
  $$\text{ATC}_{\text{bass}} = \frac{1}{|Q_{\text{bass}}|} \sum_{q \in Q_{\text{bass}}} \mathbb{I}\left( \text{LFER}(x_{\text{rec}}) \ge \tau_{\text{LFER}} \right)$$

* **Spectral Centroid Cutoff Compliance**:
  Verifica che il baricentro spettrale medio sia coerente con la richiesta (es. baricentro basso $\le 1200\text{--}1500\text{ Hz}$ per suoni scuri o concentrati sulle frequenze basse):
  $$f_c = \frac{\sum_k f_k \cdot |S(k)|}{\sum_k |S(k)|}$$

---

## 2. Metriche di Information Retrieval Semantico e Categorico

Valutano la precisione nell'assegnazione dello strumento, dello stile e dell'estetica timbrica richiesta, sfruttando i ground truth del dataset (FSLD / MedleyDB / MusicCaps).

### 2.1 Role & Instrument Precision@K ($\text{P}@K$)
Misura la percentuale di elementi nelle prime $K$ posizioni restituite per una determinata traccia che appartengono effettivamente alla famiglia strumentale richiesta dall'arrangiatore (es. traccia `bass` $\rightarrow$ tag ground truth `bass` o `electric_bass`).
$$\text{P}@K = \frac{|\{x \in \text{Top-}K \mid \text{Role}(x) = \text{Role}_{\text{query}}\}|}{K}$$
Valori standard di $K$: $K \in \{1, 3, 5\}$.

### 2.2 Recall@K ($R@1, R@5, R@10$)
Usata in particolare sul modulo di retrieval vettoriale audio-testo (CLAP): misura se il campione ideale o pertinente è presente tra i primi $K$ risultati ordinati per similarità coseno:
$$R@K = \frac{1}{|Q|} \sum_{q \in Q} \mathbb{I}\left(\text{rank}(x^*_q) \le K\right)$$

### 2.3 Mean Reciprocal Rank ($\text{MRR}$)
Quantifica la posizione media del primo risultato pienamente rilevante (che rispetta contemporaneamente ruolo strumentale, genere e vincoli acustici):
$$\text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}$$

### 2.4 Normalized Discounted Cumulative Gain ($\text{NDCG}@K$)
Per assegnare un punteggio di pertinenza graduato a ciascun campione recuperato:
* Grado 3: rispetta ruolo, vincoli acustici librosa e corrispondenza semantica CLAP.
* Grado 2: rispetta ruolo e vincoli acustici ma scarsa affinità stilistica.
* Grado 1: rispetta solo il ruolo strumentale generico.
* Grado 0: strumento o tipologia errata.
$$\text{DCG}@K = \sum_{i=1}^K \frac{2^{rel_i} - 1}{\log_2(i + 1)}, \quad \text{NDCG}@K = \frac{\text{DCG}@K}{\text{IDCG}@K}$$

---

## 3. Efficienza e Latenza di Retrieval

Misura l'impatto prestazionale della pipeline per confermarne l'usabilità interattiva nella DAW.

### 3.1 Retrieval Latency ($t_{\text{query}}$)
Tempo medio impiegato dal sistema per elaborare la scomposizione della richiesta e recuperare i candidati per l'insieme delle $M$ tracce:
$$t_{\text{total}} = t_{\text{LLM\_decompose}} + \sum_{m=1}^M \left( t_{\text{filter}} + t_{\text{vector\_search}} + t_{\text{reranking}} \right)$$
* **Target di sistema**: $t_{\text{total}} \le 2.0\text{ secondi}$ per un arrangiamento standard da 3–5 tracce.

---

## 4. Estensione Futura: Coerenza Globale dell'Arrangiamento (Ensemble Level)

> [!NOTE]
> Questa sezione rappresenta una **proposta metodologica per estensioni future** del progetto. La validazione iniziale della tesi si concentra sui vincoli delle Sezioni 1, 2 e 3; l'analisi automatica globale dell'ensemble potrà essere integrata in fasi successive di sviluppo.

Una volta inseriti i campioni nelle tracce di REAPER ($x_1, x_2, \dots, x_M$), future evoluzioni del sistema potranno quantificare la compatibilità collettiva tramite:

* **Arrangement Temporal Coherence ($\text{ATC}$)**:
  Verifica che tutte le tracce selezionate per la composizione condividano lo stesso tempo base o possano essere allineate tramite time-stretching di REAPER senza artefatti percepibili ($\Delta \text{BPM} \le 5\%$ rispetto al tempo master).
  $$\text{ATC} = \max_{i, j \in \{1, \dots, M\}} \frac{|BPM_i - BPM_j|}{BPM_{\text{master}}}$$

* **Spectral Overlap / Masking Index ($\text{SMI}$)**:
  Misura il bilanciamento spettrale dell'ensemble per verificare l'assenza di sovrapposizioni distruttive (mascheramento di frequenze) tra tracce concorrenti (ad esempio tra basso e grancassa):
  $$\text{SMI}(x_i, x_j) = \frac{\sum_k |S_i(k)| \cdot |S_j(k)|}{\sqrt{\sum_k |S_i(k)|^2} \sqrt{\sum_k |S_j(k)|^2}}$$

---

## 5. Sintesi storica: obiettivi ipotetici, non risultati

| Dimensione | Metrica | Descrizione | Target storico non validato |
| :--- | :--- | :--- | :--- |
| **Tempo / Ritmica** | $\text{TCR}_{\text{BPM}}$ | % loop entro $\pm 4\%$ dal BPM target | $> 95\%$ |
| **Armonia** | $\text{HCR}$ | Grado di compatibilità armonica tra le tracce tonali | $> 85\%$ |
| **Fisica / Acustica** | $\text{ATC}_{\text{feature}}$ | Rispetto soglie `librosa` (LFER per bass boost, baricentro) | $> 90\%$ |
| **Ruolo Strumentale** | $\text{P}@1, \text{P}@5$ | Precisione di classificazione ruolo / strumento | $> 90\%$ |
| **Ranking Semantico** | $\text{NDCG}@5$ | Qualità graduata dell'ordinamento ibrido | $> 0.80$ |
| **Latenza** | $t_{\text{total}}$ | Tempo complessivo di retrieval per $M$ tracce | $< 2.0\text{ s}$ |
