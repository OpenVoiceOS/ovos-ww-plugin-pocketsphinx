# Use from Python

<!-- agent-hint
covers: the class PocketsphinxHotWordPlugin, its constructor and methods
source: ovos_ww_plugin_pocketsphinx/__init__.py, test/test_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: index.md, pronunciation.md
-->

This page is for a program that sends audio to the engine without the OpenVoiceOS listener.

## Example

`chunks` is your source of audio: 16-bit mono PCM at 16000 Hz.

```python
from ovos_ww_plugin_pocketsphinx import PocketsphinxHotWordPlugin

engine = PocketsphinxHotWordPlugin("computer", {"phonemes": "K AH M P Y UW T ER"})

for chunk in chunks:
    engine.update(chunk)
    if engine.found_wake_word():
        print("detected")

engine.shutdown()
```

## Constructor

```python
PocketsphinxHotWordPlugin(key_phrase="hey mycroft", config=None, lang="en-us")
```

- `key_phrase` is the wake word. A name with spaces works here: `.` in `phonemes` separates the words.
- `config` holds the [configuration keys](../README.md#configuration). With `None` or `{}`, the base class reads the `hotwords` entry of that name from `mycroft.conf`.
- `lang` applies when `config` has no `lang` key.

The constructor raises `ValueError` when it has [no pronunciation or no model](pronunciation.md#load-errors).

## Methods

| Method | What it does |
|---|---|
| `update(chunk)` | Sends a chunk of audio to the engine. |
| `found_wake_word()` | Returns `True` when the sent audio holds the wake word, then resets the engine. |
| `found_wake_word(frame_data)` | Decodes one complete buffer and returns `True` or `False`. |
| `reset()` | Ends the open utterance of the decoder. |
| `shutdown()` | Calls `reset()`. |

The attribute `phonemes` holds the phones that the engine uses.
It is `None` when the engine reads the dictionary.

---

[← Prev](models.md) · [Home](index.md)
