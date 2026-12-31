# Base code for Demystifying SDR workshop

This base code goes with my [Demystifying SDR by writing one
yourself!](https://joshuawise.com/resources/40c3-sdr/) workshop, presented
at 40C3.  The slides there are likely to be helpful.

## Getting started

To get started with this workshop:

* Check out this repository: 
  ```
  $ git clone https://codeberg.org/jwise/40c3-sdr-workshop
  $ cd 40c3-sdr-workshop
  ```
* Create a virtualenv in this directory, and activate it.  Try something like: 
  ```
  $ python3 -m venv rtlsdr_venv
  $ . rtlsdr_venv/bin/activate
  ```
* Install the required packages for this workshop.  Try something like: 
  ```
  (rtlsdr_venv)$ python3 -m pip install -r requirements.txt
  ```
* Start Jupyter, and open it in your browser: 
  ```
  (rtlsdr_venv)$ jupyter lab
  ```

If you are on Linux, you may have to give yourself `udev` permissions to the
RTL-SDR hardware, and remove the conflicting kernel module.  Try something
like:
```
$ sudo modprobe -r dvb_usb_rtl28xxu
$ sudo wget -O /etc/udev/rules.d/99-rtlsdr.rules https://raw.githubusercontent.com/osmocom/rtl-sdr/refs/heads/master/rtl-sdr.rules
```

Then, open the `exercise-0.ipynb` file, and connect the hardware to your
computer.  Connect the RTL-SDR Dongle to a USB-A port, and attach the dipole
adapter to the RTL-SDR (use your fingers to gently, but firmly, tighten the
"rabbit ears" adapter's SMA cable onto the SMA connector on the Dongle). 
For this workshop, you will use the dipole adapter in a strange
configuration: you will screw in only ONE of the longer two telescoping
antennas, and you will extend it fully.

### Working without RTL-SDR hardware

If you do not have RTL-SDR hardware, you can, instead of capturing AM
signals, play with a synthetic AM signal:
```
import siggen
samples = siggen.example_am_signal()
sdr._Fc = 144.5e6
```

A synthetic (or captured) FM signal is not yet available -- sorry.


## Useful references

You may find the following references useful:

* After you `import sdr_wrap as sdr`, you should `help(sdr)` to see what
  functions are included.
* [NumPy user guide](https://numpy.org/doc/stable/user/index.html)
* [Scipy signal processing user guide](https://docs.scipy.org/doc/scipy/reference/signal.html)
* The corresponding slides for this workshop [are available on my
  site](https://joshuawise.com/resources/40c3-sdr/).

If you get stuck, just raise your hand!  We'll be happy to help!

Thanks for attending.  Feel free to give me a call at any point during 40C3
(DECT 8254), or [get in touch otherwise](https://joshuawise.com/contact). 
I'd love to hear what you thought about the workshop!
