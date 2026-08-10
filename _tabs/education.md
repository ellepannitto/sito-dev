---
title: Education
icon: fas fa-graduation-cap
order: 3
---

{% capture education_content %}{% include education-content.md %}{% endcapture %}
{% capture linked_education %}{% include linkify.html text=education_content %}{% endcapture %}
{{ linked_education | markdownify }}
