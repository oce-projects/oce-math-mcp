# Level 38: embeddings and search: similarity, BM25, rank fusion, recall and nDCG, vector indexes, product quantization, MaxSim

[All the levels](README.md). Generated page.

## `retrieval`

### `vector_similarity`

Cosine similarity of vectors, embeddings.

In short: query, vectors (rows), metric cosine, dot or euclidean, dimensions (use only the first ones, Matryoshka), top (10), names. mmr_select (relevant but different): query, vectors, count (5), balance (0.5), names

Keys: dimensions, metric (cosine|dot|euclidean), names, query, top, vectors

```json
{"operation": "vector_similarity", "params": {"query": [1.0, 2.0, 0.5], "vectors": [[2.0, 4.0, 1.0], [1.0, 2.0, 0.0], [3.0, -1.0, 9.0], [1.0, 1.8, 0.5]], "dimensions": 2}}
```

### `mmr_select`

Select different results, maximal marginal relevance.

Keys: balance, count, names, query, vectors

```json
{"operation": "mmr_select", "params": {"query": [0.8955, -0.153, 1.086, -0.5259], "vectors": [[1.053, 1.776, -2.553, -0.138], [1.014, 1.352, 0.6538, 1.497], [0.29, 0.5513, 0.1787, -1.074], [-0.8466, 0.3796, -0.5802, 1.272], [1.292, 1.799, -0.02607, 1.384], [-0.9058, -0.8163, 0.0813, 0.2814], [-1.599, -1.731, 0.3551, -0.8622], [1.208, 0.3945, 0.3072, 0.2084]], "count": 20, "balance": 1}}
```

### `bm25_scores`

BM25 text search score.

In short: query and documents (texts), method bm25 or tf_idf, k1 (1.2), b (0.75), names, top

Keys: b, documents, k1, method (bm25|tf_idf), names, query, top

```json
{"operation": "bm25_scores", "params": {"query": "cat", "documents": ["The cat sat on the mat", "The dog chased the cat, the cat ran", "Birds fly", "A mat for a dog and a bird"]}}
```

### `rank_fusion`

Fusion of rankings, RRF.

In short: rankings (lists of items, RRF) with k (60), or scores [{"item": score}, ...]; weights

Keys: k, rankings, scores, weights

```json
{"operation": "rank_fusion", "params": {"scores": [{"x": 10, "y": 5, "z": 0}, {"y": 0.9, "x": 0.8}], "weights": [1, 0.4]}}
```

### `retrieval_metrics`

Recall, precision, NDCG, MRR of a search.

In short: rankings (one list, or one a query), relevant (right items, or {"item": grade}), k (10), gain exponential or linear

Keys: gain (exponential|linear), k, rankings, relevant

```json
{"operation": "retrieval_metrics", "params": {"rankings": [["a", "b", "c", "d", "e"], ["x", "y", "z"]], "relevant": [["b", "d", "q"], ["n"]], "k": 4}}
```

### `index_size`

Memory of a vector index.

In short: vectors, dimensions, kind flat, half, int8, binary, ivf, hnsw, pq or ivf_pq, links (32), parts, code_bits (8), lists, id_bytes, text_bytes

Keys: code_bits, dimensions, id_bytes, kind (flat|half|int8|binary|ivf|hnsw|pq|ivf_pq), links, lists, parts, text_bytes, vectors

```json
{"operation": "index_size", "params": {"vectors": 1000000, "dimensions": 768, "kind": "ivf_pq", "parts": 96, "code_bits": 4, "lists": 100}}
```

### `search_cost`

Cost of a vector search, HNSW, IVF.

In short: vectors, dimensions, bytes_per_value (4), bandwidth, queries, lists with probes (IVF), or links with search_width (HNSW)

Keys: bandwidth, bytes_per_value, dimensions, links, lists, probes, queries, search_width, vectors

```json
{"operation": "search_cost", "params": {"vectors": 1000000, "dimensions": 1000, "bandwidth": [40, "GB/s"], "lists": 2000, "probes": 10, "bytes_per_value": 1}}
```

### `product_quantization`

Product quantization of vectors.

In short: vectors, codebooks (for each part its centres), query. maxsim_score (ColBERT): query, document (rows, one a token), normalize yes or no. contrastive_loss (InfoNCE): queries and documents (rows), or similarities, temperature (0.05), symmetric yes or no

Keys: codebooks, query, vectors

```json
{"operation": "product_quantization", "params": {"vectors": [[-1.523, 2.343, -0.09403, -0.3851, 0.8108], [-0.8914, 0.7676, -1.171, 0.5452, -1.044], [-1.837, -0.5938, -1.464, 0.5533, 0.02167], [0.5094, 0.0913, -0.3539, 0.02813, 1.052], [-0.1831, -0.762, -0.9699, -0.2217, -0.7497], [1.881, -1.179, -1.082, -0.3059, 0.65]], "codebooks": [[[-0.8028, 0.2428], [-1.656, 0.6561], [1.143, -0.4526], [0.4305, 0.2509], [-0.3944, -0.8624]], [[-2.033, 1.41, -0.04763], [2.522, 0.8262, 0.2778], [-0.6574, 1.392, -0.5063], [1.57, -0.3984, 0.186]]], "query": [-0.2681, -0.9579, -0.8069, -0.3508, 0.9734]}}
```

### `maxsim_score`

Late interaction score, ColBERT.

Keys: document, normalize (yes|no), query

```json
{"operation": "maxsim_score", "params": {"query": [[1, 0], [1, 1]], "document": [[2, 0.1], [0, 3], [1, 2]], "normalize": "no"}}
```

### `contrastive_loss`

Contrastive loss of embeddings, InfoNCE.

Keys: documents, queries, similarities, symmetric, temperature

```json
{"operation": "contrastive_loss", "params": {"similarities": [[0.9988, 0.0], [0.7415, 0.7071]], "temperature": 0.05}}
```
