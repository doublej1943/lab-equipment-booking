import os,shutil
from pathlib import Path
import pytest
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    result=yield
    if result.get_result().when=='call' and 'tmp_path' in item.funcargs:
        out=Path(os.environ['C_INTEGRATION_EVIDENCE'])/'faults'/item.name.replace('[','-').replace(']','')
        out.mkdir(parents=True,exist_ok=True)
        for p in item.funcargs['tmp_path'].glob('nfr-*'):
            if p.is_file():shutil.copyfile(p,out/p.name)
