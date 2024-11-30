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

## Using the "flight path" plugin in QGIS
* Add your preferred map layer (for example open street map)
* Create a new scratch layer (type: CompoundCurve)
* Activate the plugin (plugins>impex>curve tool)
* Click on a map position and the draw tool will appear

## Development MacOS specifics (using pycharm)
* Install macports, xcode
* Build QGIS from source (tested with 3.40.1-Bratislava):
sudo /opt/local/bin/port port install qgis3
* Clone and softlink repo into QGIS plugin directory:
git clone git@gitlab.com:Viljosson/qgis_openinventor_impex.git ~/git/
ln -s ~/git/qgis_openinventor_impex /Applications/MacPorts/QGIS3.app/Contents/Resources/python/plugins/
* Add and select Pycharm python runtime to project: 
/Applications/MacPorts/Python 3.12/IDLE.app/Contents/MacOS/Python
* Add Pycharm enviroment vars to project:
PYTHONUNBUFFERED=1;PYTHONPATH=/Applications/MacPorts/QGIS3.app/Contents/Resources/python:"~/Library/Application Support/QGIS/QGIS3/profiles/default/python":"~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins":/Applications/MacPorts/QGIS3.app/Contents/Resources/python/plugins:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python312.zip:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/lib-dynload:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages;GDAL_PAM_PROXY_DIR=~/Library/Application Support/QGIS/QGIS3/profiles/default/gdal_pam/;QT3D_RENDERER=opengl

## Software License
   Copyright [2024] [Försvarets Materielverk]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
## Name
qgis flightpaths 
qgis openinventor export

## Description flightpaths
QGIS plugin for creating flightpaths. 
A flightpath consists of N legs that together forms a full flightpath.

## Description openinventor export
QGIS plugin for exporting vectors and text from QGIS to the openinventor format (.iv ASCII)

## Using the "flight path" plugin in QGIS
* Add your preferred map layer (for example open street map)
* Create a new scratch layer (type: CompoundCurve)
* Activate the plugin (plugins>impex>curve tool)
* Click on a map position and the draw tool will appear

## Branch strategy
main: Contains features ready for third party testing
dev: Development team branch - contains not fully verified features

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

## Development MacOS specifics (using pycharm)
* Install macports, xcode
* Build QGIS from source (tested with 3.40.1-Bratislava):
sudo /opt/local/bin/port port install qgis3
* Clone and softlink repo into QGIS plugin directory:
git clone git@gitlab.com:Viljosson/qgis_openinventor_impex.git ~/git/
ln -s ~/git/qgis_openinventor_impex /Applications/MacPorts/QGIS3.app/Contents/Resources/python/plugins/
* Add and select Pycharm python runtime to project: 
/Applications/MacPorts/Python 3.12/IDLE.app/Contents/MacOS/Python
* Add Pycharm enviroment vars to project:
PYTHONUNBUFFERED=1;PYTHONPATH=/Applications/MacPorts/QGIS3.app/Contents/Resources/python:"~/Library/Application Support/QGIS/QGIS3/profiles/default/python":"~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins":/Applications/MacPorts/QGIS3.app/Contents/Resources/python/plugins:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python312.zip:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/lib-dynload:/opt/local/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages;GDAL_PAM_PROXY_DIR=~/Library/Application Support/QGIS/QGIS3/profiles/default/gdal_pam/;QT3D_RENDERER=opengl

## Software License
   Copyright [2024] [Försvarets Materielverk]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.

