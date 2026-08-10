---
# the default layout is 'page'
icon: fas fa-info-circle
title: About
permalink: /about/
order: 8
---

{% capture about_content %}{% include about-content.md %}{% endcapture %}
{% capture linked_about %}{% include linkify.html text=about_content %}{% endcapture %}
{{ linked_about }}
