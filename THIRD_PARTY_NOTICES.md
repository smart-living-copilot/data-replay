# Third-party notices

## Provider data

The container build and Python packages include provider code and two public
configuration templates. They do not download the datasets. The following
credits cover the referenced data, the sensor labels in the code and the
small catalog examples used in tests.

- [Smart Home environment data across 4 European countries](https://zenodo.org/records/14243471)
  (SHED-EU, 2024), Stefan Winterberger, Dmitriy An, Martin Biallas and
  Andrew Paice. [CC BY 4.0](licenses/CC-BY-4.0.txt).
  The importer selects households and time windows, groups sensors by room
  and converts periodic and event data into replay readings.
- [ContextAct @ A4H Dataset](https://data.mendeley.com/datasets/fcj2hmz5kb/3),
  Paula Lago, Mendeley Data, version 3 (2019), [CC BY 4.0](licenses/CC-BY-4.0.txt).
  The importer selects recording periods, translates labels, groups variables
  by device and omits activity and location annotations.
- Smart Living Next reads data from an operator-configured API. Check the
  terms of the selected source, including any REFIT or Dudopark data, before
  sharing recordings. No general data license is assumed for that API.

The server loops a selected time window and shifts the timestamps. When
sharing adapted CC BY material, credit the source, link to the license
and identify the changes, including any further changes you make.

## Python runtime

The service uses [FastAPI](https://github.com/fastapi/fastapi),
[Uvicorn](https://github.com/encode/uvicorn),
[HTTPX](https://github.com/encode/httpx),
[PyYAML](https://github.com/yaml/pyyaml) and
[Requests](https://github.com/psf/requests). The Python distribution declares
these dependencies separately. The Dockerfile installs them from
`requirements.txt`. Requests uses the [Apache License 2.0](licenses/Apache-2.0.txt).

The Python image retains the Python Software Foundation license at
`/usr/local/lib/python3.12/LICENSE.txt`. The installed packages, version
metadata and packaged licenses are in `/usr/local/lib/python3.12/site-packages`.
They include [certifi](https://github.com/certifi/python-certifi) and its
certificate bundle under [MPL 2.0](licenses/MPL-2.0.txt). The installed
`certifi` directory contains the Python sources and certificate data.
See [Debian sources](https://sources.debian.org/) for the system packages
and `/usr/share/doc` for their packaged copyright files.

## Redistributing builds

Third-party components retain their own licenses. Check the versions in
the actual layers, retain upstream credits and warranty disclaimers and
provide corresponding source when required. Rebuilding can change the set
of transitive dependencies.

GNU components come without warranty. See [GPL v2](licenses/GPL-2.0.txt),
[GPL v3](licenses/GPL-3.0.txt), [Library GPL v2](licenses/LGPL-2.0.txt),
[LGPL v2.1](licenses/LGPL-2.1.txt), [LGPL v3](licenses/LGPL-3.0.txt) and
the [GCC Runtime Library Exception](licenses/GCC-exception-3.1.txt)
where applicable. Users may replace LGPL libraries with compatible
modified versions and reverse engineer the application to debug those changes.
