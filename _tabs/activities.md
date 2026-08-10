---
title: Activities
icon: fas fa-calendar-alt
order: 5
---

{% assign items = site.data.activities | sort: "date_start" | reverse %}
{% for item in items %}
{% capture item_text %}{% include linkify.html text=item.text %}{% endcapture %}
**{{ item.display }}**: {{ item_text }}

{% endfor %}
