/**
 * EduAssist AI — Frontend Application Logic
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const statusBadge = document.getElementById("status-badge");
  const statusText = document.getElementById("status-text");
  const queryForm = document.getElementById("query-form");
  const queryInput = document.getElementById("query-input");
  const submitBtn = document.getElementById("submit-btn");
  const submitSpinner = document.getElementById("submit-spinner");
  const welcomeCard = document.getElementById("welcome-card");
  const resultWrapper = document.getElementById("result-wrapper");
  const displayedQuery = document.getElementById("displayed-query");
  const answerContent = document.getElementById("answer-content");
  const toolTag = document.getElementById("tool-tag");
  const latencyTag = document.getElementById("latency-tag");
  const providerTag = document.getElementById("provider-tag");
  const sourcesSection = document.getElementById("sources-section");
  const sourcesChips = document.getElementById("sources-chips");
  const chunksAccordion = document.getElementById("chunks-accordion");
  const toggleChunksBtn = document.getElementById("toggle-chunks-btn");
  const chunkCountBadge = document.getElementById("chunk-count-badge");
  const chunksList = document.getElementById("chunks-list");

  // Sidebar Elements
  const statDocCount = document.getElementById("stat-doc-count");
  const statChunkCount = document.getElementById("stat-chunk-count");
  const documentsList = document.getElementById("documents-list");
  const refreshDocsBtn = document.getElementById("refresh-docs-btn");
  const reindexBtn = document.getElementById("reindex-btn");

  // Base API URL configuration (supports decoupled Vercel frontend + remote backend deployment)
  const API_BASE = window.EDUASSIST_API_URL || "";

  // Fetch Health Status
  async function checkHealth() {
    try {
      const resp = await fetch(`${API_BASE}/health`);
      if (!resp.ok) throw new Error("Health check failed");
      const data = await resp.json();

      statusBadge.className = "status-badge " + (data.faiss_index_ready ? "status-healthy" : "status-degraded");
      statusText.textContent = data.faiss_index_ready 
        ? `Online • ${data.total_documents} Docs` 
        : "Index Missing (Click Ingest)";
      
      statDocCount.textContent = data.total_documents;
    } catch (err) {
      statusBadge.className = "status-badge status-degraded";
      statusText.textContent = "Offline / Error";
    }
  }

  // Fetch Available Documents
  async function loadDocuments() {
    try {
      const resp = await fetch(`${API_BASE}/api/documents`);
      if (!resp.ok) throw new Error("Could not load documents");
      const data = await resp.json();

      statDocCount.textContent = data.total_documents;
      let totalChunks = 0;

      documentsList.innerHTML = "";
      if (data.documents.length === 0) {
        documentsList.innerHTML = `<p style="color: var(--text-muted); font-size: 0.8rem;">No documents indexed yet.</p>`;
      } else {
        data.documents.forEach(doc => {
          totalChunks += doc.total_chunks;
          const card = document.createElement("div");
          card.className = "doc-card";
          card.innerHTML = `
            <div class="doc-card-title">${escapeHtml(doc.document_name)}</div>
            <div class="doc-card-meta">
              <span>${escapeHtml(doc.file_type.toUpperCase())} • ${doc.total_chunks} chunks</span>
              <span>~${doc.total_words} words</span>
            </div>
            <button class="doc-summary-btn" data-doc="${escapeHtml(doc.document_name)}">⚡ Summarize Document</button>
          `;
          documentsList.appendChild(card);
        });
      }

      statChunkCount.textContent = totalChunks;

      // Attach summary button listeners
      document.querySelectorAll(".doc-summary-btn").forEach(btn => {
        btn.addEventListener("click", (e) => {
          const docName = e.target.getAttribute("data-doc");
          executeSummary(docName);
        });
      });

    } catch (err) {
      console.error("Error loading documents:", err);
    }
  }

  // Run Query
  async function submitQuery(queryText) {
    if (!queryText || !queryText.trim()) return;

    // UI Loading State
    welcomeCard.classList.add("hidden");
    resultWrapper.classList.remove("hidden");
    displayedQuery.textContent = queryText;
    answerContent.innerHTML = "<em>Analyzing college policies and synthesizing grounded response...</em>";
    submitBtn.disabled = true;
    submitSpinner.classList.remove("hidden");
    sourcesSection.classList.add("hidden");
    chunksAccordion.classList.add("hidden");

    try {
      const resp = await fetch(`${API_BASE}/api/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: queryText, top_k: 4 })
      });

      if (!resp.ok) {
        const errorData = await resp.json();
        throw new Error(errorData.detail || "Query failed");
      }

      const result = await resp.json();

      // Populate Result
      answerContent.innerHTML = formatMarkdown(result.answer);
      toolTag.textContent = `Tool: ${result.tool_used}`;
      latencyTag.textContent = `${result.latency_ms}ms`;
      providerTag.textContent = result.provider;

      // Sources
      if (result.sources && result.sources.length > 0) {
        sourcesChips.innerHTML = "";
        result.sources.forEach(src => {
          const badge = document.createElement("span");
          badge.className = "source-badge";
          badge.textContent = `📄 ${src}`;
          sourcesChips.appendChild(badge);
        });
        sourcesSection.classList.remove("hidden");
      } else {
        sourcesSection.classList.add("hidden");
      }

      // Retrieved Chunks
      if (result.retrieved_chunks && result.retrieved_chunks.length > 0) {
        chunkCountBadge.textContent = result.retrieved_chunks.length;
        chunksList.innerHTML = "";
        result.retrieved_chunks.forEach(chunk => {
          const item = document.createElement("div");
          item.className = "chunk-item";
          item.innerHTML = `
            <div class="chunk-item-header">
              <span>${escapeHtml(chunk.document_name)} (Page ${chunk.page_number || 1})</span>
              <span>Score: ${chunk.similarity_score !== undefined ? chunk.similarity_score : 'N/A'}</span>
            </div>
            <div class="chunk-item-text">${escapeHtml(chunk.text)}</div>
          `;
          chunksList.appendChild(item);
        });
        chunksAccordion.classList.remove("hidden");
      } else {
        chunksAccordion.classList.add("hidden");
      }

    } catch (err) {
      answerContent.innerHTML = `<span style="color: var(--danger);">Error: ${err.message}</span>`;
      toolTag.textContent = "Tool: Error";
      providerTag.textContent = "failed";
    } finally {
      submitBtn.disabled = false;
      submitSpinner.classList.add("hidden");
    }
  }

  // Execute Direct Document Summary
  async function executeSummary(docName) {
    const prompt = `Summarize the document ${docName}`;
    queryInput.value = prompt;
    await submitQuery(prompt);
  }

  // HTML escaping to prevent XSS
  function escapeHtml(str) {
    if (!str) return "";
    const div = document.createElement("div");
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
  }

  // Simple Markdown Formatter Helper
  function formatMarkdown(text) {
    if (!text) return "";
    let html = text
      .replace(/### (.*?)\n/g, '<h3 style="font-size: 1.05rem; font-weight:700; margin-top:10px; margin-bottom:6px;">$1</h3>')
      .replace(/## (.*?)\n/g, '<h2 style="font-size: 1.15rem; font-weight:700; margin-top:12px; margin-bottom:8px;">$1</h2>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`([^`]+)`/g, '<code style="font-family:var(--font-mono); background:var(--bg-subtle); padding:2px 5px; border-radius:4px;">$1</code>')
      .replace(/^\s*[-•]\s+(.*)$/gm, '<li>$1</li>');

    // Group consecutive li elements into ul blocks
    html = html.replace(/((?:<li>.*?<\/li>\s*)+)/g, '<ul>$1</ul>');
    return html;
  }

  // Event Listeners
  queryForm.addEventListener("submit", (e) => {
    e.preventDefault();
    submitQuery(queryInput.value);
  });

  // Ctrl + Enter shortcut
  queryInput.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      submitQuery(queryInput.value);
    }
  });

  // Suggested Prompts Chips
  document.querySelectorAll(".chip").forEach(chip => {
    chip.addEventListener("click", () => {
      const q = chip.getAttribute("data-query");
      queryInput.value = q;
      submitQuery(q);
    });
  });

  // Accordion toggle
  toggleChunksBtn.addEventListener("click", () => {
    chunksList.classList.toggle("hidden");
    const chevron = toggleChunksBtn.querySelector(".chevron");
    chevron.textContent = chunksList.classList.contains("hidden") ? "▼" : "▲";
  });

  // Refresh Docs
  refreshDocsBtn.addEventListener("click", () => {
    loadDocuments();
    checkHealth();
  });

  // Ingest / Re-index Button
  reindexBtn.addEventListener("click", async () => {
    reindexBtn.disabled = true;
    reindexBtn.textContent = "⏳ Indexing...";
    try {
      const resp = await fetch(`${API_BASE}/api/ingest`, { method: "POST" });
      const data = await resp.json();
      alert(`Ingestion Successful!\n${data.total_documents} Documents Indexed (${data.total_chunks} Chunks)`);
      await loadDocuments();
      await checkHealth();
    } catch (err) {
      alert("Ingestion error: " + err.message);
    } finally {
      reindexBtn.disabled = false;
      reindexBtn.textContent = "⚡ Ingest / Re-index Samples";
    }
  });

  // Initial Load
  checkHealth();
  loadDocuments();
});
