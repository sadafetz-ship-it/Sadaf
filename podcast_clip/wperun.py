import sys, wave, numpy as np
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
w = wave.open(sys.argv[1]); sr = w.getframerate()
y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
size, shift = 512, 128
Y = stft(y[None], size=size, shift=shift).transpose(2, 0, 1)  # F x D x T
Z = wpe(Y, taps=int(sys.argv[3]) if len(sys.argv) > 3 else 10, delay=3, iterations=5, statistics_mode='full').transpose(1, 2, 0)
z = istft(Z, size=size, shift=shift)[0][:len(y)]
z = z / max(1e-9, np.abs(z).max()) * 0.9
o = wave.open(sys.argv[2], 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((z * 32767).astype(np.int16).tobytes())
