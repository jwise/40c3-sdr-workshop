# Base code for Demystifying SDR workshop

## Getting started

To get started with this workshop:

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

Then, open the `exercise-0.ipynb` file, and connect the hardware to your
computer.  Connect the RTL-SDR Dongle to a USB-A port, and attach the dipole
adapter to the RTL-SDR (use your fingers to gently, but firmly, tighten the
"rabbit ears" adapter's SMA cable onto the SMA connector on the Dongle). 
For this workshop, you will use the dipole adapter in a strange
configuration: you will screw in only ONE of the longer two telescoping
antennas, and you will extend it fully.

## Useful references

You may find the following references useful:

* After you `import sdr_wrap as sdr`, you should `help(sdr)` to see what
  functions are included.
* [NumPy user guide](https://numpy.org/doc/stable/user/index.html)
* [Scipy signal processing user guide](https://docs.scipy.org/doc/scipy/reference/signal.html)

If you get stuck, just raise your hand!  We'll be happy to help!
