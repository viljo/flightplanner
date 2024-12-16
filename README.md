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
<<<<<<< HEAD
## Name
QGIS plugin for flightpaths and openinventor fileformat

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges


## Visuals


## Installation
1.	Ladda ner QGIS på Download · QGIS Web Site. Vi har kört på OSGeo4W Network Installer. Tror inte vi gjorde några speciella val av något eller så, utan körde bara på standard.

2.	Dra hem repot qgis_openinventor_impex från gitlab under sökvägen [Sökväg från disk till appdata]/QGIS/QGIS3/profiles/default/python/plugins. Pluginet ska då laddas in automatiskt in då man startar Qgis. Har länkat till branchen dev som bör funka utan några större buggar 😊

## Usage


## Support


## Roadmap


## Contributing


## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
Copyright (c) <2024> <copyright Försvarets Matrielverk>

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE

## Project status

=======
>>>>>>> 9e375cf7c6a03ecf93868548e5a6ddef050e53fd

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

