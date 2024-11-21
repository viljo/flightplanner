# qgis_openinventor_impex

## Overview
Impex is a plugin for importing and exporting OpenInventor files to QGIS.

## Development
* Install OSGeo4W, QT Creator, optionally VSCode.
* We are using QT Creator together with the QT Designer supplied by OSGeo4W.
* UI design, using QGIS widgets are done using QT Designer supplied by OSGeo4W
everything else is implemented using Python in Qt Creator.

* When running in VS-code, python should be run through the QGIS installation directory
(Default: "C:\OSGeo4W\apps\Python312\python3.exe")

* Unit testing Python code is poorly supported by QT Creator, as such VS Code is used for this
* Unit testing is done via pytest. If pytest cannot be found when running tests, it needs to be installed in
the QGIS environment.
   1. Check if pytest extension can be found in C:\OSGeo4W\apps\Python312\Lib\site-packages
   2. If not, run batch script (default path"C:\OSGeo4W\OSGeo4W.bat") and install pytest with the command "pip install pytest"
   3. Refresh testing environment in VS-Code

* VS Code for handling git

