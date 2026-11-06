"""Transformers 5 bridge to LMFE 0.11.3's public token-enforcer API.

Copyright (c) 2023 Noam Gat. MIT License; full notice:
docs/design/lm-format-enforcer-LICENSE.txt

Algorithm follows the upstream MIT-licensed Transformers integration:
https://github.com/noamgat/lm-format-enforcer/blob/v0.11.3/lmformatenforcer/integrations/transformers.py
The v4-only import and unused diagnostic monkey-patching are unnecessary here.
"""


def tokenizer_data(tokenizer, *, vocab_size):
    from lmformatenforcer import TokenEnforcerTokenizerData
    zero = tokenizer.encode('0')[-1]
    regular = []
    for index in range(vocab_size):
        if index in tokenizer.all_special_ids:
            continue
        after_zero = tokenizer.decode([zero, index])[1:]
        regular.append((index, after_zero, len(after_zero) > len(tokenizer.decode([index]))))
    return TokenEnforcerTokenizerData(
        regular, lambda tokens: tokenizer.decode(tokens).rstrip('\ufffd'),
        tokenizer.eos_token_id, False, vocab_size)


def prefix_function(data, parser):
    from lmformatenforcer import TokenEnforcer
    enforcer = TokenEnforcer(data, parser)

    def allowed(batch_id, sent):
        return enforcer.get_allowed_tokens(sent.tolist()).allowed_tokens

    return allowed
