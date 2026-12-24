# Languages and acoustic models

<!-- agent-hint
covers: the bundled model, the keys for a language other than English
source: ovos_ww_plugin_pocketsphinx/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: index.md, pronunciation.md
-->

This page tells you how to use a wake word in a language other than English.

## Example

This entry uses a Spanish model for the Portuguese word "dinossauro":

```json
{
  "hotwords": {
    "dinossauro": {
      "module": "ovos-ww-plugin-pocketsphinx",
      "hmm": "/path/to/es-es/hmm/",
      "phonemes": "d i n o s a u r o",
      "threshold": 1e-20
    }
  }
}
```

The phones must be phones of the model that `hmm` names.

## The bundled model

With no `hmm` value, and with a `lang` value that starts with `en`, the plugin uses the US English model of the `pocketsphinx` package.
The default of `lang` is `en-us`.
The plugin does not read the global `lang` of `mycroft.conf`.

## Another language

1. Get an acoustic model. CMUSphinx has [acoustic and language models](https://sourceforge.net/projects/cmusphinx/files/Acoustic%20and%20Language%20Models/) to download.
2. Set `hmm` to the directory of the model.
3. Set `phonemes` to the phones of the wake word, or set `dict` to the pronunciation dictionary of the model.
4. With `dict`, also set `lang` to the language of the wake word. The phoneme guess uses it.

If you set `hmm` and none of `lang`, `phonemes` and `dict`, the plugin reads the English dictionary with your model.

A model of a near language can serve, as in the example above.
The plugin reads no `dict` value when `phonemes` is set.

---

[← Prev](pronunciation.md) · [Home](index.md) · [Next →](python.md)
