#/bin/bash
if [ $(pwd | awk -F'/' '{print $NF}') == "ci" ];then
    cd ..
fi
pyrcc5 resources.qrc -o resources.py || echo "pyrcc5 failed: Install pyqt5-dev-tools"