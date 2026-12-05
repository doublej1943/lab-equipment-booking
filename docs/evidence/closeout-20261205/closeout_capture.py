import os,shutil
from pathlib import Path
import pytest

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result=yield
    report=result.get_result()
    if report.when=='call' and 'tmp_path' in item.funcargs:
        folder=Path(os.environ['C_CLOSEOUT_EVIDENCE'])/'probes'/item.name.replace('[','-').replace(']','')
        folder.mkdir(parents=True,exist_ok=True)
        for p in item.funcargs['tmp_path'].glob('nfr-*.json'):
            shutil.copyfile(p,folder/p.name)
