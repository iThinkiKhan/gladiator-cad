import sys
from pathlib import Path
from PySide2 import QtCore,QtGui,QtSvg,QtWidgets
app=QtWidgets.QApplication([])
out=Path(__file__).resolve().parents[1]
svg=next((out/'schematic-svg').glob('*.svg'))
r=QtSvg.QSvgRenderer(str(svg))
image=QtGui.QImage(2800,1980,QtGui.QImage.Format_ARGB32);image.fill(QtCore.Qt.white)
p=QtGui.QPainter(image);r.render(p);p.end();image.save(str(out/'Gladiator_Schematic.png'))
