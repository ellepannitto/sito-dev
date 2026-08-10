---
title: Projects and Resources
icon: fas fa-diagram-project
order: 2
---

{% assign resources = site.data.resources | sort: "year" | reverse %}
{% assign grouped = resources | group_by: "category" %}

{% for category in grouped %}
## {{ category.name }}

  {% for item in category.items %}
  {% capture description %}{% include linkify.html text=item.description %}{% endcapture %}
  <div class="resource-item">
    <div class="resource-row">
      <div class="resource-entry">
        <strong>{{ item.title }}</strong> ({{ item.year }}). {{ description }}
      </div>

      <div class="resource-links">
        {% for link in item.links %}
          <a href="{{ link.url }}" class="resource-link">{{ link.label }}</a>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endfor %}
{% endfor %}

<style>
  .resource-item {
    margin-bottom: 1.5rem;
  }

  .resource-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.25rem;
  }

  .resource-entry {
    flex: 1 1 auto;
    min-width: 0;
  }

  .resource-links {
    flex: 0 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-end;
    gap: 0.45rem;
    font-size: 0.95rem;
  }

  .resource-link {
    display: inline-flex;
    align-items: center;
    padding: 0.2rem 0.55rem;
    border: 1px solid var(--btn-border-color, var(--main-border-color));
    border-radius: 999px;
    line-height: 1.2;
    text-decoration: none;
    white-space: nowrap;
  }

  .resource-link:hover {
    text-decoration: none;
  }

  @media (max-width: 768px) {
    .resource-row {
      flex-direction: column;
      gap: 0.6rem;
    }

    .resource-links {
      justify-content: flex-start;
    }
  }
</style>
