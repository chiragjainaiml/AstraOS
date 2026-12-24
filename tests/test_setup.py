import sys
import PySide6
import psutil


def test_python_version():
    assert sys.version_info[:2] == (3, 11)


def test_pyside6_installed():
    assert PySide6.__version__


def test_psutil_installed():
    assert psutil.cpu_count() > 0
