<div align="center">
    <h1 align="center">wt.tourism</h1>
</div>
<div align="center">
[![PyPI](https://img.shields.io/pypi/v/wt.tourism)](https://pypi.org/project/wt.tourism/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/wt.tourism)](https://pypi.org/project/wt.tourism/)
[![PyPI - Wheel](https://img.shields.io/pypi/wheel/wt.tourism)](https://pypi.org/project/wt.tourism/)
[![PyPI - License](https://img.shields.io/pypi/l/wt.tourism)](https://pypi.org/project/wt.tourism/)
[![PyPI - Status](https://img.shields.io/pypi/status/wt.tourism)](https://pypi.org/project/wt.tourism/)


[![PyPI - Plone Versions](https://img.shields.io/pypi/frameworkversions/plone/wt.tourism)](https://pypi.org/project/wt.tourism/)

[![CI](https://github.com/mikejmets/wt.tourism/actions/workflows/main.yml/badge.svg)](https://github.com/mikejmets/wt.tourism/actions/workflows/main.yml)
![Code Style](https://img.shields.io/badge/Code%20Style-Black-000000)

[![GitHub contributors](https://img.shields.io/github/contributors/mikejmets/wt.tourism)](https://github.com/mikejmets/wt.tourism)
[![GitHub Repo stars](https://img.shields.io/github/stars/mikejmets/wt.tourism?style=social)](https://github.com/mikejmets/wt.tourism)

</div>

Content types for tourism sites: tours to start with. Non client-specific code from WebTide.

## Features

Add-on for Plone 6 Classic UI sites that sell tours. Nothing in it is specific to one client.

- **Tour** content type: summary, duration, start time, price options (option, from price, note),
  price note, pickup note, highlights, questions and answers, body text and a lead image. A tour is
  a container: the Images added inside it are its photo gallery.
- **Tour page** showing the facts table, highlights, text, gallery, questions and a booking box.
- **Tour listing** display for folders and collections (Display menu → Tour listing): cards with
  the lead image, summary, lowest price and duration.
- **Contact form**: replaces Plone's `/contact-info` with one form that also asks for phone or
  WhatsApp, tour, preferred date, adults, children and pickup address. A tour's "Send an enquiry"
  button opens it with that tour chosen. Give a page the display *Contact page with form* to show
  its text (phone numbers, WhatsApp links) above the form, and name that page in Tourism settings:
  `/contact-info` then redirects there. Mail goes through the site's mail settings.
- **Tourism settings** control panel (Site Setup): currency symbol, price suffix, default pickup
  note, WhatsApp booking number and message, booking text, the availability page link, the
  contact page and where enquiries are sent.
- Tours are versioned, and the *Add Tour* permission is granted to Contributors.

Styling is neutral (`++plone++wt.tourism/tourism.css`, using Bootstrap variables), so each site
restyles it with its own CSS.

## Installation

Until it is on PyPI, install a tagged release from GitHub:

```shell
pip install "wt.tourism @ git+https://github.com/mikejmets/wt.tourism@1.0.0a3"
```

Then activate *WT Tourism* in Site Setup → Add-ons, or depend on `profile-wt.tourism:default` in
your site's policy package.

And to create the Plone site:

```shell
make create-site
```

## Contribute

- [Issue tracker](https://github.com/mikejmets/wt.tourism/issues)
- [Source code](https://github.com/mikejmets/wt.tourism/)

### Prerequisites ✅

-   An [operating system](https://6.docs.plone.org/install/create-project-cookieplone.html#prerequisites-for-installation) that runs all the requirements mentioned.
-   [uv](https://6.docs.plone.org/install/create-project-cookieplone.html#uv)
-   [Make](https://6.docs.plone.org/install/create-project-cookieplone.html#make)
-   [Git](https://6.docs.plone.org/install/create-project-cookieplone.html#git)
-   [Docker](https://docs.docker.com/get-started/get-docker/) (optional)

### Installation 🔧

1.  Clone this repository, then change your working directory.

    ```shell
    git clone git@github.com:mikejmets/wt.tourism.git
    cd wt.tourism
    ```

2.  Install this code base.

    ```shell
    make install
    ```


### Add features using `plonecli` or `bobtemplates.plone`

This package provides markers as strings (`<!-- extra stuff goes here -->`) that are compatible with [`plonecli`](https://github.com/plone/plonecli) and [`bobtemplates.plone`](https://github.com/plone/bobtemplates.plone).
These markers act as hooks to add all kinds of subtemplates, including behaviors, control panels, upgrade steps, or other subtemplates from `plonecli`.

To run `plonecli` with configuration to target this package, run the following command.

```shell
make add <template_name>
```

For example, you can add a content type to your package with the following command.

```shell
make add content_type
```

You can add a behavior with the following command.

```shell
make add behavior
```

```{seealso}
You can check the list of available subtemplates in the [`bobtemplates.plone` `README.md` file](https://github.com/plone/bobtemplates.plone/?tab=readme-ov-file#provided-subtemplates).
See also the documentation of [Mockup and Patternslib](https://6.docs.plone.org/classic-ui/mockup.html) for how to build the UI toolkit for Classic UI.
```

## License

The project is licensed under GPLv2.

## Credits and acknowledgements 🙏

Generated using [Cookieplone (2.0.2)](https://github.com/plone/cookieplone) and [cookieplone-templates (61ec977)](https://github.com/plone/cookieplone-templates/commit/61ec977aaa3d6fd53074680db5f1c6fc7bb59314) on 2026-12-08 13:22:09.327875. A special thanks to all contributors and supporters!
