# Architecture

```mermaid
flowchart TD
    PDFs[Five PDF slide decks] --> Load[PDF ingestion]
    Load --> Clean[Text cleaning]
    Clean --> Chunk[150-word chunks with 20-word overlap]
    Chunk --> Meta[Source, page, chunk ID, access metadata]
    Meta --> BM25[BM25 index]
    Meta --> LSA[TF-IDF -> TruncatedSVD -> Normalizer]
    Question[Question and permission scope] --> Filter[Permission filter]
    Filter --> BM25
    Filter --> LSA
    BM25 --> Rank[BM25 ranking]
    LSA --> Vector[Vector ranking]
    Rank --> RRF[Reciprocal Rank Fusion]
    Vector --> RRF
    RRF --> Answer[Extractive answer selection]
    Answer --> Citation[Citation or exact abstention]
```

The permission mask is applied before BM25 and vector ranking. Restricted chunks
cannot reach the answer or citation stage.
