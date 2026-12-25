# PocketSphinx wake word plugin

<!-- agent-hint
covers: install, mycroft.conf configuration, configuration keys, one Python example
source: ovos_ww_plugin_pocketsphinx/__init__.py, pyproject.toml, test/test_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin detects a wake word with [PocketSphinx](https://github.com/cmusphinx/pocketsphinx).
You write the wake word as text, so you do not train a model.
The default is the US English acoustic model of the `pocketsphinx` package.
Another language needs your own [acoustic model](docs/models.md).

## Install

The PyPI release 0.1.4 depends on `pocketsphinx~=0.1`.
These pages do not describe that release or an earlier one.
Install from a copy of this repository, in the environment that runs OpenVoiceOS:

```bash
git clone https://github.com/OpenVoiceOS/ovos-ww-plugin-pocketsphinx
cd ovos-ww-plugin-pocketsphinx
uv pip install .
```

The `g2p` extra guesses the phonemes of a word that is not in the dictionary.
Its `scriptconv` requirement needs a prerelease, so use this command for it:

```bash
uv pip install --prerelease=allow ".[g2p]"
```

## Configuration

Add this to `~/.config/mycroft/mycroft.conf`, then restart the listener:

```json
{
  "listener": {
    "wake_word": "computer"
  },
  "hotwords": {
    "computer": {
      "module": "ovos-ww-plugin-pocketsphinx",
      "threshold": 1e-30,
      "listen": true
    }
  }
}
```

The name of the `hotwords` entry is the wake word.
These keys go in the entry:

| Key | Default | Effect |
|---|---|---|
| `threshold` | `1e-30` | Detection threshold. A smaller value gives more detections and more false detections. |
| `phonemes` | not set | Phones of the wake word, with `.` between words. |
| `dict` | bundled `cmudict-en-us.dict` for English | Pronunciation dictionary. The plugin reads it when it has no `phonemes` value. |
| `hmm` | bundled model for English | Directory of the acoustic model. Another language must set it. |
| `lang` | `en-us` | Language of the wake word. The plugin does not read the global `lang` of `mycroft.conf`. |
| `packaged_lexicons` | `true` | The phoneme guess uses the exceptions of the installed [o2i-lexicons](https://github.com/TigreGotico/o2i-lexicons) package. |
| `sample_rate` | `16000` | Sample rate of the audio, in Hz. |
| `phoneme_duration` | `120` | Milliseconds for each phone, to compute `expected_duration`. A `.` in `phonemes` counts as a phone. When the phones come from the dictionary, the plugin counts the letters of the wake word instead. |
| `expected_duration` | computed | Length of the wake word, in seconds. Detection does not use it. |

## Wake words of more than one word

`ovos-dinkum-listener` changes each space in a wake word name to `_`.
Write the entry name with `_`.
The plugin then reads the name as one word, so give all the phones as one group, without `.`:

```json
{
  "listener": {
    "wake_word": "hey_computer"
  },
  "hotwords": {
    "hey_computer": {
      "module": "ovos-ww-plugin-pocketsphinx",
      "phonemes": "HH EY K AH M P Y UW T ER",
      "listen": true
    }
  }
}
```

The same rule applies to `hey_mycroft`.
See [Pronunciation](docs/pronunciation.md).

## Example

Run this from the root of the repository.
The audio file is a recording of "go forward ten meters".

```python
from ovos_ww_plugin_pocketsphinx import PocketsphinxHotWordPlugin

with open("test/goforward.raw", "rb") as f:
    audio = f.read()

engine = PocketsphinxHotWordPlugin("go forward", {"phonemes": "G OW . F AO R W ER D"})
print(engine.found_wake_word(audio))
```

```
True
```

## Documentation

| Page | What you get there |
|---|---|
| [Pronunciation](docs/pronunciation.md) | Phonemes, the dictionary, the phoneme guess and the load errors. |
| [Languages and acoustic models](docs/models.md) | How to use a language other than English. |
| [Use from Python](docs/python.md) | The class and its methods. |
| [Wake-word plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/wake-word-plugins/) | Wake word configuration in OpenVoiceOS and the other engines. |

## License

[Apache-2.0](LICENSE)
