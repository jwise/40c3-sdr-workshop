"""
sdr_wrap utilities for 40C3 SDR workshop

If lost, return to https://joshuawise.com/resources/40c3-sdr/ !
"""

__author__ = "Joshua Wise <joshua@joshuawise.com>"

import sys

# Make sure we have everything else needed for the course.
try:
    import numpy as np
    import matplotlib.pyplot as plt
    import scipy
except Exception as e:
    print("""
It looks like you are missing at least one Python package needed for the
course.  Make sure that you are running this from a virtualenv in which you
installed the course's requirements.txt.

If you need help, please flag down course staff.  We're here to help!

Here's the exception when I tried to import things:

""", file=sys.stderr)
    raise

try:
    import sounddevice as sd
except Exception as e:
    print("""
    
You appear not to have the Python sounddevice module.  Hopefully we can
still use Jupyter audio...

""")

"""
The underlying rtlsdr.RtlSdr object.  We cache it between calls and reset
it when things go wrong since the underlying SDR library can be kind of
flaky.

Initialized by _get_sdr() (hidden at the bottom of this file, since it's
kind of in the way).
"""
_sdr = None
_sdr_is_direct_sampling = False

"""The last known center frequency."""
_Fc = 1e6

def set_center_frequency(Fc: float):
    """
    Changes the RTL-SDR hardware's center frequency.

    Fc is specified in Hertz.  (Try passing in 1e6 for 1MHz.)
    """

    global _Fc
    
    assert Fc > 0, "center frequency must be non-negative!"
    assert Fc < 14e6 or Fc > 30e6, "RTL-SDR cannot tune between approximately 14 and 30 MHz (ask course staff as to why)"
    assert Fc < 1900e6, "RTL-SDR cannot tune higher than approximately 1.9GHz"

    _Fc = None
    _get_sdr()
    _set_center_frequency(Fc)
    # XXX: swap this around and test it
    _Fc = Fc

def _set_center_frequency(Fc: float):
    global _sdr_is_direct_sampling
    global _sdr

    if Fc < 14e6:
        # RTL-SDR v3 needs a special trick to downmix < 14MHz
        if not _sdr_is_direct_sampling:
            _sdr_is_direct_sampling = True
            _sdr.set_direct_sampling('q')
    else:
        # worse than that, _sdr.set_direct_sampling does not work on some
        # drivers -- reset the dongle rather than trying to disable it!
        if _sdr_is_direct_sampling:
            # _sdr.set_direct_sampling(False)
            _sdr.close()
            _sdr = None
            _get_sdr()
    _sdr.fc = Fc


def get_samples(nsamp: int = 5e6) -> np.ndarray[tuple[int], np.dtype[np.complex128]]:
    """
    Reads some samples from the RTL-SDR hardware.

    Returns a 1D NumPy vector with the requested number of samples.  (The
    default sample rate is 1e6 samples per second; so the default number
    of samples, 5e6 samples, is 5 seconds of data.)
    """

    global _sdr

    nsamp = int(nsamp)
    assert nsamp > 0

    _get_sdr()

    print(f"Capturing {nsamp/1e6:.1f} seconds of samples, please wait...")
    try:
        sarr = []
        while nsamp:
            # The RTL-SDR stack is brittle, and we need to read not more than
            # 16k samples at a time, and always a multiple of 1k.
            #
            # Adjust the sample size to behave appropriately.
            adjread = thisread = min(nsamp, 16384)
            if thisread % 1024:
                adjread = thisread + 1024 - (thisread % 1024)
            sarr.append(_sdr.read_samples(max(1024, adjread))[:thisread])
            nsamp -= thisread
        print(f"...done!")
        return np.concat(sarr)
    except:
        # Failing to get a sample results in the SDR driver locking up;
        # if it does, shut it down and try again later.
        _sdr.close()
        _sdr = None
        raise


def plot_spectrogram(ar: np.ndarray[tuple[int], np.dtype[np.complex128]],
                     Fs: float = 1e6,
                     Fc: float = None,
                     fft_size: int = 512,
                     vmin: float = -25,
                     vmax: float = -3,
                     norm: bool = True):
    """
    Plot a spectogram with matplotlib.

    Uses a Fast Fourier Transform to compute a spectogram, and plots it with
    matplotlib.  Colors are scaled with logarithmic amplitude (i.e., the color
    bar at top reads decibels with respect to the loudest signal received).

    Parameters:

    Fs is the sampling frequency (specified in Hertz).
    
    Fc is the center frequency (specified in Hertz).
    
    (Fs and Fc do not affect the computation, but just affect the label shown
    at the top.)

    fft_size is the size of the transform (trading off temporal resolution for
    frequency resolution).  Try power-of-2 fft_size values like 128 or 2048 to
    see different results!

    vmin and vmax are the scaling range of the color representation, in 
    decibels.  If norm is specified, the maximum amplitude of the input signal
    is normalized to 0 dB.
    """

    if Fc is None:
        global _Fc
        if _Fc:
            Fc = _Fc
        else:
            Fc = 0
    
    # Some of the below operations are in-place modifies; give them a new
    # buffer to work with.
    ar = ar.copy()
    
    # If the input array is not a multiple of the FFT size, we need to trim
    # the last samples.
    if ar.shape[0] % fft_size:
        ar = ar[:-(ar.shape[0] % fft_size)]

    ar_blocks = ar.reshape(-1, fft_size)
    
    # We use a Hamming window to filter frequencies that are changing over
    # time.  Why we do this is sort of outside of the scope of our workshop,
    # but try commenting out this line and see what happens!
    ar_blocks *= scipy.signal.windows.hamming(fft_size)
    fft = scipy.fft.fft(ar_blocks) / fft_size

    # This should be familiar from Exercise #3...
    if norm:
        fft /= np.max(np.abs(fft))

    # The center frequency is in bucket 0 after a FFT, and negative
    # frequencies are actually at the top of the FFT (i.e., bin -1 is at 
    # fft[:, -1]).  Roll it around to place the center frequency visually
    # in the center of the graph.
    fft = np.roll(fft, fft_size // 2, axis=1)

    # Decibels are defined as 10^(k/10); we convert backwards into dB from
    # linear power.  (Why we use logarithmic power is also sort of out of
    # scope for today, but is definitely fascinating.)
    fft_db = np.log10(np.abs(fft) + 1e-40) * 10
    
    fig,ax = plt.subplots(1,1,figsize=(3.5,6))
    plot = ax.matshow(fft_db,
                      vmin=vmin, vmax=vmax,
                      extent=[
                          Fc - Fs / 2, Fc + Fs / 2,
                          ar.shape[0] / Fs, 0],
                      aspect='auto')
    ax.set_xlabel("Frequency")
    ax.set_ylabel("Time (seconds)")
    def format_freq(freq, pos):
        sign = "-" if freq < 0 else ""
        freq = abs(freq)
        if freq < 1000:
            return f"{sign}{freq:.0f}"
        elif freq < 10000:
            return f"{sign}{freq/1000:.1f}K"
        elif freq < 100000:
            return f"{sign}{freq/1000:.0f}K"
        else:
            return f"{sign}{freq/1e6:.1f}M"
    ax.xaxis.set_major_formatter(format_freq)
    fig.colorbar(plot, format="%.0f dB", location="top")
    plt.tight_layout()
    plt.show()


def _get_sdr():
    global _sdr
    global _sdr_is_direct_sampling

    if _sdr:
        return

    try:
        from rtlsdr import RtlSdr
    except Exception as e:
        print("""
sdr_wrap could not import rtlsdr!

Make sure that you:
  * are running this from a virtualenv in which you installed the
    course's requirements.txt (`pip install -r requirements.txt`), or:
  * installed pyrtlsdr with its drivers (`pip install pyrtlsdr[lib]`)

If the drivers aren't available for some reason:
  * try installing native drivers for your platform
      (on MacOS: brew install librtlsdr)
      (on Linux: hopefully you know how to drive your package manager...)

If you need help, please flag down course staff.  We're here to help!

Here's the exception it threw:

""", file=sys.stderr)
        raise

    try:
        _sdr = RtlSdr()
        _sdr.rs = 1e6
        _sdr.gain = 'auto'
        _sdr_is_direct_sampling = False
        if _Fc:
            _set_center_frequency(_Fc)
    except Exception as e:
        print("""
sdr_wrap could not connect to the RTL-SDR!

Make sure that:
  * the RTL-SDR is plugged in
  * any other processes using the RTL-SDR have been terminated
      (if you have multiple Jupyter tabs, go to Kernel -> Shut Down All
       Kernels... to clear any old users out)
  * Linux users: the RTL-SDR kernel module has been unloaded
      (try running:
        $ sudo modprobe -r dvb_usb_rtl28xxu
      )
  * Linux users: you have udev rules set up appropriately 
      (try installing your system's librtlsdr0 package, or try running:
        $ sudo wget -O /etc/udev/rules.d/99-rtlsdr.rules https://raw.githubusercontent.com/osmocom/rtl-sdr/refs/heads/master/rtl-sdr.rules
      )

If you need help, please flag down course staff.  We're here to help!

Here's the exception it threw:

""", file=sys.stderr)
        _sdr = None
        raise

_IPython_display = None
try:
    from IPython.core.interactiveshell import InteractiveShell as _InteractiveShell
    if _InteractiveShell.initialized():
        # This doesn't catch terminal IPythons, but if you do that, I hope
        # you know what you're getting into.
        import IPython.display
        _IPython_display = IPython.display
except:
    pass

try:
    import sounddevice as _sd
except:
    pass

def play_audio(samples: np.ndarray[tuple[int], np.dtype[np.double]],
               srate: int):
    if _IPython_display:
        _IPython_display.display(_IPython_display.Audio(samples, rate=srate, normalize=False))
    elif _sd:
        _sd.play(samples, srate)
    else:
        print("""
Neither Jupyter nor sounddevice were available, so I could not play audio. 
Sorry about that.

If you need help, please flag down course staff.  We're here to help!
""", file=sys.stderr)

__all__ = ["set_center_frequency", "get_samples", "plot_spectrogram", "play_audio"]