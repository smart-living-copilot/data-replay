# WoT Replay

`wot-replay` serves offline versions of historical IoT data endpoints.
It replays a captured fixture window on a loop and exposes WoT Thing Descriptions
that point at the local replay server.

## Build the container

Starting with 0.2.0, build WoT Replay from a checkout with Docker and Buildx.
GitHub Actions verifies the image and Python packages without publishing them.
After [building a fixture database](#build-fixtures), run the local image.

```sh
./build-images.sh
docker run --rm -p 127.0.0.1:9000:9000 \
  --mount "type=bind,src=$PWD/fixtures.db,dst=/app/fixtures.db,readonly" \
  localhost/wot-replay:0.2.0
```

For Compose, replace the old published image reference with
`image: ${WOT_REPLAY_IMAGE:?Build WoT Replay first}` and keep the database
mount. Pass `--env-file ../wot-replay/.generated/images.env` after any
existing `--env-file` arguments. Remove any policy that always pulls the
image when using the local build.

The helper builds for the builder's platform and loads the image locally.
Only `./build-images.sh --registry registry.example.org/team` pushes it.
That mode requires a registry login and `jq` and writes the image digest
to the settings file. Use `--output DIR` to write `DIR/images.env` instead.

## Providers

Data is imported through provider plugins in `providers/`. Each provider handles
its own data format, device discovery, and Thing Description generation.

- **smartlivingnext** — Downloads data from the Smart Living Next API (REFIT, Dudopark).
- **shed_eu** — Imports household sensor data from the SHED-EU dataset (see [Data Sources](#data-sources)).
  One Thing Description is generated per room, with properties named by sensor type (e.g. `temperature`, `co2`).
- **contextact_a4h** — Imports the ContextAct@A4H smart-apartment dataset (see [Data Sources](#data-sources)).
  The dataset is downloaded on demand from Mendeley. Its ~370 measured variables are grouped into one
  Thing Description per physical device (~159 devices), each exposing one property per underlying sensor
  (e.g. an environment node with `CO2_Cuisine`, `Temperature_Cuisine`, `Humidite_Cuisine`).

## Configuration

SHED-EU and ContextAct@A4H ship with a `sources.yaml` in their provider
directory. Supply your own Smart Living Next configuration with `-s`.
Keep private endpoints and device lists outside the repository.

### shed_eu

```yaml
provider: shed_eu
data_dir: providers/shed_eu

# Restrict to a range of household IDs (inclusive). Omit to load all.
# household_range: "1-10"

# Restrict to a time window. Omit to load all data.
# from: "2023-05-01T00:00:00Z"
# to: "2023-05-31T23:59:59Z"
```

### smartlivingnext

```yaml
provider: smartlivingnext
base_url: https://example.test
from: "2024-12-01T00:00:00Z"
to: "2024-12-31T23:59:59Z"
devices:
  - id: meter-1
    type: smart_meter
    title: Example meter
    description: Household power consumption
    location: {building: Example}
    properties: [power]
```

### contextact_a4h

```yaml
provider: contextact_a4h
data_dir: providers/contextact_a4h/data
download_url: https://data.mendeley.com/public-api/zip/fcj2hmz5kb/download/3
download: true                # set false to use a pre-downloaded copy in data_dir
months: [november]            # july and/or november (2016)
variant: change               # "change" (on value change) or "update" (every update)

# Optional finer time window:
# from: "2016-11-01T00:00:00Z"
# to: "2016-11-21T23:59:59Z"
```

The dataset (about 220 MB extracted) is fetched once from Mendeley and cached
under `data_dir`. Git ignores that directory and subsequent builds reuse it.

## Usage

### Build fixtures

Choose one provider to build a fixture database.

```bash
wot-replay build smartlivingnext -s my_sources.yaml
wot-replay build shed_eu --force-overwrite
wot-replay build contextact_a4h          # downloads the dataset on first run
```

Use `-s` and `-o` to select the configuration and output paths.

```bash
wot-replay build smartlivingnext -s my_sources.yaml -o my.db
```

### Serve

Start the replay server with the default settings.

```bash
wot-replay serve
```

You can also specify the database, port and public URL.

```bash
wot-replay serve --db fixtures.db --port 9000 --base-url http://localhost:9000
```

### Install

Install with Python 3.12 or later from GitHub.

```bash
pip install git+https://github.com/wotbotdev/wot-replay.git
```

For local development, install the checkout in editable mode.

```bash
pip install -e .
```

## Data Sources

The **shed_eu** provider uses the SHED-EU dataset, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

> Winterberger, S., An, D., Biallas, M., & Paice, A. (2024).
> *Smart Home environment data across 4 European countries* [Dataset].
> Zenodo. https://doi.org/10.5281/zenodo.14243471

The **contextact_a4h** provider uses the ContextAct@A4H dataset, licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

> Lago, P. (2019). *ContextAct @ A4H Dataset*, Mendeley Data, V3.
> https://doi.org/10.17632/fcj2hmz5kb.3

The accompanying paper describes the recording setup.

> Lago, P., Lang, F., Roncancio, C., Jiménez-Guarín, C., Mateescu, R., & Bonnefond, N. (2017).
> *The ContextAct@A4H Real-Life Dataset of Daily-Living Activities.* In Modeling and Using Context
> (CONTEXT 2017), LNCS vol. 10257. Springer, Cham.

## Test

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

For a release, update `VERSION` and `pyproject.toml` together. Use a matching
`v<version>` tag. Verify the wheel, source archive and locally built image
with the following commands.

```sh
python -m pip install build
python -m build
./build-images.sh
python scripts/check-release.py --dist --images
```

## License

The software uses the [MIT License](LICENSE). See [NOTICE.md](NOTICE.md),
[third-party and dataset credits](THIRD_PARTY_NOTICES.md) and the
[license texts](licenses/). The Python distributions include these files.
In the image they are under `/usr/share/doc/wot-replay/`. Check the original
dataset terms before sharing a fixture database or generated descriptions.
