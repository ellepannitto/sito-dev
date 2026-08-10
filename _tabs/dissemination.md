---
title: Dissemination
icon: fas fa-bullhorn
permalink: /dissemination/
order: 10
---

{% capture dissemination_content %}{% include dissemination-content.md %}{% endcapture %}
{% capture linked_dissemination %}{% include linkify.html text=dissemination_content %}{% endcapture %}
{{ linked_dissemination | markdownify }}
