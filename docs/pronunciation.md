# Pronunciation

<!-- agent-hint
covers: phonemes, built-in value, dictionary, phoneme guess, load errors
source: ovos_ww_plugin_pocketsphinx/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: index.md, models.md
-->

This page tells you how the plugin gets the phones of the wake word.
Read it when the engine does not load, or when it does not detect your wake word.

## Example

An entry with a `phonemes` value needs no dictionary:

```json
{
  "hotwords": {
    "computer": {
      "module": "ovos-ww-plugin-pocketsphinx",
      "phonemes": "K AH M P Y UW T ER"
    }
  }
}
```

## Order of the sources

```mermaid
flowchart TD
    A{"phonemes set?"} -->|yes| P["Use that value"]
    A -->|no| B{"Name is 'hey mycroft'?"}
    B -->|yes| H["Use the built-in value"]
    B -->|no| C{"dict set, or lang is English?"}
    C -->|no| E["Load fails"]
    C -->|yes| D{"All words in the dictionary?"}
    D -->|yes| F["Use the dictionary"]
    D -->|no| G{"Guess gives phones that the dictionary uses?"}
    G -->|yes| I["Use the guess"]
    G -->|no| E
```

1. The `phonemes` value of the entry.
2. The built-in value `HH EY . M AY K R AO F T`, for the name `hey mycroft`.
3. The dictionary: the `dict` value, or the bundled `cmudict-en-us.dict` for English.
4. The phoneme guess, when a word is not in the dictionary.

## Write the phones

- Use the phone symbols of your acoustic model. The bundled US English model uses ARPAbet, for example `HH EY`.
- Find the phones of a similar word in the dictionary of the model.
- Put `.` between the words. Give one group for each word of the name.

The plugin does not check the number of groups.
It drops each group after the last word, and a word without a group gets no pronunciation.

## Name of the wake word

The plugin gets the name of the `hotwords` entry as the wake word, in lower case.
`ovos-dinkum-listener` changes each space in that name to `_`, then loads the entry by the changed name.
An entry with a space in its name does not load.
The bundled dictionary has no word with `_`.

So, for a wake word of more than one word:

- Write the entry name with `_`, for example `hey_computer`.
- Set `phonemes` to the phones of all the words, as one group without `.`.

With `.` in the value, the plugin keeps only the first group.

### hey_mycroft

The built-in value applies to the name `hey mycroft`, with a space.
It does not apply to `hey_mycroft`.
Give the phones in the entry:

```json
{
  "hotwords": {
    "hey_mycroft": {
      "module": "ovos-ww-plugin-pocketsphinx",
      "phonemes": "HH EY M AY K R AO F T",
      "listen": true
    }
  }
}
```

The default `mycroft.conf` gives `hey_mycroft` a `fallback_ww` engine.
When this plugin fails to load, OpenVoiceOS logs the error and loads that engine.

## Phoneme guess

The guess needs the `g2p` extra, see [the install steps](../README.md#install).
It uses [orthography2ipa](https://github.com/TigreGotico/orthography2ipa) to get IPA, and [scriptconv](https://github.com/TigreGotico/scriptconv) to get ARPAbet.

- One unknown word makes the plugin guess all the words of the name. It then does not use the dictionary phones of the other words.
- The guess takes only the first part of `lang`: `pt` for `pt-BR`.
- The plugin rejects a guess with a phone that the dictionary does not use. A model with another phone set needs `phonemes` or `dict`.
- The guess is approximate. A `phonemes` value is more reliable. The plugin writes a warning with the guess to the log.

With `packaged_lexicons`, the guess uses the [o2i-lexicons](https://github.com/TigreGotico/o2i-lexicons) lexicon of the language, when the package has one.
English uses the en-GB lexicon.
The guess uses only the exceptions of that lexicon, which are words that no spelling rule can reach. It does not use the patches of the package.

orthography2ipa keeps an enabled lexicon for the whole process, so the other callers in that process use it too.
`false` does not disable a lexicon that another caller enabled.

## Load errors

| Message starts with | Cause | What to do |
|---|---|---|
| `No pocketsphinx hmm model provided` | `lang` is not English and `hmm` is not set. | Set `hmm`. |
| `No pronunciation available` | `lang` is not English, and `phonemes` and `dict` are not set. | Set `phonemes` or `dict`. |
| `words` ... `not in pronunciation dictionary` | A word is not in the dictionary, or the plugin cannot read the `dict` file, and the guess gives no result. | Check the `dict` path. Set `phonemes`, or install the `g2p` extra for an unknown word. |
| `G2P guessed phones` | The dictionary does not use a guessed phone. | Set `phonemes`. |

The guess gives no result when the `g2p` extra is absent, when a sound has no ARPAbet symbol, or when the engine fails.
When the guess gives a result and the plugin cannot read the `dict` file, the load fails with an `OSError`.

---

[Home](index.md) · [Next →](models.md)
