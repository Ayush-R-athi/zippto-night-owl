# Phase 2.5 | Local hybrid assistant design

## Inspection and decision

The working baseline is 6674b04. Streamlit reads a Markdown report and four aggregate CSVs. Six core views and Bonus Insights use pandas and Altair. The approved DuckDB analysis runs separately. The existing ask_data.py matches entire strings against fixed regular expressions and retains five exchanges without resolving references. Preserve it as an explicitly non-AI fallback for missing credentials. No production changes are authorized in this checkpoint.

## Provider review

Limits are snapshots from provider documentation, subject to changes, organization settings and availability. All three support server-side Python in Streamlit. None requires a browser key.

| Candidate | Allowance and context | Integration | Data handling |
|---|---|---|---|
| [Groq GPT-OSS 20B](https://console.groq.com/docs/model/openai/gpt-oss-20b) | [Free limits](https://console.groq.com/docs/rate-limits) listed 10 requests/minute, 100/day, 8k tokens/minute and 200k/day. [131,072 context](https://console.groq.com/docs/models). | groq SDK or REST. Function calls and JSON schema. | [Policy](https://console.groq.com/docs/your-data) retains metadata. Inference content normally transient, reliability and abuse exceptions up to 30 days or longer if legally required. |
| [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) | [Free tier](https://ai.google.dev/gemini-api/docs/pricing) where eligible. [Project RPM, TPM and daily quotas](https://ai.google.dev/gemini-api/docs/rate-limits) in AI Studio. 1,048,576 input tokens. | google-genai, structured responses and functions. | [Unpaid terms](https://ai.google.dev/gemini-api/terms) permit product improvement and potential review subject to regional terms. |
| [OpenRouter GPT-OSS 20B free route](https://openrouter.ai/openai/gpt-oss-20b:free) | [Free routes](https://openrouter.ai/docs/api_reference/limits) list 20 RPM and 50/day below the credit threshold. 131,072 context. Availability varies. | OpenAI-compatible Python client. Tool and [schema support](https://openrouter.ai/docs/guides/features/structured-outputs) depend on route. | [Logging](https://openrouter.ai/docs/guides/privacy/data-collection) is optional at the router. Downstream policies vary. |

Select Groq directly to limit intermediaries and use its [official endpoint](https://console.groq.com/docs/api-reference). Require a dedicated free organization and explicit operator confirmation. No billing lookup is available in this integration. Never configure a billed account. Disable the feature if eligibility changes. No paid failover. Three requests per successful turn, shared quotas and variable token usage make a busy public demo capacity-limited.

## Proposed system

1. Screen input and resolve context with a JSON planning request. Treat model output as untrusted. Allow only a small validated list of operations with fixed windows.
2. In parallel, retrieve approved passages and calculate numeric evidence in read-only Python. Never execute a query string. The original SQL and source data remain outside the runtime.
3. Use pypdf layout text per page and heading-aware Markdown blocks. A reviewed source manifest gates all files. Fit an English latent semantic analysis embedding on local TF-IDF with topic vocabulary expansion. Project queries into the same truncated singular-vector space. Use an in-memory NumPy cosine index with lexical reranking, thresholds, topic filters, duplicate suppression and top-k selection. No serialized model, external embedding calls or embedding quota. This small corpus favors an exact scan over FAISS or Chroma. Local LSA is reproducible and modest in memory but less robust to unfamiliar paraphrases and multilingual questions than a trained multilingual encoder.
4. Ask Groq to explain evidence qualitatively with evidence IDs. Enforce reference membership, attach numbers and dates in Python, check qualitative claims against cited excerpts in a separate verification request and withhold unverified prose. Model review can share generator errors. Show source passages and assumptions.
5. Keep bounded history in the active session. Document the transfer of screened questions, context and public evidence. No sensitive questions. Use an explicit timeout, no automatic retry, no remote tools and no logging of prompts or keys.

## Verification and deployment

Test extraction, attribution, retrieval relevance, contradiction rejection, financial parity, conversation handling, input abuse, provider failures and keyless navigation. Mock the API. Actual model quality, cloud quotas and latency require separate real-key tests. A private preview with Streamlit Secrets and authorized test prompts must precede any production update. Keep the published app and PDF unchanged. See [setup and evaluation](BONUS_ASK_THE_DATA.md).
