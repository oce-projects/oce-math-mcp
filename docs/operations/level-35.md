# Level 35: tokenizers and context: BPE, WordPiece, Unigram, UTF-8, token statistics, chunks, context and price

[All the levels](README.md). Generated page.

## `tokenizers`

### `bpe_train`

Train a byte pair tokenizer.

In short: words with their counts {"hug": 10, "pug": 5}, or text; merges (how many, 10), unit character or byte, end_of_word (as </w>), min_count

Keys: end_of_word, merges, min_count, text, unit (character|byte), words

```json
{"operation": "bpe_train", "params": {"words": {"hug": 10, "pug": 5, "pun": 12, "bun": 4, "hugs": 5}, "merges": 3}}
```

### `bpe_encode`

Encode a text with byte pair merges.

In short: text, merges (list of pairs in order: ["u g", "h ug"]), unit, end_of_word

Keys: end_of_word, merges, text, unit (character|byte)

```json
{"operation": "bpe_encode", "params": {"text": "low", "merges": [["w", "</w>"]], "end_of_word": "</w>"}}
```

### `wordpiece_train`

Train a WordPiece tokenizer.

In short: words or text, merges, prefix (##)

Keys: merges, prefix, text, words

```json
{"operation": "wordpiece_train", "params": {"words": {"hug": 10, "pug": 5, "pun": 12, "bun": 4, "hugs": 5}, "merges": 3}}
```

### `wordpiece_encode`

Encode a text with WordPiece.

In short: text, vocabulary (list), prefix, unknown ([UNK]). unigram_encode (best cut by Viterbi): text, counts {"h": 15, "ug": 20} or log_probabilities

Keys: prefix, text, unknown, vocabulary

```json
{"operation": "wordpiece_encode", "params": {"text": "bum", "vocabulary": ["b", "h", "p", "##g", "##n", "##s", "##u", "##gs", "hu", "hug"], "unknown": "?"}}
```

### `unigram_encode`

Tokenization with unigram, best segmentation.

Keys: counts, log_probabilities, text

```json
{"operation": "unigram_encode", "params": {"text": "pug", "counts": {"h": 15, "u": 36, "g": 20, "hu": 15, "ug": 20, "p": 17, "pu": 17, "n": 16, "un": 16, "b": 4, "bu": 4, "s": 5, "hug": 15, "gs": 5, "ugs": 5}}}
```

### `utf8_bytes`

UTF-8 bytes of a text.

In short: text, or hex. token_statistics (entropy): tokens (list) or counts, characters

Keys: hex, text

```json
{"operation": "utf8_bytes", "params": {"text": "aé€𝄞ż߿ࠀ￿𐀀"}}
```

### `token_statistics`

Statistics of tokens, characters for each token.

Keys: characters, counts, tokens

```json
{"operation": "token_statistics", "params": {"tokens": ["a", "a", "bb", "c", "a", "bb", "c", "a"]}}
```

### `vocabulary_growth`

Growth of the vocabulary, Heaps and Zipf.

In short: Zipf with vocabulary, exponent (1), top (coverage of the first ones), rank, total; Heaps with k and beta, or sizes and different (lists) to fit them

Keys: beta, different, exponent, k, rank, sizes, top, total, vocabulary

```json
{"operation": "vocabulary_growth", "params": {"sizes": [1000, 10000, 100000], "different": [1262, 5024, 20000], "total": 1000000}}
```

### `chunk_plan`

Split a document into chunks with overlap.

In short: tokens, chunk, overlap, minimum (new tokens of the last chunk), bytes_per_chunk

Keys: bytes_per_chunk, chunk, minimum, overlap, tokens

```json
{"operation": "chunk_plan", "params": {"tokens": 1000, "chunk": 300, "overlap": 50, "bytes_per_chunk": 4096}}
```

### `token_budget`

Tokens left in the context window.

In short: tokens, or characters with characters_per_token, or words with tokens_per_word; context, system, output, input_price and output_price (a million tokens), cached, cached_price, requests

Keys: cached, cached_price, characters, characters_per_token, context, input_price, output, output_price, requests, system, tokens, tokens_per_word, words

```json
{"operation": "token_budget", "params": {"characters": 10001, "characters_per_token": 4, "context": 1000}}
```
