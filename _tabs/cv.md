---
title: CV
icon: fas fa-file-arrow-down
permalink: /cv/
order: 6
---

<div class="cv-download">
  <p>You can download my full CV as a PDF.</p>
  <a href="/assets/files/CV_Pannitto.pdf" class="cv-download-button" download>
    <i class="fas fa-file-pdf" aria-hidden="true"></i>
    Download CV (PDF)
  </a>
</div>

<div class="cv-embed">
  <object data="/assets/files/CV_Pannitto.pdf" type="application/pdf">
    <p>Your browser does not support embedded PDFs. <a href="/assets/files/CV_Pannitto.pdf">Download the CV</a> instead.</p>
  </object>
</div>

<style>
  .cv-download {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
  }

  .cv-download-button {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.55rem 1.1rem;
    border: 1px solid var(--btn-border-color, var(--main-border-color));
    border-radius: 999px;
    background: var(--sage-light);
    color: var(--sage-dark);
    font-weight: 600;
    text-decoration: none;
  }

  .cv-download-button:hover {
    background: #ddebd6;
    color: #46573f;
    text-decoration: none;
  }

  html[data-mode='dark'] .cv-download-button {
    background: rgba(122, 148, 113, 0.12);
    border-color: rgba(122, 148, 113, 0.35);
    color: #a8bfa0;
  }

  html[data-mode='dark'] .cv-download-button:hover {
    background: rgba(122, 148, 113, 0.2);
    color: #d9e5d5;
  }

  .cv-embed object {
    width: 100%;
    height: 80vh;
    border: 1px solid var(--main-border-color);
    border-radius: 0.85rem;
  }

  @media (max-width: 768px) {
    .cv-embed {
      display: none;
    }
  }
</style>
