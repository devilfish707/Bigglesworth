import os, sys
from queue import Queue

from Qt import QtCore

from bigglesworth.const import LogDebug, LogCritical

#The original implementation used the SQLite C API through ctypes (looking for a libsqlite3
#next to the frozen executable on macOS); the sqlite3 module provides the same online backup API.
import sqlite3
import pathlib

class BackUp(QtCore.QObject):
    backupStarted = QtCore.pyqtSignal()
    backupStatusChanged = QtCore.pyqtSignal(int)
    backupFinished = QtCore.pyqtSignal()
    backupError = QtCore.pyqtSignal(str)

    def __init__(self, parent):
        QtCore.QObject.__init__(self)
        self.main = parent
        self.basePath = self.bkpPath = None
        self.queue = Queue()
        self.success = True

    def setPath(self, path):
        self.basePath = path
        self.bkpPath = self.basePath + '.bkp'

    def queueBackup(self):
        self.backupStarted.emit()
#        print('metto in coda')
        self.queue.put(True)

    def run(self):
        while True:
            res = self.queue.get()
            if res:
                self.doBackup()
            else:
                print('esco!')
                break

    def doBackup(self):
        self.main.logger.append(LogDebug, 'Starting backup')
        try:
            source = sqlite3.connect(pathlib.Path(self.basePath).absolute().as_uri() + '?mode=ro', uri=True)
        except Exception as e:
            self.main.logger.append(LogCritical, 'Error opening database for backup', e)
            self.success = False
            self.backupError.emit('Error opening the database for backup')
            return
        try:
            dest = sqlite3.connect(self.bkpPath)
        except Exception as e:
            source.close()
            self.main.logger.append(LogCritical, 'Error opening or creating backup database', e)
            self.success = False
            self.backupError.emit('Error opening or creating the backup database')
            return

        self.backupStarted.emit()
        self.backupStatusChanged.emit(0)

        def progress(status, remaining, total):
            if total:
                self.backupStatusChanged.emit(int((total - remaining) / float(total) * 100))

        try:
            source.backup(dest, pages=20, progress=progress, sleep=.1)
        except Exception as e:
            self.main.logger.append(LogCritical, 'Error during database backup', e)
            self.success = False
            self.backupError.emit('Error during the database backup')
            return
        finally:
            source.close()
            dest.close()

        self.success = True
        self.backupFinished.emit()
        self.main.logger.append(LogDebug, 'Backup completed')
