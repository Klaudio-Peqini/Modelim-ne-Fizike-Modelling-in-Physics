# Metoda Bootstrap

Prezantim hyrës me 14 sllajde për lëndën **Shkenca e të dhënave në fizikë**, nga Prof. Asoc. Dr. Klaudio Peqini, Departamenti i Fizikës, Universiteti i Tiranës.

## Skedarët

- **Metoda_Bootstrap_14_Sllajde.tex** përmban sllajdet dhe fragmentet e plota të kodit.
- **Metoda_Bootstrap_14_Sllajde.pdf** është prezantimi i përpiluar.
- **bootstrap_demo.py** demonstron intervalet e besimit për tensionin mesatar.
- **bootstrap_cases.py** përmban zbatimet për çifte, seanca, shkarkimin RC, blloqet kohore dhe mbulimin.
- **make_figures.py** rindërton 13 figurat nga të dhënat sintetike të shembujve, me farat e përcaktuara në kod.

## Përpilimi i prezantimit

Hapni terminalin në dosjen e paketës. Figurat e gatshme në dosjen **figures** ngarkohen gjatë përpilimit.

~~~bash
latexmk -pdf -interaction=nonstopmode Metoda_Bootstrap_14_Sllajde.tex
~~~

Me Tectonic mund të përdorni komandën e mëposhtme.

~~~bash
tectonic Metoda_Bootstrap_14_Sllajde.tex
~~~

## Figurat dhe laboratori

Për të rindërtuar grafikat dhe për të provuar shembujt, përdorni Python me NumPy, SciPy, pandas dhe Matplotlib. Fragmentet në sllajdet 6 dhe 7 ekzekutohen me radhë në të njëjtën seancë Python. Shembujt e sllajdeve 9–11 importojnë funksione nga **bootstrap_cases.py**.

~~~bash
python3 -m pip install -r requirements.txt
python3 make_figures.py
python3 bootstrap_demo.py
python3 bootstrap_cases.py rc
~~~

Komandat e plota të laboratorit jepen në sllajdet 12 dhe 13.

## Fotografia e kopertinës

Fotografi ilustruese e një matjeje me multimetër, nga Shixart1985. Në kopertinë shfaqet një prerje e fotografisë. [Fotografia në Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Hands_test_a_small_battery_with_multimeter_probes_at_a_workbench.jpg) · [Licenca CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
