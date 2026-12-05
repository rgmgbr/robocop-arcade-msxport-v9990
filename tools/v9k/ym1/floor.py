"""YM1: a recording's noise floor per second: the RMS (dBFS) of the signal above 4 kHz (an FFT high-pass) and its
quietest 50 ms within each second (the floor between notes). Usage: floor.py WAV [WAV ...]"""
import sys, wave
import numpy as np
for path in sys.argv[1:]:
    w = wave.open(path)
    sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    a = np.frombuffer(w.readframes(n), np.int16).astype(float).reshape(-1, ch).mean(1) / 32768
    print(path.split('/')[-1], 'rate', sr, 'seconds', round(n / sr, 1), 'peak', round(float(np.abs(a).max()), 3))
    out = []
    for s in range(int(n / sr)):
        x = a[s * sr:(s + 1) * sr]
        X = np.fft.rfft(x)
        X[: int(4000 * len(x) / sr)] = 0
        hp = np.fft.irfft(X, len(x))
        seg = hp[: len(hp) // (sr // 20) * (sr // 20)].reshape(-1, sr // 20)
        q = np.sqrt((seg ** 2).mean(1)).min()
        out.append('%d:%d/%d' % (s, round(20 * np.log10(np.sqrt((hp ** 2).mean()) + 1e-9)), round(20 * np.log10(q + 1e-9))))
    print(' '.join(out))
