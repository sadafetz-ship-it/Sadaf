import sys, shutil
from gradio_client import Client, handle_file
mode, src, out, p = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
if mode == 'token':
    c = Client('https://black-forest-labs-flux-1-kontext-dev.hf.space', token='hf_proxyinjectedplaceholder0000000000', download_files='/tmp/claude-0/s/854333140733/scratchpad/ref/gr', verbose=False)
else:
    c = Client('https://black-forest-labs-flux-1-kontext-dev.hf.space', download_files='/tmp/claude-0/s/854333140733/scratchpad/ref/gr', verbose=False)
    c.headers.pop('x-hf-authorization', None); c.headers['Authorization'] = 'Bearer hf_proxyinjectedplaceholder0000000000'
r = c.predict(input_image=handle_file(src), prompt=p, seed=7, randomize_seed=False, guidance_scale=2.5, steps=24, api_name='/infer')
x = r[0]; x = x.get('path', x) if isinstance(x, dict) else x
shutil.copy(x, out); print('ok', out)
