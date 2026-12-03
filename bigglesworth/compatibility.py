import sys
import pickle
import functools

from Qt import QtCore, QtGui, QtWidgets

#things that Qt.py doesn't import as we need
from PyQt5.QtCore import qCompress, qUncompress, QStandardPaths, QIdentityProxyModel
from PyQt5.QtGui import QIconEngine, QTransform
from PyQt5.QtWidgets import (QStyleOptionFrame, QStyleOptionTab, QStyleOptionTabWidgetFrame, 
    QStyleOptionViewItem)
QtCore.qCompress = qCompress
QtCore.qUncompress = qUncompress
QtCore.QStandardPaths = QStandardPaths
QtCore.QIdentityProxyModel = QIdentityProxyModel

#Qt4 classes that were merged into their base classes in Qt5
QtGui.QIconEngine = QtGui.QIconEngineV2 = QIconEngine
QtGui.QTransform = QtGui.QMatrix = QTransform

QtWidgets.QStyleOptionFrameV2 = QtWidgets.QStyleOptionFrameV3 = QStyleOptionFrame
QtWidgets.QStyleOptionTabV3 = QStyleOptionTab
QtWidgets.QStyleOptionTabWidgetFrameV2 = QStyleOptionTabWidgetFrame
QtWidgets.QStyleOptionViewItemV4 = QStyleOptionViewItem


#Qt4 API that was renamed or removed in Qt5 (the code base was written for PyQt4)

def _alias(cls, oldName, newName):
    #a plain function is required: sip methods assigned to another name are not bound to the instance
    if not hasattr(cls, oldName) and hasattr(cls, newName):
        def method(self, *args, **kwargs):
            return getattr(self, newName)(*args, **kwargs)
        method.__name__ = oldName
        setattr(cls, oldName, method)

_alias(QtWidgets.QHeaderView, 'setResizeMode', 'setSectionResizeMode')
_alias(QtWidgets.QHeaderView, 'resizeMode', 'sectionResizeMode')
_alias(QtWidgets.QHeaderView, 'setClickable', 'setSectionsClickable')
_alias(QtWidgets.QHeaderView, 'isClickable', 'sectionsClickable')
_alias(QtWidgets.QHeaderView, 'setMovable', 'setSectionsMovable')
_alias(QtWidgets.QHeaderView, 'isMovable', 'sectionsMovable')
_alias(QtWidgets.QGraphicsItem, 'setAcceptsHoverEvents', 'setAcceptHoverEvents')
_alias(QtWidgets.QStyleOption, 'init', 'initFrom')
_alias(QtWidgets.QGraphicsItem, 'acceptsHoverEvents', 'acceptHoverEvents')

if not hasattr(QtWidgets.QLayout, 'setMargin'):
    def _setMargin(self, margin):
        self.setContentsMargins(margin, margin, margin, margin)
    QtWidgets.QLayout.setMargin = _setMargin

if not hasattr(QtGui.QWheelEvent, 'delta'):
    def _wheelDelta(self):
        delta = self.angleDelta()
        return delta.y() if abs(delta.y()) >= abs(delta.x()) else delta.x()
    QtGui.QWheelEvent.delta = _wheelDelta

if not hasattr(QtGui.QWheelEvent, 'orientation'):
    def _wheelOrientation(self):
        delta = self.angleDelta()
        return QtCore.Qt.Vertical if abs(delta.y()) >= abs(delta.x()) else QtCore.Qt.Horizontal
    QtGui.QWheelEvent.orientation = _wheelOrientation

def legacyWheelEvent(pos, globalPos, delta, buttons, modifiers, orientation=QtCore.Qt.Vertical):
    #replacement for the Qt4 QWheelEvent(pos, globalPos, delta, buttons, modifiers, orient) constructor
    angle = QtCore.QPoint(0, delta) if orientation == QtCore.Qt.Vertical else QtCore.QPoint(delta, 0)
    return QtGui.QWheelEvent(QtCore.QPointF(pos), QtCore.QPointF(globalPos), QtCore.QPoint(), angle, 
        buttons, modifiers, QtCore.Qt.NoScrollPhase, False)

#Qt5 QGraphicsScene.itemAt() requires the device transform (it was optional in Qt4)
_sceneItemAt = QtWidgets.QGraphicsScene.itemAt
def _itemAt(self, *args):
    if len(args) == 1 or (len(args) == 2 and not isinstance(args[1], QTransform)):
        args = args + (QTransform(), )
    return _sceneItemAt(self, *args)
QtWidgets.QGraphicsScene.itemAt = _itemAt

#QDesktopServices.storageLocation() was replaced by QStandardPaths.writableLocation()
_storageLocations = {
    'DesktopLocation': QStandardPaths.DesktopLocation, 
    'DocumentsLocation': QStandardPaths.DocumentsLocation, 
    'FontsLocation': QStandardPaths.FontsLocation, 
    'ApplicationsLocation': QStandardPaths.ApplicationsLocation, 
    'MusicLocation': QStandardPaths.MusicLocation, 
    'MoviesLocation': QStandardPaths.MoviesLocation, 
    'PicturesLocation': QStandardPaths.PicturesLocation, 
    'TempLocation': QStandardPaths.TempLocation, 
    'HomeLocation': QStandardPaths.HomeLocation, 
    'DataLocation': QStandardPaths.AppLocalDataLocation, 
    'CacheLocation': QStandardPaths.CacheLocation, 
    }
for _name, _location in _storageLocations.items():
    setattr(QtGui.QDesktopServices, _name, _location)

def _storageLocation(location):
    return QStandardPaths.writableLocation(location)
QtGui.QDesktopServices.storageLocation = staticmethod(_storageLocation)
QtGui.QDesktopServices.displayName = staticmethod(lambda location: QStandardPaths.displayName(location))

#PyQt5 file dialogs return a (path(s), selectedFilter) tuple, PyQt4 (API v2) only returned the path(s)
def _wrapFileDialog(name):
    original = getattr(QtWidgets.QFileDialog, name)
    def wrapper(*args, **kwargs):
        return original(*args, **kwargs)[0]
    setattr(QtWidgets.QFileDialog, name, staticmethod(wrapper))
for _name in ('getOpenFileName', 'getOpenFileNames', 'getSaveFileName'):
    _wrapFileDialog(_name)

#PyQt4 on Python 2 (and PyQt5 up to Python 3.9) silently truncated floats passed where Qt
#expects an int; since Python 3.10 that raises a TypeError. The original code relies on that
#a lot (e.g. "QRect.adjusted(x * .5, ...)", "setFixedHeight(height * 1.5)"), so the following
#methods retry the call with truncated values if the call fails and float arguments were given.
#Calls that are valid as they are (e.g. the QRectF/qreal overloads) are not affected.
def _isFloat(value):
    return isinstance(value, float)

def _floatTolerant(cls, name, static=False):
    #sip adds methods to the class dictionary lazily, getattr() ensures that they exist
    original = getattr(cls, name, None)
    if original is None:
        return
    def wrapper(*args, **kwargs):
        try:
            return original(*args, **kwargs)
        except TypeError:
            if not any(map(_isFloat, args)) and not any(map(_isFloat, kwargs.values())):
                raise
            return original(*[int(a) if _isFloat(a) else a for a in args], 
                **{k:(int(v) if _isFloat(v) else v) for k, v in kwargs.items()})
    wrapper.__name__ = name
    wrapper.__doc__ = getattr(original, '__doc__', None)
    wrapper._floatTolerant = True
    setattr(cls, name, staticmethod(wrapper) if static else wrapper)

_floatTolerantMethods = (
    (QtCore.QRect, ('adjust', 'adjusted', 'translate', 'translated', 'setRect', 'setCoords', 
        'setX', 'setY', 'setWidth', 'setHeight', 'setLeft', 'setRight', 'setTop', 'setBottom', 
        'moveTo', 'moveLeft', 'moveRight', 'moveTop', 'moveBottom', 'marginsAdded', 'marginsRemoved')), 
    (QtCore.QPoint, ('setX', 'setY')), 
    (QtCore.QSize, ('setWidth', 'setHeight', 'scale', 'scaled')), 
    (QtCore.QLine, ('setLine', 'translate', 'translated')), 
    (QtCore.QTimer, ('setInterval', 'start')), 
    (QtGui.QColor, ('setAlpha', 'setRed', 'setGreen', 'setBlue', 'setRgb', 'setHsv', 'setHsl', 
        'setCmyk', 'lighter', 'darker', 'light', 'dark')), 
    (QtGui.QFont, ('setPointSize', 'setPixelSize', 'setWeight', 'setStretch')), 
    (QtGui.QPen, ('setWidth', )), 
    (QtGui.QPixmap, ('scaled', 'scaledToWidth', 'scaledToHeight', 'copy')), 
    (QtGui.QImage, ('scaled', 'scaledToWidth', 'scaledToHeight', 'copy', 'pixel', 'setPixel', 'pixelColor')), 
    (QtGui.QPainter, ('drawText', 'drawPixmap', 'drawImage', 'drawRect', 'drawEllipse', 'drawLine', 
        'fillRect', 'drawRoundedRect', 'drawRoundRect', 'drawArc', 'drawPie', 'drawChord', 'drawPoint', 
        'drawTiledPixmap', 'eraseRect', 'setClipRect', 'setViewport', 'setWindow', 'setBrushOrigin')), 
    (QtGui.QFontMetrics, ('boundingRect', 'elidedText', 'size')), 
    (QtGui.QRegion, ('translate', 'translated')), 
    (QtWidgets.QWidget, ('resize', 'move', 'setGeometry', 'setFixedSize', 'setFixedWidth', 'setFixedHeight', 
        'setMinimumSize', 'setMinimumWidth', 'setMinimumHeight', 'setMaximumSize', 'setMaximumWidth', 
        'setMaximumHeight', 'setContentsMargins', 'scroll', 'update', 'repaint', 'setBaseSize', 'setSizeIncrement')), 
    (QtWidgets.QLayout, ('setSpacing', 'setContentsMargins')), 
    (QtWidgets.QBoxLayout, ('addSpacing', 'insertSpacing', 'addStretch', 'insertStretch', 'setStretch', 
        'addStrut')), 
    (QtWidgets.QGridLayout, ('setRowStretch', 'setColumnStretch', 'setRowMinimumHeight', 
        'setColumnMinimumWidth', 'setHorizontalSpacing', 'setVerticalSpacing')), 
    (QtWidgets.QHeaderView, ('setDefaultSectionSize', 'setMinimumSectionSize', 'setMaximumSectionSize', 
        'resizeSection')), 
    (QtWidgets.QTableView, ('setColumnWidth', 'setRowHeight')), 
    (QtWidgets.QTreeView, ('setColumnWidth', 'setIndentation')), 
    (QtWidgets.QAbstractSlider, ('setValue', 'setRange', 'setMinimum', 'setMaximum', 'setSingleStep', 
        'setPageStep', 'setSliderPosition')), 
    (QtWidgets.QSpinBox, ('setValue', 'setRange', 'setMinimum', 'setMaximum', 'setSingleStep')), 
    (QtWidgets.QProgressBar, ('setValue', 'setRange', 'setMinimum', 'setMaximum')), 
    (QtWidgets.QProgressDialog, ('setValue', 'setRange', 'setMinimum', 'setMaximum')), 
    (QtWidgets.QFrame, ('setLineWidth', 'setMidLineWidth')), 
    (QtWidgets.QAbstractItemView, ('setIconSize', )), 
    (QtWidgets.QLabel, ('setIndent', 'setMargin')), 
    (QtWidgets.QTextEdit, ('setTabStopWidth', )), 
    (QtWidgets.QPlainTextEdit, ('setTabStopWidth', )), 
    )

for _cls, _methods in _floatTolerantMethods:
    for _method in _methods:
        _floatTolerant(_cls, _method)
_floatTolerant(QtCore.QTimer, 'singleShot', static=True)

#Generic pass: every other non virtual method of the Qt classes that has an int argument
#(according to the signatures in its docstring) gets the same treatment.
import re as _re
_intArgRe = _re.compile(r'[(,]\s*(?:\w+\s*:\s*)?int\b')
_skipNames = set('''
    data setData headerData setHeaderData flags index parent sibling rowCount columnCount hasChildren
    insertRows removeRows insertColumns removeColumns moveRows moveColumns canFetchMore fetchMore sort
    mimeData dropMimeData canDropMimeData supportedDropActions supportedDragActions roleNames match span
    buddy itemData setItemData mapFromSource mapToSource mapSelectionFromSource mapSelectionToSource
    filterAcceptsRow filterAcceptsColumn lessThan createIndex
    sizeHintForRow sizeHintForColumn heightForWidth hasHeightForWidth minimumHeightForWidth metric
    pixelMetric styleHint standardIcon standardPixmap layoutSpacing combinedLayoutSpacing
    itemAt takeAt count expandingDirections setGeometry geometry invalidate indexOf
    setModelData setEditorData createEditor updateEditorGeometry editorEvent helpEvent
    moveCursor visualRect indexAt scrollTo horizontalOffset verticalOffset isIndexHidden setSelection
    visualRegionForSelection rowsInserted rowsAboutToBeRemoved dataChanged keyboardSearch
    selectionCommand startDrag viewOptions sectionSizeFromContents paintSection
    validate fixup stepBy stepEnabled textFromValue valueFromText
    itemChange sceneEvent type shape contains collidesWithItem collidesWithPath isObscuredBy
    focusNextPrevChild inputMethodQuery nativeEvent initPainter sharedPainter redirected setVisible
    paint paintEngine devType highlightBlock timerEvent childEvent customEvent connectNotify
    disconnectNotify event eventFilter readData writeData readLineData seek pos size atEnd
    bytesAvailable bytesToWrite canReadLine waitForReadyRead waitForBytesWritten open close isSequential
    actualSize addFile addPixmap clone read write keys
    '''.split())
_skipClasses = ('QStyle', 'QAbstractItemModel', 'QAbstractItemDelegate', 'QLayoutItem', 'QValidator', 
    'QSyntaxHighlighter', 'QIconEngine', 'QPaintEngine', 'QIODevice', 'QAbstractNativeEventFilter', 
    'QGraphicsEffect', 'QGraphicsLayoutItem', 'QAccessibleInterface', 'QAbstractTextDocumentLayout')

def _makeFloatTolerantAll():
    import PyQt5
    from PyQt5 import QtCore as _c, QtGui as _g, QtWidgets as _w
    modules = [_c, _g, _w]
    for extra in ('QtPrintSupport', 'QtSql', 'QtMultimedia', 'QtSvg', 'QtHelp'):
        try:
            modules.append(__import__('PyQt5.' + extra, fromlist=[extra]))
        except Exception:
            pass
    skipBases = tuple(getattr(m, n) for m in modules for n in _skipClasses if hasattr(m, n))
    count = 0
    for module in modules:
        for clsName in dir(module):
            cls = getattr(module, clsName, None)
            if not isinstance(cls, type) or not clsName.startswith('Q') or issubclass(cls, skipBases):
                continue
            try:
                names = dir(cls)
            except Exception:
                continue
            for name in names:
                if name.startswith('_') or name in _skipNames or name.endswith('Event') or \
                    name not in cls.__dict__:
                        continue
                try:
                    attr = getattr(cls, name)
                    if isinstance(attr, type) or not callable(attr) or getattr(attr, '_floatTolerant', False):
                        continue
                    doc = getattr(attr, '__doc__', None) or ''
                    if '[signal]' in doc or type(attr).__name__ in ('pyqtSignal', 'pyqtBoundSignal'):
                        continue
                    signatures = [l for l in doc.split('\n') if l.startswith(name + '(')]
                    if not signatures or not any(_intArgRe.search(sig) for sig in signatures):
                        continue
                    static = not all(sig.startswith(name + '(self') for sig in signatures)
                    if static and any(sig.startswith(name + '(self') for sig in signatures):
                        #mixed static/instance overloads: leave alone
                        continue
                    _floatTolerant(cls, name, static=static)
                    count += 1
                except Exception:
                    pass
    return count

#Constructors: the classes are replaced (in the Qt.py modules used by the program) by subclasses
#that retry with truncated values; isinstance() and issubclass() still work with instances
#created by Qt itself.
_patchedClasses = {}

def _floatTolerantClass(module, name):
    base = getattr(module, name)
    baseMeta = type(base)

    class Meta(baseMeta):
        def __setattr__(cls, attr, value):
            #monkey patching (e.g. QColor.adjusted) must apply to the original class, so that
            #objects created by Qt get it too
            if cls is patched:
                setattr(base, attr, value)
            else:
                baseMeta.__setattr__(cls, attr, value)

        def __instancecheck__(cls, obj):
            if cls is patched:
                return isinstance(obj, base)
            return baseMeta.__instancecheck__(cls, obj)

        def __subclasscheck__(cls, sub):
            if cls is patched:
                return issubclass(sub, base)
            return baseMeta.__subclasscheck__(cls, sub)

    def __init__(self, *args, **kwargs):
        try:
            base.__init__(self, *args, **kwargs)
        except TypeError:
            if not any(map(_isFloat, args)) and not any(map(_isFloat, kwargs.values())):
                raise
            base.__init__(self, *[int(a) if _isFloat(a) else a for a in args], 
                **{k:(int(v) if _isFloat(v) else v) for k, v in kwargs.items()})

    patched = Meta(name, (base, ), {'__init__': __init__, '__module__': base.__module__, 
        '__qualname__': name, '__doc__': base.__doc__})
    setattr(module, name, patched)
    _patchedClasses[patched] = base

for _module, _names in ((QtCore, ('QPoint', 'QRect', 'QSize', 'QLine', 'QMargins')), 
    (QtGui, ('QColor', 'QPixmap', 'QImage', 'QFont', 'QRegion', 'QPolygon')), 
    (QtWidgets, ('QSpacerItem', ))):
        for _name in _names:
            try:
                _floatTolerantClass(_module, _name)
            except Exception as _e:
                print('Float tolerant {} not available: {}'.format(_name, _e))

#Signals, slots and properties must be declared with the original Qt classes, otherwise PyQt
#treats the replacement classes as generic Python objects (PyQt_PyObject).

def _unpatchTypes(value):
    if isinstance(value, type):
        return _patchedClasses.get(value, value)
    if isinstance(value, list):
        return [_unpatchTypes(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_unpatchTypes(v) for v in value)
    return value

def _typeMapping(original):
    def wrapper(*args, **kwargs):
        return original(*_unpatchTypes(args), **{k:_unpatchTypes(v) for k, v in kwargs.items()})
    wrapper.__name__ = getattr(original, '__name__', 'wrapper')
    wrapper.__doc__ = getattr(original, '__doc__', None)
    return wrapper

if _patchedClasses:
    from PyQt5.QtCore import pyqtSignal as _pyqtSignal, pyqtSlot as _pyqtSlot, pyqtProperty as _pyqtProperty
    QtCore.pyqtSignal = QtCore.Signal = _typeMapping(_pyqtSignal)
    QtCore.pyqtSlot = QtCore.Slot = _typeMapping(_pyqtSlot)
    QtCore.pyqtProperty = QtCore.Property = _typeMapping(_pyqtProperty)

#Qt4 QApplication.keyboardInputLocale() is QGuiApplication.inputMethod().locale() in Qt5
if not hasattr(QtWidgets.QApplication, 'keyboardInputLocale'):
    QtWidgets.QApplication.keyboardInputLocale = staticmethod(
        lambda: QtWidgets.QApplication.inputMethod().locale())

try:
    _floatTolerantCount = _makeFloatTolerantAll()
except Exception as _e:
    print('Float tolerance setup failed: {}'.format(_e))
_floatTolerant(QtCore.QThread, 'msleep', static=True)
_floatTolerant(QtCore.QThread, 'usleep', static=True)


#All binary data (wavetable presets and files, database blobs, themes, drag and drop) was written
#by Qt4, whose QVariant serialization differs from Qt5's (e.g. the user type id for Python objects,
#PyQt_PyObject, was 127 and is 1024 in Qt5). Using the Qt 4.8 format for all streams keeps old
#and new data readable by both.
_QDataStream = QtCore.QDataStream

class QDataStream(_QDataStream):
    def __init__(self, *args):
        _QDataStream.__init__(self, *args)
        self.setVersion(_QDataStream.Qt_4_8)

QtCore.QDataStream = QDataStream

#Qt5 QProgressDialog shows itself automatically "minimumDuration" ms after its creation, even if
#nothing has been started yet (Qt4 waited for the first setValue()): dialogs created in advance
#(e.g. the Multi dumper) would appear by themselves at startup. reset() stops that timer.
_QProgressDialog = QtWidgets.QProgressDialog

class QProgressDialog(_QProgressDialog):
    def __init__(self, *args, **kwargs):
        _QProgressDialog.__init__(self, *args, **kwargs)
        self.reset()

QtWidgets.QProgressDialog = QProgressDialog

#Data saved by the Python 2 version (wavetable presets, .bwt files, old libraries) contains
#Python 2 pickles (stored by PyQt as PyQt_PyObject); numpy scalars and byte strings in them
#can only be read with the 'latin1' encoding. PyQt5 uses pickle.loads for that.
_pickleLoads = pickle.loads
def _compatPickleLoads(data, *args, **kwargs):
    try:
        return _pickleLoads(data, *args, **kwargs)
    except UnicodeDecodeError:
        if 'encoding' in kwargs:
            raise
        kwargs['encoding'] = 'latin1'
        return _pickleLoads(data, *args, **kwargs)
pickle.loads = _compatPickleLoads

#In Python 3 PyQt5 value types are unhashable (PyQt4 on Python 2 used the object id);
#some parts of the code use them as dictionary keys or set members.
def _setHash(cls, func):
    try:
        hash(cls())
    except TypeError:
        try:
            cls.__hash__ = func
        except Exception:
            pass

_setHash(QtCore.QSize, lambda self: hash(('QSize', self.width(), self.height())))
_setHash(QtCore.QSizeF, lambda self: hash(('QSizeF', self.width(), self.height())))
_setHash(QtCore.QPoint, lambda self: hash(('QPoint', self.x(), self.y())))
_setHash(QtCore.QPointF, lambda self: hash(('QPointF', self.x(), self.y())))
_setHash(QtCore.QRect, lambda self: hash(('QRect', self.x(), self.y(), self.width(), self.height())))
_setHash(QtCore.QRectF, lambda self: hash(('QRectF', self.x(), self.y(), self.width(), self.height())))
_setHash(QtCore.QLineF, lambda self: hash(('QLineF', self.x1(), self.y1(), self.x2(), self.y2())))
_setHash(QtGui.QColor, lambda self: hash(('QColor', self.rgba())))

#Any other unhashable Qt class (e.g. QStandardItem, QTreeWidgetItem) is hashed by identity,
#as PyQt4 did on Python 2: the code uses them as dictionary keys and set members.
def _identityHashAll():
    from PyQt5 import QtCore as _c, QtGui as _g, QtWidgets as _w
    modules = [_c, _g, _w]
    for extra in ('QtPrintSupport', 'QtSql', 'QtMultimedia', 'QtHelp'):
        try:
            modules.append(__import__('PyQt5.' + extra, fromlist=[extra]))
        except Exception:
            pass
    for module in modules:
        for name in dir(module):
            cls = getattr(module, name, None)
            if not isinstance(cls, type) or not name.startswith('Q'):
                continue
            try:
                if cls.__hash__ is None:
                    cls.__hash__ = object.__hash__
            except Exception:
                pass
try:
    _identityHashAll()
except Exception as _e:
    print('Identity hash setup failed: {}'.format(_e))

class CustomStyle(QtWidgets.QCommonStyle):
    iconSizeSmall = (
        QtWidgets.QStyle.PM_ToolBarIconSize, 
        QtWidgets.QStyle.PM_SmallIconSize, 
        QtWidgets.QStyle.PM_IconViewIconSize, 
        QtWidgets.QStyle.PM_ListViewIconSize, 
        QtWidgets.QStyle.PM_TabBarIconSize, 
        QtWidgets.QStyle.PM_ButtonIconSize, 
        )
    iconSizeNormal = (
        QtWidgets.QStyle.PM_LargeIconSize, 
        )
    iconSizeBig = (
        QtWidgets.QStyle.PM_MessageBoxIconSize, 
        )
    iconSizeDefs = iconSizeSmall, iconSizeNormal, iconSizeBig

    def __init__(self, main):
        QtWidgets.QCommonStyle.__init__(self)
        self.main = main
        self.baseStyle = QtWidgets.QStyleFactory.create(self.main.style().objectName())
        for method in ('drawControl', 'drawComplexControl', 'drawPrimitive', 
            'drawItemPixmap', 'itemPixmapRect', 'generatedIconPixmap', 
            'hitTestComplexControl', 'subElementRect', 'subControlRect', 
            'drawItemText', 'itemTextRect', 
            'styleHint', 'sizeFromContents', 
            'polish', 'unpolish'):
                setattr(self, method, functools.partial(getattr(self.baseStyle, method)))

        smallSize = int(self.main.fontMetrics().height() * 1.333)
        normalSize = smallSize * 2
        bigSize = smallSize * 3
        sizes = smallSize, normalSize, bigSize
        self.iconSizes = {}
        for types, size in zip(self.iconSizeDefs, sizes):
            for sizeType in types:
                self.iconSizes[sizeType] = smallSize

    def pixelMetric(self, metric, option, widget=None):
        try:
            return self.iconSizes[metric]
        except:
            return self.baseStyle.pixelMetric(metric, option, widget)


#custom virtual utilities
def colorAdjusted(color, **kwargs):
    if not kwargs:
        raise ValueError('Color arguments expected')
    newColor = QtGui.QColor(color)
    if set(('r', 'g', 'b')) & set(kwargs):
        r = kwargs.get('b', color.red())
        if isinstance(r, float):
            r *= 255
        g = kwargs.get('g', color.green())
        if isinstance(g, float):
            g *= 255
        b = kwargs.get('b', color.blue())
        if isinstance(b, float):
            b *= 255
        newColor.setRgb(r, g, b)
    elif set(('c', 'm', 'y', 'k')) & set(kwargs):
        c = kwargs.get('c', color.cyan())
        if isinstance(c, float):
            c *= 255
        m = kwargs.get('m', color.magenta())
        if isinstance(m, float):
            m *= 255
        y = kwargs.get('y', color.yellow())
        if isinstance(y, float):
            y *= 255
        k = kwargs.get('k', color.black())
        if isinstance(k, float):
            k *= 255
        newColor.setCmyk(c, m, y, k)
    a = kwargs.get('a', color.alpha())
    if isinstance(a, float):
        a *= 255
    newColor.setAlpha(a)
    return newColor

QtGui.QColor.adjusted = colorAdjusted


def topMostDumpDialog(instance):
    if instance._isDumpDialog:
        return instance
    if instance.parent() and isinstance(instance.parent(), QtWidgets.QDialog):
            return instance.parent().topMostDumpDialog()
    return instance

def topMostDialog(instance):
    if not instance.parent():
        return instance
    if isinstance(instance.parent(), QtWidgets.QDialog):
        return instance.parent().topMostDialog()
    return instance

QtWidgets.QDialog._isDumpDialog = False
QtWidgets.QDialog.topMostDumpDialog = topMostDumpDialog


if 'linux' in sys.platform:

    def addSection(self, text=''):
        action = self.addSeparator()
        action.setText(text)
        return action

    def insertSection(self, before, text=''):
        action = self.insertSeparator(before)
        action.setText(text)
        return action

else:

    #workarounds for menu separators with labels on Windows and Mac
    class MenuSection(QtWidgets.QWidgetAction):
        def __init__(self, parent, text=''):
            QtWidgets.QWidgetAction.__init__(self, parent)
            self.label = QtWidgets.QLabel(text)
            self.label.setAlignment(QtCore.Qt.AlignCenter)
            self.label.setSizePolicy(QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Maximum))
#            self.label.setMaximumHeight(self.label.frameWidth())
            self.label.setFrameStyle(QtWidgets.QFrame.StyledPanel|QtWidgets.QFrame.Sunken)
            if sys.platform == 'darwin':
                self.label.setContentsMargins(4, 2, 4, 2)
                if self.parent():
                    self.parent().aboutToShow.connect(self.setMenuFont)
            self.setDefaultWidget(self.label)
            self.setText = self.label.setText

        def setVisible(self, visible):
            #in native (macOS) menu bars the label is not embedded in any menu, and showing it
            #would open it as a separate window while the menu is open, crashing Cocoa
            #(NSGenericException in -[NSCarbonMenuImpl _destroyMenuRefIfNotCheckedOut])
            if not self.label.isWindow() or not visible:
                self.label.setVisible(visible)
            QtWidgets.QWidgetAction.setVisible(self, visible)

        def setMenuFont(self):
            #menu item font sizes have to be forced to float (at least for osx 10.5)
            #also, they seem to be slightly bigger than they claim...
            menu = self.parent()
            menu.aboutToShow.disconnect(self.setMenuFont)
            for action in menu.actions():
                if not isinstance(action, QtWidgets.QWidgetAction):
                    if action.isSeparator():
                        continue
                    itemFont = action.font()
                    itemFont.setPointSizeF(itemFont.pointSizeF() + 1)
                    self.label.setFont(itemFont)
                    break

    if sys.platform == 'win32':

        def addSection(self, text=''):
            action = MenuSection(self, text)
            QtWidgets.QMenu.addAction(self, action)
            return action

        def insertSection(self, before, text=''):
            action = MenuSection(self, text)
            QtWidgets.QMenu.insertAction(self, before, action)
            return action

    else:

        class MacMenuSectionLabel(QtWidgets.QLabel):
            done = False
            def __init__(self, parentMenu, text=''):
                QtWidgets.QLabel.__init__(self, text)
                self.parentMenu = parentMenu
                self.setAlignment(QtCore.Qt.AlignCenter)
                self.vMargin = self.fontMetrics().descent()

            def setText(self, text):
                QtWidgets.QLabel.setText(self, text)
                if self.done:
                    self.compute()

            def showEvent(self, event):
                if not self.done:
                    self.done = True
                    parent = self.parent()
                    layout = QtWidgets.QHBoxLayout()
                    parent.setLayout(layout)
                    layout.addWidget(self)
                    left, top, right, bottom = layout.getContentsMargins()
                    self.margins = left + right
                    layout.setContentsMargins(0, 0, 0, 0)
                    parent.setContentsMargins(0, 0, 0, 0)
#                    self.setContentsMargins(left, 0, right, 0)
                    self.setContentsMargins(0, 0, 0, 0)
                    parent.installEventFilter(self)
                    parent.setSizePolicy(QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred))
                    self.setSizePolicy(QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred))
                    parent.setStyleSheet('''
                    MacMenuSectionLabel {{
                        border: 1px solid lightgray;
                        border-style: inset;
                        margin: 2px;
                        padding-left: {l}px;
                        padding-right: {r}px;
                        padding-top: {v}px;
                        padding-bottom: {v}px;
                    }}
                    '''.format(l=left - 1, r=right - 1, v=self.vMargin))

            def compute(self):
                option = QtWidgets.QStyleOptionMenuItem()
                maxWidth = 0
                minHeight = 0
                baseSize = QtCore.QSize(0, 0)
                for action in self.parentMenu.actions():
                    if isinstance(action, QtWidgets.QWidgetAction):
                        widget = action.defaultWidget()
                        if widget != self and isinstance(widget, MacMenuSectionLabel):
                            maxWidth = max(maxWidth, widget.fontMetrics().width(widget.text()))
                        continue
                    if action.isSeparator():
                        continue
                    self.parentMenu.initStyleOption(option, action)
                    #font has to be "reset" using pointsize, for unknown reasons
                    option.font.setPointSizeF(option.font.pointSizeF())
                    contents = self.parentMenu.style().sizeFromContents(QtWidgets.QStyle.CT_MenuItem, option, baseSize)
                    maxWidth = max(maxWidth, contents.width(), QtGui.QFontMetrics(option.font).width(option.text) + self.margins)
                    if minHeight:
                        minHeight = min(minHeight, contents.height())
                    else:
                        minHeight = contents.height()
                minHeight += self.vMargin * 2

                self.setFont(option.font)
                fontMetrics = self.fontMetrics()
                minWidth = max((maxWidth + self.margins), fontMetrics.width(self.text()) + self.margins)
                self.setMinimumWidth(minWidth)
                self.parent().setMinimumWidth(minWidth)
                l, t, r, b = self.getContentsMargins()
                
                self.setContentsMargins(l, fontMetrics.descent(), r, fontMetrics.descent())
                self.parent().setMinimumHeight(minHeight)

            def eventFilter(self, source, event):
                if event.type() == QtCore.QEvent.Paint and self.isVisible():
                    self.parentPaintEvent(event)
                    return True
                return QtWidgets.QLabel.eventFilter(self, source, event)

            def parentPaintEvent(self, event):
                self.compute()
                qp = QtGui.QPainter(self.parent())
                qp.setPen(QtCore.Qt.NoPen)
                qp.setBrush(QtGui.QColor(255, 255, 255, 245))
                qp.drawRect(self.parent().rect())


        class MacMenuBarSection(QtWidgets.QWidgetAction):
            def __init__(self, parent, text=''):
                QtWidgets.QWidgetAction.__init__(self, parent)
                self.label = MacMenuSectionLabel(parent, text)
                self.setDefaultWidget(self.label)
                self.setText = self.label.setText

            def setVisible(self, visible):
                #Qt5 embeds the label in a native container (QMacNativeWidget) only when the menu
                #is shown: showing that container (or the label) explicitly, usually from an
                #aboutToShow slot, makes it a separate key window while the native menu is open,
                #which crashes Cocoa. Hiding the action is enough to hide the native item.
                QtWidgets.QWidgetAction.setVisible(self, visible)
                maxHeight = 1 if not visible else 16777215
                self.label.setMinimumHeight(0)
                self.label.setMaximumHeight(maxHeight)
                parent = self.label.parent()
                if parent is not None:
                    parent.setMinimumHeight(0)
                    parent.setMaximumHeight(maxHeight)

        #QWidgetAction in a QMenuBar don't draw the backgrounds, this hack
        #ensures that the QMacNativeWidget (which is created as a parent of the 
        #defaultWidget) is correctly layed out and stylized.
        def addSection(self, text=''):
            parent = self.parent()
            while isinstance(parent, QtWidgets.QMenu):
                parent = parent.parent()
            if isinstance(parent, QtWidgets.QMenuBar):
                action = MacMenuBarSection(self, text)
            else:
                action = MenuSection(self, text)
            self.addAction(action)
            return action

        def insertSection(self, before, text=''):
            parent = self.parent()
            while isinstance(parent, QtWidgets.QMenu):
                parent = parent.parent()
            if isinstance(parent, QtWidgets.QMenuBar):
                action = MacMenuBarSection(self, text)
            else:
                action = MenuSection(self, text)
            self.insertAction(before, action)
            return action

        #workaround for QIcon.fromTheme not properly working on OSX with cx_freeze
        QtGui.QIcon._fromTheme = QtGui.QIcon.fromTheme
        sizes = (128, 64, 32, 24, 22, 16, 8)
        iconCache = {}
        iconDir = QtCore.QDir(':/icons/{}/'.format(QtGui.QIcon.themeName()))

        @staticmethod
        def fromTheme(name, fallback=None):
            if fallback:
                icon = QtGui.QIcon._fromTheme(name, fallback)
                if not icon.isNull():
                    return icon
            icon = iconCache.get(name)
            if icon:
                return icon
            icon = QtGui.QIcon._fromTheme('')
    #            if icon.isNull():
            for size in sizes:
                path = '{s}x{s}/{n}.svg'.format(s=size, n=name)
                if iconDir.exists(path):
                    icon.addFile(iconDir.filePath(path), QtCore.QSize(size, size))
            iconCache[name] = icon
            return icon

        QtGui.QIcon.fromTheme = fromTheme


QtWidgets.QMenu.addSection = addSection
QtWidgets.QMenu.insertSection = insertSection

