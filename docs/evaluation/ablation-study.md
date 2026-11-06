# Studio di Ablazione del Modulo RAG Multimodale (MUSA)

Current operational definitions are frozen in [benchmark v1](../../benchmarks/v1/protocol.md); the historical proposals below do not override them.

## State

Planned comparisons, not executed experiments. The A–D architecture comparisons
remain candidates under [RM-001](../roadmaps/RM-001-multimodal-retrieval.md), which
also proposes D without BM25 to isolate the lexical branch. No improvement or
latency result has been measured. The numerical matrix and success thresholds
below are illustrative, untested predictions retained from 2026-11-04.

The roadmap supersedes the Italian multitrack/LLM prompt workflow for the first
deliverable: freeze English text queries plus explicit constraints, separate
development/evaluation sets, include impossible requests, and report coverage,
empty results and failures. Stylistic NDCG/semantic Recall require independent
judgments and are excluded from current claims. Completion requires reproducible
evaluation, not a predetermined win for Config D. REAPER validation is deferred.
TODO: freeze benchmark queries, configurations, thresholds and eligible labels
after [TASK-001](../tasks/TASK-001-catalog-audit.md).

## Updated

2026-11-05.

## Related records

[Evaluation index](index.md), [metrics](retrieval-metrics.md),
[design](../design/multimodal-retrieval.md), and [context](../context.md).

## Historical comparison proposal — superseded where noted above

Questo documento definisce il protocollo sperimentale dello **studio di ablazione** per il modulo di retrieval multimodale di MUSA. L'obiettivo è isolare il contributo relativo di ciascun componente dell'architettura proposta (metadati di catalogo, feature acustiche estratte con `librosa`, embedding audio-testo CLAP e ricerca lessicale BM25) rispetto alle prestazioni complessive di recupero.

Le metriche di riferimento utilizzate per valutare ciascuna configurazione sono definite in [docs/evaluation/retrieval-metrics.md](retrieval-metrics.md).

---

## 1. Domande di Ricerca dello Studio

Lo studio di ablazione intende rispondere empiricamente a tre domande di ricerca fondamentali:

* **RQ1 (Impatto dei descrittori acustici)**: In che misura l'integrazione di feature fisiche estratte dal segnale (`librosa`: LFER per il bass boost, baricentro spettrale, BPM) migliora il tasso di soddisfacimento dei vincoli rispetto al solo testo proiettato in CLAP?
* **RQ2 (Ruolo della componente lessicale)**: La combinazione di ricerca lessicale su tag/metadati (BM25) con la similarità vettoriale densa (CLAP) riduce gli errori di categorizzazione dello strumento rispetto al solo spazio denso?
* **RQ3 (Efficienza e trade-off computazionale)**: Qual è l'impatto della fusione a più rami (filtri catalogo + verifica acustica + kNN vettoriale) sulla latenza complessiva di retrieval rispetto a un approccio a ramo singolo?

---

## 2. Configurazioni a Confronto

Per isolare il valore aggiunto di ciascuna componente, vengono definite quattro configurazioni architetturali:

| Configurazione | Descrizione | Ramo Catalogo & Filtri | Ramo Acustico (`librosa`) | Ramo Vettoriale (CLAP) | Ramo Lessicale (BM25) | Fusione / Reranking |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Config A (Baseline Solo CLAP)** | Retrieval cross-modale denso puro senza vincoli | ❌ | ❌ | ✅ | ❌ | Top-K per similarità coseno |
| **Config B (Solo Metadati & `librosa`)** | Filtri booleani e soglie numeriche su segnale | ✅ | ✅ | ❌ | ❌ | Ordinamento su LFER / metadati |
| **Config C (Ibrido Standard Testo-Audio)** | RAG multimodale convenzionale senza feature acustiche | ✅ | ❌ | ✅ | ✅ | Reciprocal Rank Fusion (RRF) |
| **Config D (MUSA Full Hybrid)** | Architettura completa proposta nella tesi | ✅ | ✅ | ✅ | ✅ | Filtri duri + Pruning acustico + RRF su CLAP e BM25 |

### Dettaglio delle Configurazioni

1. **Config A — Baseline Solo CLAP**:
   * La richiesta testuale della traccia generata dall'LLM (es. *"80s jazz electric bass groove, deep low-end"*) viene codificata direttamente dall'encoder testuale di CLAP.
   * Si calcola la similarità coseno con tutti i vettori audio dell'indice.
   * *Comportamento atteso*: eccellente pertinenza stilistica percepita, ma frequenti violazioni sul tempo esatto (BPM) e varianza elevata nella reale concentrazione di basse frequenze.

2. **Config B — Solo Metadati e Descrittori Acustici (`librosa`)**:
   * Si applicano unicamente i filtri categorici del catalogo (`role == "bass"`, `bpm BETWEEN 110 AND 125`) e la soglia minima sul rapporto di energia a basse frequenze ($\text{LFER} \ge 0.45$).
   * *Comportamento atteso*: conformità tecnica del 100% sui vincoli misurabili, ma incapacità di discriminare stili musicali specifici (es. un basso synth EDM viene considerato equivalente a un contrabbasso jazz se condividono BPM ed energia sulle basse).

3. **Config C — Ibrido Standard Testo-Audio (Senza feature di segnale)**:
   * Combina filtri di catalogo, BM25 sui tag e similarità vettoriale CLAP, omettendo l'analisi di segnale `librosa`.
   * *Comportamento atteso*: buon compromesso per richieste generiche, ma incapacità di validare direttive acustiche continue come *"bass boosted"* o *"asciutto/dry"*, affidandosi unicamente alla presenza di tag testuali spesso non standardizzati.

4. **Config D — MUSA Full Hybrid (Architettura Proposta)**:
   * Flusso a due stadi:
     1. **Filtraggio duro & Pruning acustico**: selezione dei candidati ammissibili per BPM, tonalità e riserva spettrale (`librosa`).
     2. **Scoring multimodale e Fusione**: recupero parallelo CLAP + BM25 sui candidati ammissibili e combinazione tramite Reciprocal Rank Fusion (RRF).

---

## 3. Protocollo di Test e Query Benchmark

Lo studio viene condotto su un set bilanciato di **query multitraccia** generate a partire da prompt di produzione realistici, tra cui:

1. **Prompt 1 (Stile & Modifica spettrale)**:
   * *Prompt*: «Crea una base jazz anni 80 bass boosted»
   * *Tracce valutate*:
     * Traccia Basso: richiesta `bass`, stile `80s jazz`, vincolo acustico $\text{LFER} \ge 0.45$.
     * Traccia Batteria: richiesta `drums`, stile `jazz swing`, vincolo tempo $BPM \in [110, 125]$.
     * Traccia Armonia: richiesta `keys`/`electric piano`, stile `jazz chords`.
2. **Prompt 2 (Timbro acustico & Dinamica)**:
   * *Prompt*: «Loop di batteria hip-hop asciutto e scuro a 90 BPM»
   * *Tracce valutate*: richiesta `drums`, vincolo tempo $BPM \in [88, 92]$, baricentro spettrale $f_c \le 1800\text{ Hz}$, assenza di riverbero.
3. **Prompt 3 (Chiave armonica & Ruolo melodico)**:
   * *Prompt*: «Riff di chitarra funk brillante in Re minore a 115 BPM»
   * *Tracce valutate*: richiesta `guitar`, tonalità `Dm`, vincolo $f_c \ge 2500\text{ Hz}$.

---

## 4. Predizioni illustrative storiche — nessun risultato misurato

La tabella conserva predizioni non verificate per le [metriche proposte](retrieval-metrics.md);
non descrive esperimenti eseguiti:

| Metrica | Config A (Solo CLAP) | Config B (Solo Filtri/Librosa) | Config C (Ibrido senza Librosa) | Config D (MUSA Full Hybrid) |
| :--- | :---: | :---: | :---: | :---: |
| **Tempo Compliance ($\text{TCR}_{\text{BPM}}$)** | Basso ($\approx 25\text{--}40\%$) | **Alto ($> 98\%$)** | **Alto ($> 95\%$)** | **Alto ($> 98\%$)** |
| **Acoustic Compliance ($\text{ATC}_{\text{bass}}$)** | Medio ($\approx 50\text{--}60\%$) | **Alto ($> 95\%$)** | Medio ($\approx 60\text{--}70\%$) | **Alto ($> 95\%$)** |
| **Role Precision ($\text{P}@1$)** | Medio-Alto ($\approx 80\%$) | Alto ($> 90\%$) | Alto ($> 90\%$) | **Massimo ($> 95\%$)** |
| **Ranking Semantico ($\text{NDCG}@5$)** | Discreto ($\approx 0.65$) | Basso ($\approx 0.40$) | Buono ($\approx 0.75$) | **Ottimale ($> 0.85$)** |
| **Latenza di query ($t_{\text{query}}$)** | Minima ($< 50\text{ ms}$) | Minima ($< 20\text{ ms}$) | Bassa ($< 80\text{ ms}$) | Accettabile ($< 150\text{ ms}$) |

---

## 5. Criteri di successo storici — superati per il primo deliverable

La valutazione riproducibile prevista da [RM-001](../roadmaps/RM-001-multimodal-retrieval.md)
non richiede una vittoria predeterminata né validazione stilistica/REAPER.
I criteri originari seguenti sono conservati come proposta storica:

L'approccio MUSA risulterà validato con successo se la **Config D**:
1. Mostra un miglioramento statisticamente significativo su $\text{NDCG}@5$ rispetto a tutte le baseline parziali.
2. Mantiene $\text{TCR}_{\text{BPM}} \ge 95\%$ e $\text{ATC}_{\text{bass}} \ge 90\%$, superando i limiti del solo CLAP.
3. Mantiene la latenza per l'estrazione dell'intero set di tracce inferiore a $2.0$ secondi, rendendolo fruibile in tempo reale all'interno di REAPER tramite MCP.
