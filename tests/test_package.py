"""最小冒烟测试：保证包可导入、版本号可读。

它存在的意义不是覆盖率，而是让 CI 从第一天起就有东西可跑。
"""

import raw_agent


def test_version_is_exposed() -> None:
    assert raw_agent.__version__ == "0.1.0"
