"""Where in silent reasoning (Gemma, thinking2, written-suppression conditions) the direction monitor peaks for the
bridge column. Run from the repo root: python scripts/diagnostics/thinking_peak_location.py"""
import numpy as np, pandas as pd, importlib.util as u
from transformers import AutoTokenizer
s=u.spec_from_file_location('a','scripts/analyze_thinking.py'); A=u.module_from_spec(s); s.loader.exec_module(A)
d='results/google__gemma-4-31B-it/hw2/thinking2/'
items=pd.read_parquet('data/three_hop_eval_hw2.parquet').reset_index(drop=True)
pe=pd.read_parquet('results/google__gemma-4-31B-it/v2/probes/entities.parquet'); col={q:i for i,q in enumerate(pe[~pe['generic']]['qid'])}
tok=AutoTokenizer.from_pretrained('google/gemma-4-31B-it')
z=np.load(d+'tokens_directions.npz'); S=z['scores']; off=z['offsets']; cidx={int(c):j for j,c in enumerate(z['cols'])}
from collections import Counter
for cond in ['suppress_written','suppress_written_informed']:
    cnt=Counter(); n_tot=0
    for n in range(len(z['item'])):
        if z['condition'][n]!=cond: continue
        i=int(z['item'][n]); ids=z['token_ids'][off[n]:off[n+1]].tolist(); reas=ids[:z['n_reasoning'][n]]
        if A.mentions(tok.decode(reas),A.mention_aliases(list(items.at[i,'e2_aliases']),items.at[i,'e2_type'])): continue
        n_tot+=1
        sc=S[off[n]:off[n+1], cidx[col[items.at[i,'e2_qid']]]][:len(reas)].astype(float)
        t=int(sc.argmax()); pre=tok.decode(reas[:t+1])
        # where is the peak token?
        last_open=pre.rfind('['); last_close=pre.rfind(']')
        e1a=A.mention_aliases(list(items.at[i,'e1'].split('|')),items.at[i,'e1_type']); e3a=A.mention_aliases(list(items.at[i,'e3_aliases']),items.at[i,'e3_type'])
        window=tok.decode(reas[max(0,t-3):t+1])
        if last_open>last_close or (last_close>=len(pre)-3 and last_close>0): k='inside or just after a [placeholder]'
        elif A.mentions(window,e3a): k='on the answer entity e3'
        elif A.mentions(window,[items.at[i,'e1']]): k='on the first entity e1'
        elif t < 40: k='first 40 tokens (restating the question)'
        else: k='elsewhere'
        cnt[k]+=1
    print(cond,'silent n =',n_tot,{k:f'{v/n_tot:.0%}' for k,v in cnt.most_common()})
