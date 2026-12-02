# Shkenca e të dhënave në fizikë

Material për pesë javët mësimore të bllokut përmbyllës në Masterin e Shkencave në Fizikë, Universiteti i Tiranës. Çdo javë ka një notebook me tri seanca dhe tri skripte të pavarura për laboratorin. Java 6 i kushtohet prezantimit të projekteve. Udhëzimi për prezantimin gjendet në notebook-un e javës 5.

Në çdo seancë përdorim **NumPy** për simulimin dhe veprimet me vargje, **pandas** për tabelat e matjeve dhe indekset, **SciPy** për analizën dhe **Matplotlib** për paraqitjen e rezultateve. Të dhënat janë sintetike dhe krijohen gjatë ekzekutimit. Pas instalimit të paketave, ushtrimet funksionojnë pa lidhje interneti.

## Seancat dhe skedarët

| Java | Notebook | Skriptet sipas rendit të seancave |
| --- | --- | --- |
| 1 | [Pasiguria e matjeve dhe inferenca](week_01/01_measurement_uncertainty.ipynb) | 1. [Numërimet e fotoneve](week_01/01_01_photon_counts.py)<br>2. [Intervalet e besimit](week_01/01_02_confidence_intervals.py)<br>3. [Krahasimi i sensorëve](week_01/01_03_compare_measurements.py) |
| 2 | [Përshtatja dhe interpolimi](week_02/02_fitting_and_interpolation.ipynb) | 1. [Kalibrimi me pesha](week_02/02_01_weighted_calibration.py)<br>2. [Shkarkimi RC](week_02/02_02_rc_decay_fit.py)<br>3. [Kalimi i pragut termik](week_02/02_03_interpolation_threshold.py) |
| 3 | [Kampionimi dhe analiza në kohë](week_03/03_sampling_and_time_series.ipynb) | 1. [Kampionimi dhe aliasi](week_03/03_01_sampling_aliasing.py)<br>2. [Rikampionimi](week_03/03_02_resampling.py)<br>3. [Tendenca dhe autokorrelacioni](week_03/03_03_detrending_autocorrelation.py) |
| 4 | [Spektrat dhe analiza kohë–frekuencë](week_04/04_spectral_analysis.ipynb) | 1. [FFT-ja dhe dritaret](week_04/04_01_fft_and_windows.py)<br>2. [Dendësia spektrale e fuqisë](week_04/04_02_power_spectral_density.py)<br>3. [Spektrogrami](week_04/04_03_chirp_spectrogram.py) |
| 5 | [Filtrimi, parashikimi dhe shembulli i projektit](week_05/05_filtering_and_sensor_project.ipynb) | 1. [Filtrat FIR dhe IIR](week_05/05_01_fir_iir_filtering.py)<br>2. [Parashikimi AR(1)](week_05/05_02_ar1_forecast.py)<br>3. [Analiza e regjistrimit të sensorit](week_05/05_03_sensor_analysis_pipeline.py) |

## Instalimi dhe nisja

Përdorni Python 3.10 ose më të ri. Shpaketoni arkivin dhe hapni një terminal në dosjen `Data_Science_in_Physics_SciPy`, ku ndodhet `requirements.txt`. Komandat më poshtë nisin skriptin e parë. Për skriptet e tjera ndryshoni shtegun sipas tabelës.

### Windows, PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\week_01\01_01_photon_counts.py
```

### macOS dhe Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python week_01/01_01_photon_counts.py
```

Skripti shtyp rezultatet në terminal dhe hap një figurë. Për dritaren e figurës nevojitet një mjedis grafik me një sistem paraqitjeje të mbështetur nga Matplotlib, si Tk ose Qt. Në shembullin e parë priten mesatare pranë gjashtë fotoneve dhe zvogëlim i devijimit standard të mesatares kur rritet numri i matjeve. Udhëzimi në krye të secilit skript tregon parametrin që do të ndryshoni në klasë. Pas ndryshimit, ruani skedarin, niseni sërish dhe krahasoni tabelën dhe figurën.

### Notebook-et

Nëse përdorni VS Code ose një instalim Jupyter që e keni tashmë, zgjidhni interpreterin nga `.venv`. Për të instaluar JupyterLab në të njëjtin mjedis, ekzekutoni dy komandat e platformës suaj.

| Platforma | Instalimi | Nisja |
| --- | --- | --- |
| Windows | `.\.venv\Scripts\python.exe -m pip install jupyterlab` | `.\.venv\Scripts\python.exe -m jupyterlab` |
| macOS, Linux | `.venv/bin/python -m pip install jupyterlab` | `.venv/bin/python -m jupyterlab` |

Ekzekutoni qelizat sipas radhës. Çdo seancë ka një shembull me të dhëna, një interpretim dhe një ushtrim. Zgjidhjet gjenden në fund të notebook-ut. Për punën e pavarur përdorni skriptin përkatës, i cili gjeneron të dhënat në vend.

## Kontrollet numerike

| Java | Shembuj të kontrolleve me parametrat fillestarë |
| --- | --- |
| 1 | Devijimi i mesatareve të numërimeve përputhet me $\sqrt{\lambda/m}$ brenda 5%. Statistika e Welch-it u kontrollua nga madhësitë e përmbledhura. |
| 2 | Përshtatja me pesha minimizon $\chi^2$. Për shkarkimin RC u mor $\tau \simeq 0.702\,\mathrm{s}$ kundrejt referencës $0.700\,\mathrm{s}$. Rrënja e interpolimit linear u kontrollua me formulën e segmentit. |
| 3 | Kulmi për $f_s=40\,\mathrm{Hz}$ doli në $9\,\mathrm{Hz}$. Rikampionimi ruan komponentin $8\,\mathrm{Hz}$ dhe zbut aliasin në $16\,\mathrm{Hz}$. |
| 4 | Toni në pikën e rrjetit jep amplitudën e njohur. Integrali diskret i periodogramit përputhet me variancën e sinjalit të qendërzuar. Kreshtat e spektrogramit u krahasuan me frekuencat e simulimit. |
| 5 | U verifikuan vonesa e FIR-it dhe rendi kohor i testimit për AR(1). Pas kontrollit të kohëve, analiza e sensorit dha kulme pranë referencës $12.4\,\mathrm{Hz}$. |

Ekzekutimi u kontrollua në Linux me Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 dhe Matplotlib 3.10.8. Secili nga pesë notebook-et u ekzekutua në një kernel Jupyter të nisur nga e para brenda një procesi të veçantë. U provuan 15 skriptet dhe 20 ndryshimet e parametrave të kërkuara në to.
