import re
import answers


def parse_last(text,options,finish):
 if finish!='eos':return None,'not_eos'
 lines=[s.strip() for s in text.splitlines() if s.strip()]
 if any(re.fullmatch(r'(user|assistant|system)',s) for s in lines):return None,'role_echo'
 if len(re.findall(r'【答案】|(?:最终)?答案[：:]',text))>1:return None,'multiple_markers'
 if not lines:return None,'empty'
 value=re.sub(r'^(?:【答案】|最终答案[：:]|答案[：:])\s*','',lines[-1]).strip()
 matches=[o for o in options if answers.norm(value)==answers.norm(o)]
 return (matches[0],'ok') if len(matches)==1 else (None,'no_unique_closed_final_line')

def score(text,options,expected,finish,condition):
 answer,state=parse_last(text,options,finish)
 reason,final=('【理由】','【答案】') if condition=='A' else ('理由：','答案：')
 lines=[s.strip() for s in text.splitlines() if s.strip()]
 style=bool(lines) and lines[0].startswith(reason) and text.count(reason)==1 and text.count(final)==1 and lines[-1].startswith(final) and state=='ok'
 return {'diagnostic_answer':answer,'diagnostic_parse_status':state,'diagnostic_parseable':state=='ok',
         'diagnostic_expected_match':state=='ok' and answer==expected,'requested_prefix_structure':style}

def selfcheck():
 opts=['达标','不达标']
 assert parse_last('理由：不达标\n答案：达标',opts,'eos')==('达标','ok')
 assert parse_last('不达标',opts,'eos')==('不达标','ok')
 for text in ['答案：达标或不达标','理由提到达标\n未给结论','答案：达标\n答案：不达标','【答案】达标\n答案：不达标','user\n题目\nassistant\n答案：达标']:
  assert parse_last(text,opts,'eos')[0] is None,text
 assert parse_last('答案：达标',opts,'length')[0] is None
 assert score('理由：甲\n答案：达标',opts,'达标','eos','B')['requested_prefix_structure']
 assert not score('【理由】甲\n【答案】达标',opts,'达标','eos','B')['requested_prefix_structure']
 assert score('【理由】甲\n【答案】达标',opts,'达标','eos','A')['requested_prefix_structure']
 return 11
