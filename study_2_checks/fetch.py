import sys,os,time,urllib.request as u
D=sys.argv[1]
F=[('datasets/nebius/SWE-rebench-openhands-trajectories','trajectories.parquet','data/openhands.parquet'),
('datasets/nebius/SWE-rebench','data/test-00000-of-00002.parquet','data/swer-0.parquet'),('datasets/nebius/SWE-rebench','data/test-00001-of-00002.parquet','data/swer-1.parquet'),
('ggml-org/gpt-oss-20b-GGUF','gpt-oss-20b-MXFP4.gguf','models/gpt-oss-20b.gguf'),
('unsloth/Devstral-Small-2-24B-Instruct-2512-GGUF','Devstral-Small-2-24B-Instruct-2512-Q4_K_M.gguf','models/devstral-small-2.gguf'),
('unsloth/gemma-4-26B-A4B-it-GGUF','gemma-4-26B-A4B-it-UD-Q4_K_M.gguf','models/gemma-4-26b.gguf'),
('ggml-org/Qwen3.6-35B-A3B-GGUF','Qwen3.6-35B-A3B-Q4_K_M.gguf','models/qwen3.6-35b.gguf'),
('ggml-org/NVIDIA-Nemotron-3-Nano-30B-A3B-GGUF','NVIDIA-Nemotron-3-Nano-30B-A3B-Q4_K_M.gguf','models/nemotron-3-nano.gguf')]
F=[x for x in F if len(sys.argv)<3 or any(w in x[2] for w in sys.argv[2:])]
for r,p,o in F:
    o=os.path.join(D,o); url=f'https://huggingface.co/{r}/resolve/main/{p}'
    for k in range(40):
        try:
            h=os.path.getsize(o) if os.path.exists(o) else 0
            q=u.urlopen(u.Request(url,headers={'User-Agent':'python','Range':f'bytes={h}-'}),timeout=60)
            tot=int(q.headers['Content-Range'].split('/')[1])
            with open(o,'ab') as f:
                while (b:=q.read(1<<22)): f.write(b)
            if os.path.getsize(o)==tot: print(time.strftime('%H:%M:%S'),o,tot,flush=True); break
        except u.HTTPError as e:
            if e.code==416: print('done',o,flush=True); break
            print(e,flush=True); time.sleep(5)
        except Exception as e: print(repr(e)[:100],flush=True); time.sleep(5)
    else: print('FAILED',o,flush=True)
print('ALL')
