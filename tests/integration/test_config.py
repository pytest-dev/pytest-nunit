import os
import xml.etree.ElementTree as ET

import xmlschema


def test_prefix(testdir, tmpdir):
    """
    Test that prefixes are set on the suite name
    """
    testdir.makepyfile(
        """
        def test_basic():
            assert 1 == 1
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest(
        "-v", "--nunit-xml=" + outfile_pth, "--nunit-prefix=test1."
    )
    result.stdout.fnmatch_lines(["*test_basic PASSED*"])
    assert result.ret == 0
    os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    assert out["@total"] == 1, out
    assert out["@passed"] == 1, out
    assert out["@failed"] == 0, out
    assert out["@skipped"] == 0, out
    assert out["test-suite"]["@total"] == 1
    assert out["test-suite"]["@passed"] == 1
    assert out["test-suite"]["@failed"] == 0
    assert out["test-suite"]["@skipped"] == 0
    assert out["test-suite"]["test-case"]["@name"] == "test1.test_prefix.py::test_basic"


def test_runtime_settings(testdir, tmpdir):
    testdir.makepyfile("def test_basic(): pass")
    testdir.makeconftest("def pytest_addoption(parser): parser.addoption('--secret')")
    outfile = tmpdir.join("settings.xml")
    result = testdir.runpytest(
        "--nunit-xml=" + str(outfile),
        "--capture=sys",
        "--maxfail=3",
        "--tb=short",
        "--secret=not-for-report",
    )
    assert result.ret == 0
    root = ET.parse(str(outfile)).getroot()
    suite = root.find("test-suite")
    assert suite is not None
    case = suite.find("test-case")
    assert case is not None
    for node in (suite, case):
        settings = {
            s.get("name"): s.get("value") for s in node.findall("settings/setting")
        }
        assert settings["capture"] == "sys"
        assert settings["maxfail"] == "3"
        assert settings["tbstyle"] == "short"
    assert "not-for-report" not in outfile.read()
