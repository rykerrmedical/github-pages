---
title: Continuing Education
layout: default
permalink: /coned-ceus/
tags: [education/ teaching, general information]
---

# Continuing Education

Rykerr Medical LLC is now offering continuing education for certain activities through two partners: EMS folks get credit through the EMS Institute at Santa Fe Community College, and RNs get credit through Project ECHO/ NM Child Ready at the University of New Mexico.

CEU offerings are being hosted on Moodle at [lms.rykerrmedical.com](https://lms.rykerrmedical.com) - it's a free LMS that works well on mobile.  Take a look and see what we have posted.  And keep checking back, there will be more added as time allows!

### [Rykerr Medical Moodle Page](https://lms.rykerrmedical.com)

### [EMSI at SFCC](https://www.sfcc.edu/programs/emergency-medical-services-institute-emsi/) (EMS CEUs)

### [Project ECHO](https://projectecho.unm.edu/)/ [NM Child Ready](https://hsc.unm.edu/medicine/departments/emergency-medicine/programs/pem/child-ready/) (RN CEUs)

<br>

### How It Works

1. Navigate to [lms.rykerrmedical.com](https://lms.rykerrmedical.com)
2. Create a free account
3. Click "site home" and then "available courses"
4. Get after it :)
5. Also consider downloading the app: [apple](https://itunes.apple.com/app/moodle-mobile/id633359593?mt=8) [android](https://play.google.com/store/apps/details?id=com.moodle.moodlemobile)

<br>

### Verify an Existing CEU Cert

1. Navigate to [moodle's page for cert verification](https://lms.rykerrmedical.com/mod/customcert/verify_certificate.php)
2. Enter certificate code from CEU cert
3. If no code entered (i.e., prior to implemantation of this process), [get in touch](https://www.rykerrmedical.com/talk-to-us/) and we can verify manually

<br>

### Summary of Offerings

Feel free to sort by whatever need or preference, just know these are simply suggestions and anyone can take any course.

<!-- Courses come from _data/courses.yml; edit that file to add or change one -->
<div id="ceu-courses" markdown="0">
{% assign certs = "EMT,Paramedic,Nurse,CCT" | split: "," %}
{% assign cert_names = "EMT,Paramedic,Nurse,CCT Clinician" | split: "," %}
{% assign cert_short = "EMT,Medic,Nurse,CCT" | split: "," %}
{% assign settings = "Pre-hospital/ Transport,Emergency,ICU" | split: "," %}
{% assign settings_short = "EMS,Emerg,ICU" | split: "," %}
{% assign courses = site.data.courses | where: "live", true %}
{% assign categories = courses | map: "category" | uniq | sort %}
{% assign formats = courses | map: "format" | uniq | sort %}
{% assign tag_string = "" %}
{% for course in courses %}{% for t in course.tags %}{% assign tag_string = tag_string | append: t | append: "|" %}{% endfor %}{% endfor %}
{% assign tags = tag_string | split: "|" | uniq | sort %}

<div class="ceu-filters">
  <div>
    <label for="ceu-cert">cert/ license/ level:</label>
    <select id="ceu-cert">
      <option value="">all certs</option>
      {% for c in certs %}<option value="{{ c }}">{{ cert_names[forloop.index0] | downcase }}</option>{% endfor %}
    </select>
  </div>
  <div>
    <label for="ceu-setting">clinical setting:</label>
    <select id="ceu-setting">
      <option value="">all settings</option>
      {% for s in settings %}<option value="{{ s }}">{{ s | downcase }}</option>{% endfor %}
    </select>
  </div>
  <div>
    <label for="ceu-category">CEU category/ subject area:</label>
    <select id="ceu-category">
      <option value="">all categories</option>
      <optgroup label="ceu category">
        {% for c in categories %}<option value="category:{{ c | escape }}">{{ c | downcase | escape }}</option>{% endfor %}
      </optgroup>
      <optgroup label="subject area">
        {% for t in tags %}<option value="tag:{{ t | escape }}">{{ t | downcase | escape }}</option>{% endfor %}
      </optgroup>
    </select>
  </div>
  <div>
    <label for="ceu-format">format:</label>
    <select id="ceu-format">
      <option value="">all formats</option>
      {% for f in formats %}<option value="{{ f | escape }}">{{ f | downcase | escape }}</option>{% endfor %}
    </select>
  </div>
</div>

<p class="ceu-key"><span class="ceu-dot ceu-best"></span> great fit &nbsp;&nbsp; <span class="ceu-dot ceu-also"></span> still useful</p>
<p id="ceu-none" role="status" hidden>Nothing for that combo yet; try changing one of the dropdowns.</p>

<table class="ceu-chart">
  <thead>
    <tr>
      <th scope="col" class="ceu-name">course</th>
      {% for c in certs %}<th scope="col" title="{{ cert_names[forloop.index0] }}">{{ cert_short[forloop.index0] }}</th>{% endfor %}
      {% for s in settings %}<th scope="col" title="{{ s }}"{% if forloop.first %} class="ceu-split"{% endif %}>{{ settings_short[forloop.index0] }}</th>{% endfor %}
    </tr>
  </thead>
  <tbody>
    {% for course in courses %}
    <tr data-certs="{{ course.best_certs | join: '|' }}|{{ course.also_certs | join: '|' }}" data-settings="{{ course.best_settings | join: '|' }}|{{ course.also_settings | join: '|' }}" data-format="{{ course.format | escape }}" data-subjects="category:{{ course.category | escape }}{% for t in course.tags %}|tag:{{ t | escape }}{% endfor %}">
      <th scope="row" class="ceu-name"><a href="{{ course.link }}">{{ course.title | escape }}</a><small>{{ course.category | escape }} - {{ course.hours }} hr{% unless course.hours == 1 %}s{% endunless %}</small></th>
      {% for c in certs %}<td>{% if course.best_certs contains c %}<span class="ceu-dot ceu-best" role="img" aria-label="great fit"></span>{% elsif course.also_certs contains c %}<span class="ceu-dot ceu-also" role="img" aria-label="still useful"></span>{% endif %}</td>{% endfor %}
      {% for s in settings %}<td{% if forloop.first %} class="ceu-split"{% endif %}>{% if course.best_settings contains s %}<span class="ceu-dot ceu-best" role="img" aria-label="great fit"></span>{% elsif course.also_settings contains s %}<span class="ceu-dot ceu-also" role="img" aria-label="still useful"></span>{% endif %}</td>{% endfor %}
    </tr>
    {% endfor %}
  </tbody>
</table>

<div class="ceu-list">
  {% for course in courses %}
  <div class="ceu-course" data-certs="{{ course.best_certs | join: '|' }}|{{ course.also_certs | join: '|' }}" data-settings="{{ course.best_settings | join: '|' }}|{{ course.also_settings | join: '|' }}" data-format="{{ course.format | escape }}" data-subjects="category:{{ course.category | escape }}{% for t in course.tags %}|tag:{{ t | escape }}{% endfor %}">
    <a href="{{ course.link }}"><strong>{{ course.title | escape }} - {{ course.hours }} hour{% unless course.hours == 1 %}s{% endunless %} - {{ course.category | escape }}</strong></a>
    <p class="ceu-fit"><span class="ceu-dot ceu-best"></span> {{ course.best_certs | join: ", " }}; {{ course.best_settings | join: ", " }}</p>
    {% if course.also_certs.size > 0 or course.also_settings.size > 0 %}<p class="ceu-fit"><span class="ceu-dot ceu-also"></span> {{ course.also_certs | join: ", " }}{% if course.also_certs.size > 0 and course.also_settings.size > 0 %}; {% endif %}{{ course.also_settings | join: ", " }}</p>{% endif %}
    {{ course.blurb | markdownify }}
  </div>
  {% endfor %}
</div>

<style>
  .ceu-filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 0 1rem; }
  .ceu-filters > div { min-width: 0; }
  .ceu-filters label { display: block; margin: 0; }
  .ceu-filters select { width: 100%; box-sizing: border-box; font-family: inherit; margin-top: 0.25rem; }
  .ceu-filters select:focus-visible { outline: 2px solid #f2f2f2; outline-offset: 2px; }
  body.high-contrast .ceu-filters select:focus-visible { outline-color: #060608; }
  .ceu-key { margin: 0 0 0.75rem 0; }
  .ceu-dot { display: inline-block; width: 0.8rem; height: 0.8rem; box-sizing: border-box; border-radius: 50%; border: 2px solid #f2f2f2; vertical-align: -0.05rem; }
  .ceu-best { background: #f2f2f2; }
  body.high-contrast .ceu-dot { border-color: #060608; }
  body.high-contrast .ceu-best { background: #060608; }
  .ceu-chart { width: 100%; table-layout: fixed; border-collapse: collapse; margin: 0 0 2rem 0; font-size: 0.95rem; line-height: 1.35; }
  .ceu-chart .ceu-dot { width: 0.55rem; height: 0.55rem; border-width: 1.5px; vertical-align: middle; }
  .ceu-chart th, .ceu-chart td { border-bottom: 1px solid #4a4a4a; padding: 0.55rem 0.1rem; text-align: center; vertical-align: middle; }
  .ceu-chart thead th { background: #a31232; color: #f2f2f2; border-bottom: none; font-weight: 600; font-size: 0.85rem; }
  .ceu-chart .ceu-name { width: 40%; text-align: left; padding-left: 0.5rem; padding-right: 0.5rem; }
  .ceu-chart .ceu-name small { display: block; font-weight: normal; margin-top: 0.15rem; }
  .ceu-chart .ceu-split { border-left: 1px solid #747373; }
  body.high-contrast .ceu-chart thead th { background: #747373; color: #060608; }
  body.high-contrast .ceu-chart th, body.high-contrast .ceu-chart td { border-bottom-color: #ccc; }
  .ceu-course { margin-bottom: 1.75rem; }
  .ceu-course p { margin: 0.35rem 0 0 0; }
  #ceu-courses [hidden] { display: none; }
  @media (max-width: 768px) { .ceu-chart { display: none; } }
  @media (min-width: 769px) { .ceu-fit { display: none; } }
</style>

<script>
(function () {
  const root = document.getElementById('ceu-courses');
  const cert = document.getElementById('ceu-cert');
  const setting = document.getElementById('ceu-setting');
  const category = document.getElementById('ceu-category');
  const format = document.getElementById('ceu-format');
  const items = Array.from(root.querySelectorAll('[data-subjects]'));
  const none = document.getElementById('ceu-none');
  const chart = root.querySelector('.ceu-chart');

  function apply() {
    let shown = 0;
    items.forEach(item => {
      const match =
        (!cert.value || item.dataset.certs.split('|').includes(cert.value)) &&
        (!setting.value || item.dataset.settings.split('|').includes(setting.value)) &&
        (!category.value || item.dataset.subjects.split('|').includes(category.value)) &&
        (!format.value || item.dataset.format === format.value);
      item.hidden = !match;
      if (match) shown++;
    });
    none.hidden = shown > 0;
    chart.hidden = shown === 0;
  }

  [cert, setting, category, format].forEach(select => select.addEventListener('change', apply));
  // apply now so a selection the browser remembered is honored on load
  apply();
})();
</script>
</div>

...more to come soon!

<br>

### Sample CEU Cert for Reference

<img src="https://raw.githubusercontent.com/rykerrmedical/website-files/main/images/coned-ceus/moodle-cert-example.jpg" alt="moodle cert example" width="300"/>

