import json
import re

import pytest

from musa.judging.contracts import JudgeJudgment, JudgeRequest
from musa.judging.structured import judgment_pattern


def example(family, mode, status):
    request = JudgeRequest.model_validate(dict(request_id='opaque-request',presentation_id='0',family=family,
        mode=mode,query={'text':'warm bass'},candidates=[dict(candidate_id=f'c{i}',**({'caption':'Warm bass'} if family=='caption_text' else {})) for i in range(1 if mode=='pointwise' else 2)]))
    out={k:getattr(request,k) for k in ('schema_version','request_id','presentation_id','family','mode')}
    out['status']=status
    out['candidates']=[]
    for c in request.candidates:
        ratings={'candidate_id':c.candidate_id}
        for name in ('semantic_match','musical_fit','production_usability'):
            supported=family!='caption_text' or name=='semantic_match'
            dim='rated' if supported and status=='ok' else 'abstain' if supported else 'unsupported'
            ratings[name]=dict(status=dim,score=4 if dim=='rated' else None,evidence='Warm bass timbre')
        out['candidates'].append(ratings)
    out.update(preference='not_applicable' if mode=='pointwise' else 'tie' if status=='ok' else 'abstain',error=None)
    return request,out


@pytest.mark.parametrize('family',['local_audio','caption_text'])
@pytest.mark.parametrize('mode',['pointwise','pairwise'])
@pytest.mark.parametrize('status',['ok','abstain'])
def test_grammar_accepts_contract_valid_ratings_ties_and_abstentions(family,mode,status):
    request,out=example(family,mode,status)
    raw=json.dumps(out,separators=(',',':'))
    assert re.fullmatch(judgment_pattern(request),raw)
    JudgeJudgment.model_validate_json(raw).validate_for(request)


def test_grammar_rejects_wrong_ids_scores_capabilities_and_empty_evidence():
    request,out=example('caption_text','pointwise','ok')
    raw=json.dumps(out,separators=(',',':'))
    pattern=judgment_pattern(request)
    for bad in (raw.replace('opaque-request','wrong'),raw.replace('"score":4','"score":6'),
                raw.replace('"unsupported"','"abstain"'),raw.replace('Warm bass timbre',''),
                raw.replace('Warm bass timbre',' '.join(['word']*21)),raw.replace('"status":"ok"','"status":"abstain"')):
        assert not re.fullmatch(pattern,bad)


def test_actual_character_parser_accepts_complete_pairwise_json():
    lmfe=pytest.importorskip('lmformatenforcer')
    request,out=example('local_audio','pairwise','ok')
    parser=lmfe.RegexParser(judgment_pattern(request))
    for char in json.dumps(out,separators=(',',':')):
        assert char in parser.get_allowed_characters()
        parser=parser.add_character(char)
    assert parser.can_end()


def test_vocabulary_setup_reads_special_ids_once():
    pytest.importorskip('lmformatenforcer')
    from musa.judging.structured import build_tokenizer_data
    from musa.judging.structured import TokenizerSnapshot
    class TinyTokenizer:
        reads=0
        eos_token_id=7
        @property
        def all_special_ids(self):
            self.reads+=1
            return [7]
        def encode(self,text): return [0]
        def decode(self,ids): return ''.join('0abcdef!'[i] for i in ids)
    tokenizer=TinyTokenizer()
    data=build_tokenizer_data(TokenizerSnapshot(tokenizer),vocab_size=8)
    assert tokenizer.reads==1 and data.eos_token_id==7


def test_decoding_amendment_preserves_frozen_rubrics_splits_and_prompts():
    from pathlib import Path
    from musa.judging.protocol import load_protocol,sha256_file
    root=Path(__file__).resolve().parents[1]/'benchmarks/judges'
    old,new=load_protocol(root/'v1'),load_protocol(root/'v1.1')
    assert new['amendment']['parent_protocol_sha256']==sha256_file(root/'v1/protocol.json')
    for key in ('splits','dimensions','pilot','final','analysis','source_query_sha256','source_configuration_sha256'):
        assert old[key]==new[key]
    for name in ('prompt.txt','caption_prompt.txt'):
        assert (root/'v1'/name).read_bytes()==(root/'v1.1'/name).read_bytes()


def test_public_core_prefix_bridge_enforces_tokens_and_eos():
    lmfe=pytest.importorskip('lmformatenforcer')
    from types import SimpleNamespace
    from musa.judging.structured import TokenizerSnapshot,build_tokenizer_data,build_prefix_constraint
    class TinyTokenizer:
        all_special_ids=[7]
        eos_token_id=7
        def encode(self,text):return [0]
        def decode(self,ids):return ''.join('0{}abcd!'[i] for i in ids)
    data=build_tokenizer_data(TokenizerSnapshot(TinyTokenizer()),vocab_size=8)
    fn=build_prefix_constraint(data,lmfe.RegexParser(r'\{\}'))
    assert fn(0,SimpleNamespace(tolist=lambda:[7]))==[1]
    assert fn(0,SimpleNamespace(tolist=lambda:[7,1]))==[2]
    assert fn(0,SimpleNamespace(tolist=lambda:[7,1,2]))==[7]
