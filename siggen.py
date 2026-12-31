import sys
import scipy
import numpy as np
from audiocomplib import PeakLimiter

_SIGGEN_FS = 1e6
_example_am_signal = None

def example_am_signal():
    global _example_am_signal
    if _example_am_signal:
        return _example_am_signal

    print("""
Synthesizing example signal.  This could take up to 15 seconds or so,
depending on your CPU speed, and should only happen once in the lifetime
of each Jupyter kernel.
""", file=sys.stderr)
    
    print("(loading audio files)", file=sys.stderr)
    _, s1 = scipy.io.wavfile.read('siggen/signal1.wav')
    s1 = np.concat((s1, s1, s1)).astype(np.float32)
    _, s2 = scipy.io.wavfile.read('siggen/signal2.wav')
    s2 = np.concat((s2, s2, s2, s2)).astype(np.float32)
    _, s3 = scipy.io.wavfile.read('siggen/signal3.wav')
    _, sr = scipy.io.wavfile.read('siggen/FRIEND.wav')
    s3 = np.concat((s3, sr)).astype(np.float32)

    limiter = PeakLimiter(threshold = -1.0, attack_time_ms = 0.1, release_time_ms = 1.0)
    s1 = limiter.process((s1 * 1.4).reshape((1, -1)), sample_rate = 22050).reshape((-1, ))
    s2 = limiter.process((s2 * 1.6).reshape((1, -1)), sample_rate = 16000).reshape((-1, ))
    s3 = limiter.process((s3 * 1.4).reshape((1, -1)), sample_rate = 16000).reshape((-1, ))
    
    s1 = np.minimum(np.maximum(s1, -1.0), 1.0)
    s2 = np.minimum(np.maximum(s2, -1.0), 1.0)
    s3 = np.minimum(np.maximum(s3, -1.0), 1.0)

    # Of course, if I wanted to do this efficiently, I would ask fred
    # harris, and do a polyphase interpolation.  But gosh, computers are
    # fast these days...
    print("(interpolating to sample rate)", file=sys.stderr)
    s1_r = np.interp(np.arange(len(s1) * _SIGGEN_FS // 22050) * 22050 / _SIGGEN_FS, np.arange(len(s1)), s1).astype(np.float32)
    s2_r = np.interp(np.arange(len(s2) * _SIGGEN_FS // 16000) * 16000 / _SIGGEN_FS, np.arange(len(s2)), s2).astype(np.float32)
    s3_r = np.interp(np.arange(len(s3) * _SIGGEN_FS // 16000) * 16000 / _SIGGEN_FS, np.arange(len(s3)), s3).astype(np.float32)

    s1_r /= max(np.abs(s1_r))
    s2_r /= max(np.abs(s2_r))
    s3_r /= max(np.abs(s3_r))

    filt = scipy.signal.firwin(numtaps=100, cutoff=6e3, fs = _SIGGEN_FS)
    s1_f = scipy.signal.convolve(s1_r, filt)
    s2_f = scipy.signal.convolve(s2_r, filt)
    s3_f = scipy.signal.convolve(s3_r, filt)

    s1_f = np.pad(s1_f, ((0, max(len(s1_f), len(s2_f), len(s3_f)) - len(s1_f))))
    s2_f = np.pad(s2_f, ((0, max(len(s1_f), len(s2_f), len(s3_f)) - len(s2_f))))
    s3_f = np.pad(s3_f, ((0, max(len(s1_f), len(s2_f), len(s3_f)) - len(s3_f))))

    print("(upconverting)", file=sys.stderr)
    s1_sh = (s1_f.astype(np.complex64) + 1.1) * np.exp(2j * np.pi * (100000 / _SIGGEN_FS) * np.arange(s1_f.shape[0]))
    s2_sh = (s2_f.astype(np.complex64) + 1.1) * np.exp(2j * np.pi * (200000 / _SIGGEN_FS) * np.arange(s2_f.shape[0]))
    s3_sh = (s3_f.astype(np.complex64) + 1.1) * np.exp(2j * np.pi * (300000 / _SIGGEN_FS) * np.arange(s3_f.shape[0]))

    s3_sh *= 0.5

    print("(quantizing)", file=sys.stderr)
    samples = s1_sh + s2_sh + s3_sh

    samples = samples / max(np.max(np.abs(samples.real)), np.max(np.abs(samples.imag)))

    # do an extremely cheesy dither down to 8 bits.  a frequency shaping
    # dither would be even cooler, and this works better at higher sample
    # rates, but this works for now.
    samples += np.random.default_rng().random(len(samples)) * (1/110) - (1/220)
    samples += 1j * np.random.default_rng().random(len(samples)) * (1/110) - (1/220)

    samples_cs8 = np.zeros((samples.shape[0], 2, ), dtype=np.int8)
    samples_cs8[:, 0] = np.round(samples.real * 110)
    samples_cs8[:, 1] = np.round(samples.imag * 110)
    
    # add about -20dB of noise
    samples_cs8[:, 0] += (np.random.default_rng().random(len(samples_cs8)) * 24 - 12).astype(np.int8)
    samples_cs8[:, 1] += (np.random.default_rng().random(len(samples_cs8)) * 24 - 12).astype(np.int8)
    
    # convert back to complex64
    samples = samples_cs8[:, 0] + 1j * samples_cs8[:, 1]

    print("(done)", file=sys.stderr)
    
    _example_am_signal = samples

    return samples

if __name__ == '__main__':
    samples = example_am_signal()
    samples_cs8 = np.zeros((samples.shape[0], 2, ), dtype=np.int8)
    samples_cs8[:, 0] = samples.real * 120
    samples_cs8[:, 1] = samples.imag * 120
    samples_cs8.tofile('iq_samples_for_hackrf.cs8')
