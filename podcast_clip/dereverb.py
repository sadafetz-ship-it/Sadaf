"""Late-reverberation suppression (Lebart/Habets statistical model) on top of a WPE output."""
import sys, wave, numpy as np
from scipy.signal import stft, istft
inp, out = sys.argv[1], sys.argv[2]
T60 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45   # assumed room decay
FLOOR_DB = float(sys.argv[4]) if len(sys.argv) > 4 else -12
w = wave.open(inp); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
nper, hop = 1024, 256
f, t, X = stft(x, sr, nperseg=nper, noverlap=nper - hop)
P = np.abs(X) ** 2
# smooth power over time a little
a = 0.6; Ps = P.copy()
for k in range(1, P.shape[1]): Ps[:, k] = a * Ps[:, k - 1] + (1 - a) * P[:, k]
delay_s = 0.05                                    # reflections later than 50 ms = "late" reverb / echo
N = max(1, int(round(delay_s * sr / hop)))
decay = np.exp(-2 * 6.908 * delay_s / T60)
Late = np.zeros_like(Ps); Late[:, N:] = decay * Ps[:, :-N]
snr_post = np.maximum(P / (Late + 1e-12) - 1, 0)
G = snr_post / (snr_post + 1)                     # Wiener gain
G = np.maximum(G, 10 ** (FLOOR_DB / 20))
# smooth gain over freq to avoid musical noise
from scipy.ndimage import uniform_filter
G = uniform_filter(G, size=(3, 3))
_, y = istft(G * X, sr, nperseg=nper, noverlap=nper - hop)
y = y[:len(x)]; y = y / max(1e-9, np.abs(y).max()) * 0.9
o = wave.open(out, 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((y * 32767).astype(np.int16).tobytes())
