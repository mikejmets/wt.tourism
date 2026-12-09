# Changelog

<!--
   You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst
-->

<!-- towncrier release notes start -->

## 1.0.0a4 (2026-12-08)

### New features:

- One contact form for the site. It replaces Plone's contact form (/contact-info) and adds
  the questions a tour operator needs: phone or WhatsApp, tour, preferred date, adults,
  children and pickup address. The subject is optional; a spam trap catches robots.
- New display for pages, "Contact page with form": the page's own text (e.g. phone and
  WhatsApp links) above the form. Name it in Tourism settings → Contact page, and
  /contact-info sends visitors there.
- Tourism settings → Send enquiries to: where the form's e-mail goes (default: the site's
  e-mail address). Replies go straight to the visitor.
- Tour page: a "Send an enquiry" button, which opens the form with that tour chosen. The
  booking box now always shows.

### Upgrade:

- Run the upgrade step (Site Setup → Add-ons) for the new settings and page display.

## 1.0.0a3 (2026-12-08)

### Bug fixes:

- Fix the tour page error when a tour has photos.
- Edit form: the tour's summary field is now called Introduction, so it is not confused with
  Plone's own Summary (description); bigger Highlights box.

## 1.0.0a2 (2026-12-08)

### Bug fixes:

- Show tours in the navigation (added to the displayed types).

## 1.0.0a1 (2026-12-08)

### New features:

- Tour content type with prices, highlights, questions, lead image and photo gallery.
- Tour page, Tour listing display for folders and collections, and a Tourism settings control panel.
