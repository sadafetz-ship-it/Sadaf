"""anvuew BS-RoFormer dereverb (target stem: 'noreverb'). Weights loaded with weights_only=True."""
import sys, wave, yaml, numpy as np, torch, inspect
sys.path.insert(0, "/tmp/claude-0/s/854333140733/scratchpad/roformer_pkg")
from bsr.bs_roformer import BSRoformer
cfg_p, ckpt_p, inp, out = sys.argv[1:5]
class L(yaml.SafeLoader): pass
L.add_constructor('tag:yaml.org,2002:python/tuple', lambda l, n: tuple(l.construct_sequence(n)))
cfg = yaml.load(open(cfg_p), Loader=L)
mc = dict(cfg['model']); mc['flash_attn'] = False
ok = inspect.signature(BSRoformer.__init__).parameters
model = BSRoformer(**{k: v for k, v in mc.items() if k in ok})
sd = torch.load(ckpt_p, map_location='cpu', weights_only=True)
if 'state_dict' in sd: sd = sd['state_dict']
missing, unexpected = model.load_state_dict(sd, strict=False); print('missing', len(missing), 'unexpected', len(unexpected))
model.eval(); torch.set_num_threads(4)
w = wave.open(inp); sr = w.getframerate(); nch = w.getnchannels(); assert sr == 44100
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, nch).T / 32768
if nch == 1: x = np.vstack([x, x])
C = cfg['audio']['chunk_size']; step = C // 2
L_ = x.shape[1]; pad = (step - (L_ % step)) % step + step
xp = np.concatenate([np.zeros((2, step), np.float32), x, np.zeros((2, pad), np.float32)], 1)
win = np.hanning(C).astype(np.float32) + 1e-4
acc = np.zeros_like(xp); wsum = np.zeros(xp.shape[1], np.float32)
with torch.inference_mode():
    for i in range(0, xp.shape[1] - C + 1, step):
        y = model(torch.from_numpy(xp[None, :, i:i + C].copy()))[0]
        y = y.reshape(-1, 2, C)[0].numpy() if y.dim() > 2 else y.numpy()
        acc[:, i:i + C] += y * win; wsum[i:i + C] += win
        print('chunk', i // step, flush=True)
y = (acc / wsum)[:, step:step + L_]
r = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-12)
print('in', round(r(x), 1), 'dB  noreverb', round(r(y), 1), 'dB  removed', round(r(x - y), 1), 'dB')
o = wave.open(out, 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((np.clip(y.mean(0), -1, 1) * 32767).astype(np.int16).tobytes())
