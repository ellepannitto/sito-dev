---
title: Publications
icon: fas fa-book
order: 1
---

{% assign publications = site.data.publications | sort: "year" | reverse %}
{% assign current_year = "" %}

{% for pub in publications %}
  {% if pub.year != current_year %}
    {% assign current_year = pub.year %}

## {{ current_year }}

  {% endif %}

{% assign authors_plain = pub.authors | join: ", " %}
{% capture authors %}{% include linkify.html text=authors_plain %}{% endcapture %}
{% assign has_link = false %}
<div class="publication-item">
  <div class="publication-row">
    <div class="publication-entry">
      {{ authors }} ({{ pub.year }}). <strong>{{ pub.title }}</strong>{% if pub.venue %}. In <em>{{ pub.venue }}</em>{% endif %}{% unless pub.venue %}{% if pub.type %}. <em>{{ pub.type }}</em>{% endif %}{% endunless %}.
    </div>

    <div class="publication-links">
    {% if pub.pdf %}
      {% assign has_link = true %}
      <a href="{{ pub.pdf }}" class="publication-link">PDF</a>
    {% endif %}
    {% if pub.code %}
      {% assign has_link = true %}
      <a href="{{ pub.code }}" class="publication-link">Code</a>
    {% endif %}
    {% if pub.slides %}
      {% assign has_link = true %}
      <a href="{{ pub.slides }}" class="publication-link">Slides</a>
    {% endif %}
    {% if pub.video %}
      {% assign has_link = true %}
      <a href="{{ pub.video }}" class="publication-link">Video</a>
    {% endif %}
    {% if pub.project %}
      {% assign has_link = true %}
      <a href="{{ pub.project }}" class="publication-link">Supplementary</a>
    {% endif %}
    {% if pub.bibtex %}
      {% assign has_link = true %}
      <details class="publication-bibtex">
        <summary class="publication-link">BibTeX</summary>
      </details>
    {% endif %}
    </div>
  </div>

  {% if pub.bibtex %}
    <div class="publication-bibtex-panel">
      <div class="publication-bibtex-toolbar">
        <button type="button" class="publication-copy-button">Copy</button>
        <span class="publication-copy-status" aria-live="polite"></span>
      </div>
      <pre class="publication-bibtex-content" data-bibtex-url="{{ pub.bibtex }}">Loading BibTeX...</pre>
    </div>
  {% endif %}
</div>

{% endfor %}

<style>
  .publication-item {
    margin-bottom: 1.5rem;
  }

  .publication-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.25rem;
  }

  .publication-entry {
    flex: 1 1 auto;
    min-width: 0;
  }

  .publication-links {
    flex: 0 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-end;
    gap: 0.45rem;
    font-size: 0.95rem;
  }

  .publication-link {
    display: inline-flex;
    align-items: center;
    padding: 0.2rem 0.55rem;
    border: 1px solid var(--btn-border-color, var(--main-border-color));
    border-radius: 999px;
    line-height: 1.2;
    text-decoration: none;
    white-space: nowrap;
  }

  .publication-link:hover {
    text-decoration: none;
  }

  .publication-bibtex {
    display: inline-block;
  }

  .publication-bibtex summary {
    list-style: none;
    cursor: pointer;
  }

  .publication-bibtex summary::-webkit-details-marker {
    display: none;
  }

  .publication-bibtex-panel {
    display: none;
    margin-top: 0.85rem;
  }

  .publication-item.bibtex-open .publication-bibtex-panel {
    display: block;
  }

  .publication-bibtex-toolbar {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 0.6rem;
    margin-bottom: 0.5rem;
  }

  .publication-copy-button {
    padding: 0.2rem 0.55rem;
    border: 1px solid var(--btn-border-color, var(--main-border-color));
    border-radius: 999px;
    background: transparent;
    color: inherit;
    font: inherit;
    line-height: 1.2;
    cursor: pointer;
  }

  .publication-copy-status {
    font-size: 0.85rem;
    color: var(--text-muted-color);
    min-height: 1em;
  }

  .publication-bibtex-content {
    margin-bottom: 0;
    padding: 0.85rem 1rem;
    border: 1px solid var(--main-border-color);
    border-radius: 0.85rem;
    background: var(--card-bg);
    font-size: 0.85rem;
    line-height: 1.5;
    white-space: pre-wrap;
    overflow-x: auto;
  }

  @media (max-width: 768px) {
    .publication-row {
      flex-direction: column;
      gap: 0.6rem;
    }

    .publication-links {
      justify-content: flex-start;
    }
  }
</style>

<script>
  document.addEventListener('DOMContentLoaded', () => {
    const bibtexBlocks = document.querySelectorAll('.publication-bibtex');
    const copyButtons = document.querySelectorAll('.publication-copy-button');

    bibtexBlocks.forEach((block) => {
      block.addEventListener('toggle', async () => {
        const item = block.closest('.publication-item');
        if (item) {
          item.classList.toggle('bibtex-open', block.open);
        }

        if (!block.open) return;

        const pre = item ? item.querySelector('.publication-bibtex-content') : null;
        if (!pre || pre.dataset.loaded === 'true') return;

        try {
          const response = await fetch(pre.dataset.bibtexUrl);
          if (!response.ok) throw new Error('Failed to load BibTeX');

          pre.textContent = await response.text();
          pre.dataset.loaded = 'true';
        } catch (error) {
          pre.textContent = 'Unable to load BibTeX.';
        }
      });
    });

    copyButtons.forEach((button) => {
      button.addEventListener('click', async () => {
        const panel = button.closest('.publication-bibtex-panel');
        const pre = panel ? panel.querySelector('.publication-bibtex-content') : null;
        const status = panel ? panel.querySelector('.publication-copy-status') : null;
        if (!pre || !status) return;

        try {
          await navigator.clipboard.writeText(pre.textContent.trim());
          status.textContent = 'Copied';
          window.setTimeout(() => {
            status.textContent = '';
          }, 1600);
        } catch (error) {
          status.textContent = 'Unable to copy';
        }
      });
    });
  });
</script>
