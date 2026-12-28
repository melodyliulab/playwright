"""练习公共工具 (一般不用改)。

Day 1 的练习会在一个"内层 pytest"里运行一小段测试代码, 再检查它的输出:
  run_inner(files, *args, conftest=...) -> 内层 pytest 的结果 + 内层测试用 log() 写下的行
  check(actual, expected)              -> 对比"你的预测"和"实际输出"
"""
from typing import Optional

import pytest

pytest_plugins = ["pytester"]

# 每个内层文件开头都会加上这段, 内层代码里可以直接 log("xxx")
PRELUDE = (
    "def log(msg):\n"
    "    with open('log.txt', 'a', encoding='utf-8') as f:\n"
    "        f.write(str(msg) + '\\n')\n\n"
)


class Inner:
    def __init__(self, result, log):
        self.result = result
        self.log = log

    @property
    def outcomes(self) -> dict:
        return self.result.parseoutcomes()


@pytest.fixture
def run_inner(pytester):
    def _run(files: dict, *args, conftest: Optional[str] = None) -> Inner:
        if conftest is not None:
            pytester.makeconftest(PRELUDE + conftest)
        pytester.makepyfile(**{name: PRELUDE + src for name, src in files.items()})
        result = pytester.runpytest("-p", "no:cacheprovider", *args)
        log_file = pytester.path / "log.txt"
        lines = log_file.read_text(encoding="utf-8").splitlines() if log_file.exists() else []
        return Inner(result, lines)

    return _run


@pytest.fixture
def check():
    def _check(actual, expected, what="输出"):
        if expected is None:
            pytest.fail("还没有填写预测 (expected 还是 None)。先想, 再写, 最后运行验证。", pytrace=False)
        if actual != expected:
            pytest.fail(f"预测和实际{what}不一致。想一想: 谁先执行? 谁先清理? 作用域是什么? (为了不剧透, 这里不打印实际结果)", pytrace=False)

    return _check
