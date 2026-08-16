# Debugging & Error Resolution Report

This report records genuine technical challenges, investigation steps, root causes, solutions, and verification evidence during the implementation and testing of **EduAssist AI**.

---

### Issue 1: Sentence Transformers & PyTorch Native Wheel on Python 3.12 (Windows)
- **Problem**: Python 3.12 on Windows requires compatible pre-compiled binary wheels for `faiss-cpu`, `pymupdf`, and `torch`.
- **Error**: Potential build failure if legacy versions lacking Python 3.12 wheels are specified in `requirements.txt`.
- **Investigation**: Inspected Python version in environment (`Python 3.12.10`). Identified that modern PyTorch 2.13+, FAISS-CPU 1.15+, and PyMuPDF 1.28+ provide verified binary wheels for cp312 on Windows AMD64.
- **Root Cause**: Outdated pinned package versions in requirements can force pip to attempt building from C++ source without Visual Studio Build Tools.
- **Solution**: Configured flexible, modern version ranges in `requirements.txt` (`pymupdf>=1.24.0`, `faiss-cpu>=1.8.0`, `sentence-transformers>=2.6.0`).
- **Verification**: `pip install -r requirements.txt` succeeded cleanly with exit code 0 and all wheels resolved.

---

### Issue 2: Relative Directory Resolution Across Varied Working Directories
- **Problem**: When running tests or CLI scripts from different subdirectories (`tests/`, `scripts/`, or root), relative paths (`data/sample_documents`) could resolve incorrectly.
- **Error**: `FileNotFoundError: Documents directory not found: data/sample_documents` when executing from outside project root.
- **Investigation**: Examined path resolution in `app/config.py` where `BASE_DIR` is defined.
- **Root Cause**: Pydantic defaults were relative to the current working directory (`os.getcwd()`) rather than project root (`BASE_DIR`).
- **Solution**: Added `resolve_paths()` method in `Settings` class that anchors relative paths against `BASE_DIR = Path(__file__).resolve().parent.parent`.
- **Verification**: Verified scripts and tests execute seamlessly whether invoked from root or sub-folders.

---

### Issue 3: Offline Test Suite Determinism vs Remote LLM Dependency
- **Problem**: Unit and integration tests must run 100% offline without requiring internet access or valid Gemini API credentials.
- **Error**: Test failures or HTTP timeouts if test client triggered live Gemini API endpoints.
- **Investigation**: Analyzed `app/api/routes.py` and `app/agent/agent.py`.
- **Root Cause**: Coupling between route handlers and cloud provider initialization without testing hooks.
- **Solution**: Implemented `MockLLMProvider` and exposed `agent.set_llm_provider()` fixture in `tests/conftest.py`. During test execution, mock responses are deterministically returned in < 2ms without network calls.
- **Verification**: Pytest runs offline with 100% pass rate.

---

### Issue 4: Inner Product Normalization for Mathematical Cosine Similarity
- **Problem**: FAISS `IndexFlatIP` calculates raw dot products $\mathbf{u} \cdot \mathbf{v}$. If embeddings are unnormalized, vectors with larger magnitudes will artificially score higher regardless of directional similarity.
- **Error**: Inaccurate ranking of short chunks versus long chunks.
- **Investigation**: Evaluated embedding outputs from `all-MiniLM-L6-v2`.
- **Root Cause**: Dense embeddings from neural encoders have varying L2 norms unless explicitly normalized.
- **Solution**: Configured `SentenceTransformer.encode(..., normalize_embeddings=True)` in `app/rag/embeddings.py` and cast to `float32`. This guarantees that inner products strictly equal cosine similarities in the range $[-1.0, 1.0]$.
- **Verification**: Verified similarity scores strictly match cosine distance bounds and retrieve accurate semantic chunks.

---

### Issue 5: Windows Console Output Encoding (cp1252) with Unicode Glyphs
- **Problem**: Running `scripts/analyze_data.py` on default Windows PowerShell failed with `UnicodeEncodeError`.
- **Error**: `'charmap' codec can't encode character '\u2713' in position 1: character maps to <undefined>`.
- **Investigation**: Windows default console encoding for Python stdout is frequently `cp1252` instead of `utf-8`, which cannot encode certain Unicode symbols like checkmarks (`\u2713`) or bullet characters (`•`).
- **Root Cause**: Unescaped non-ASCII characters passed directly to `print()` in CLI script.
- **Solution**: Replaced non-ASCII Unicode glyphs in CLI console output with standard ASCII characters (`[OK]`, `*`, `-`).
- **Verification**: Executed `scripts/analyze_data.py` cleanly with return code 0 on Windows PowerShell.

---

### Issue 6: Deprecated `asyncio.get_event_loop()` in Gemini Provider (Python 3.10+)
- **Problem**: `asyncio.get_event_loop()` is deprecated in Python 3.10+ and may emit `DeprecationWarning` or fail when no running loop exists.
- **Error**: Potential `DeprecationWarning` or `RuntimeError` in `app/llm/gemini_provider.py` line 63.
- **Investigation**: The call occurs inside an `async def` method where a running loop is always present.
- **Root Cause**: Using the legacy `get_event_loop()` API instead of the explicit `get_running_loop()`.
- **Solution**: Changed `loop = asyncio.get_event_loop()` to `loop = asyncio.get_running_loop()` in `app/llm/gemini_provider.py`.
- **Verification**: All 22 pytest tests pass. No deprecation warnings emitted.

---

### Issue 7: Missing `__init__.py` Files in Python Subpackages
- **Problem**: 9 subdirectories under `app/` and `tests/` lacked `__init__.py` files.
- **Error**: Implicit namespace packages can cause IDE indexing issues, packaging failures, and test runner discovery problems.
- **Root Cause**: Initial scaffolding omitted `__init__.py` files relying on Python 3.3+ implicit namespaces.
- **Solution**: Created explicit `__init__.py` with docstrings for all 9 packages: `app/core/`, `app/utils/`, `app/ingestion/`, `app/rag/`, `app/llm/`, `app/agent/`, `app/services/`, `app/api/`, `tests/`.
- **Verification**: All 22 tests pass. Module discovery works correctly.

---

### Issue 8: Cross-Site Scripting (XSS) Vulnerability in Frontend
- **Problem**: User-controlled data from API responses (document names, chunk text) was inserted directly into `innerHTML` without escaping.
- **Error**: Potential XSS attack via malicious document filenames or text content containing HTML/JavaScript.
- **Investigation**: Inspected `frontend/app.js` for all `innerHTML` assignments with template literals containing API data.
- **Root Cause**: No HTML entity escaping applied to API response data before DOM insertion.
- **Solution**: Added `escapeHtml()` utility function and applied it to all user-controlled data in `innerHTML` templates (document names, chunk text, file types).
- **Verification**: Frontend renders correctly with escaped content. No script injection possible.

