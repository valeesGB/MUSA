# Alternative datasets (deferred)

## State

Deferred proposals from 2026-11-04, outside the confirmed first retrieval deliverable.
The descriptions and historical priority table below are retained for reference;
counts, permissions, contamination claims, and quoted benchmark values require
source verification before reuse. They are neither local measurements nor adopted
benchmarks. FSLD is the only initial library; see [context](../context.md).

## Updated

2026-11-05.

## Related records

[Dataset index](index.md), [FSLD](fsld.md), and [RM-001](../roadmaps/RM-001-multimodal-retrieval.md).

## Historical descriptions

## 2. Dataset Secondario di Validazione Multitraccia: MedleyDB

* **Riferimento accademico**: Bittner et al., *"MedleyDB: A Multitrack Dataset for Annotation-Intensive MIR Research"*, ISMIR 2014.
* **Hosting**: NYU Music and Audio Research Laboratory (MARL).
* **Licenza**: Non commerciale per ricerca accademica.
* **Dimensione**: 108 brani musicali completi registrati in multitraccia, suddivisi per genere (incluso **Jazz**, Rock, Pop, Classica).

### 2.1 Ruolo in MUSA
Mentre FSLD raccoglie loop eterogenei, MedleyDB fornisce **stem isolati provenienti dalla stessa registrazione musicale** (es. traccia di contrabbasso jazz registrata in simultanea con batteria jazz a spazzole e pianoforte):
* **Ground Truth di Compatibilità Armonica e Stilistica**: consente di verificare se, a fronte di una richiesta di arrangiamento completo (es. *"base jazz"*), il sistema recupera stem che provengono dallo stesso brano o da contesti musicalmente compatibili.
* **Valutazione di Mascheramento Spettrale**: fornisce registrazioni reali bilanciate per testare l'indice di sovrapposizione spettrale ($\text{SMI}$) descritto nelle estensioni future di [docs/evaluation/retrieval-metrics.md](../evaluation/retrieval-metrics.md).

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

## Historical priority table — superseded for the first deliverable

## 5. Sintesi della Priorità dei Dataset

| Dataset | Tipologia Campioni | Priorità e Ruolo nel Progetto | Metriche associate |
| :--- | :--- | :--- | :--- |
| **FSLD (Starter subset 200–500)** | Loop isolati | **Priorità 1 (Immediata)**: prototipazione rapida end-to-end (LLM $\rightarrow$ RAG $\rightarrow$ REAPER) | $\text{TCR}_{\text{BPM}}$, $\text{ATC}_{\text{bass}}$, $\text{P}@K$, $\text{NDCG}@5$, Latenza |
| **FSLD (Full 9.455 loop)** | Loop isolati | **Priorità 2**: benchmark definitivo a catalogo completo | Stesse metriche su larga scala |
| **MedleyDB** | Stem multitraccia (108 brani) | **Priorità 3 (Opzionale)**: validazione compatibilità armonica d'insieme | Coerenza tra tracce provenienti dallo stesso brano |
| **MusicCaps / SDD** | Clip musicali complete (10s) | **Priorità 4 (Opzionale)**: confronto teorico baseline CLAP con la letteratura | $R@1$, $R@5$, $R@10$, $\text{MRR}$ |
