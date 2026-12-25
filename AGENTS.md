# Agent notes

An OpenVoiceOS wake word plugin that detects a key phrase with PocketSphinx.
It registers `ovos-ww-plugin-pocketsphinx` in the entry point groups `opm.wake_word` and `mycroft.plugin.wake_word`.

## Map

| Path | Content |
|---|---|
| `ovos_ww_plugin_pocketsphinx/__init__.py` | The whole plugin: `PocketsphinxHotWordPlugin` and the phoneme guess. |
| `ovos_ww_plugin_pocketsphinx/version.py` | Version. The release workflow writes it. |
| `pyproject.toml` | Metadata, dependencies, the `g2p` extra, entry points. |
| `test/test_plugin.py` | Detection tests with `test/goforward.raw`, and phoneme guess tests. |
| `test/license_tests.py` | License check of the dependencies. |
| `docs/` | User pages. `docs/check_examples.py` compares them with the source. |

## Setup and tests

`.github/workflows/build-tests.yml` builds the wheel, installs it with the `g2p` extra, and runs `pytest test -v`.
It uses the Python versions that the file lists.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[g2p]" pytest
.venv/bin/pytest test -v
```

`.github/workflows/lint.yml` runs ruff:

```bash
uvx ruff check .
```

Check the documentation against the source:

```bash
python3 docs/check_examples.py
```

## Rules

- Do not edit `version.py`. `release_workflow.yml` and `publish_stable.yml` change it.
- Open a pull request against `dev`.
- The tests expect the built-in value of `hey mycroft` and a `ValueError` for a word with no pronunciation.
- The tests of `packaged_lexicons` call `orthography2ipa.clear_lexicons()`, because the lexicons are process-wide.
- A change of a configuration key, a default or an error message needs the same change in `README.md` and `docs/`.

See `docs/index.md` for the user pages.
