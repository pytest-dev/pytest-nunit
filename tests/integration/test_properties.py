"""
Test adding properties to tests
"""
import os

import xmlschema


def test_basic_property(testdir, tmpdir):
    """
    Test a basic test with an additional property
    """
    testdir.makepyfile(
        """
        def test_basic(record_nunit_property):
            record_nunit_property("test", "value")
            assert 1 == 1
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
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
    assert "test" in [
        i["@name"] for i in out["test-suite"]["test-case"]["properties"]["property"]
    ]
    assert "value" in [
        i["@value"] for i in out["test-suite"]["test-case"]["properties"]["property"]
    ]

    assert "python-version" in [
        i["@name"] for i in out["test-suite"]["test-case"]["properties"]["property"]
    ]
    assert "fspath" in [
        i["@name"] for i in out["test-suite"]["test-case"]["properties"]["property"]
    ]
    assert "test_basic_property.py" in [
        i["@value"] for i in out["test-suite"]["test-case"]["properties"]["property"]
    ]

    assert out["test-suite"]["test-case"]["@classname"] == "test_basic_property.py"
    assert out["test-suite"]["test-case"]["@methodname"] == "test_basic"


def test_attachment(testdir, tmpdir):
    """
    Test a basic test with an additional property
    """
    testdir.makepyfile(
        """
        def test_basic(add_nunit_attachment):
            add_nunit_attachment("file.pth", "desc")
            assert 1 == 1
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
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
    assert (
        out["test-suite"]["test-case"]["attachments"]["attachment"][0]["description"]
        == "desc"
    )
    assert (
        out["test-suite"]["test-case"]["attachments"]["attachment"][0]["filePath"]
        == "file.pth"
    )


def test_attachment_attach_on_any(testdir, tmpdir):
    """
    Test that nunit_attach_on=any sets attachment properties
    """
    testdir.makepyfile(
        """
        def test_pass(add_nunit_attachment):
            add_nunit_attachment("pass.pth", "desc")
            assert 1 == 1
        def test_fail(add_nunit_attachment):
            add_nunit_attachment("fail.pth", "desc")
            assert 1 == 0

    """
    )
    testdir.makefile(".ini", pytest="[pytest]\nnunit_attach_on=any\n")
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_pass PASSED*", "*test_fail FAILED*"])
    assert result.ret == 1
    os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    assert out["@total"] == 2, out
    assert out["@passed"] == 1, out
    assert out["@failed"] == 1, out
    assert out["@skipped"] == 0, out
    assert out["test-suite"]["@total"] == 2
    assert out["test-suite"]["@passed"] == 1
    assert out["test-suite"]["@failed"] == 1
    assert out["test-suite"]["@skipped"] == 0
    for case in out["test-suite"]["test-case"]:
        if case["@name"] == "test_attachment_attach_on_any.py::test_pass":
            assert case["attachments"]["attachment"][0]["description"] == "desc"
            assert case["attachments"]["attachment"][0]["filePath"] == "pass.pth"
        else:
            assert case["attachments"]["attachment"][0]["description"] == "desc"
            assert case["attachments"]["attachment"][0]["filePath"] == "fail.pth"


def test_attachment_attach_on_fail(testdir, tmpdir):
    """
    Test that nunit_attach_on=fail sets attachment properties
    """
    testdir.makepyfile(
        """
        def test_pass(add_nunit_attachment):
            add_nunit_attachment("pass.pth", "desc")
            assert 1 == 1
        def test_fail(add_nunit_attachment):
            add_nunit_attachment("fail.pth", "desc")
            assert 1 == 0

    """
    )
    testdir.makefile(".ini", pytest="[pytest]\nnunit_attach_on=fail\n")
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_pass PASSED*", "*test_fail FAILED*"])
    assert result.ret == 1
    os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    assert out["@total"] == 2, out
    assert out["@passed"] == 1, out
    assert out["@failed"] == 1, out
    assert out["@skipped"] == 0, out
    assert out["test-suite"]["@total"] == 2
    assert out["test-suite"]["@passed"] == 1
    assert out["test-suite"]["@failed"] == 1
    assert out["test-suite"]["@skipped"] == 0
    for case in out["test-suite"]["test-case"]:
        if case["@name"] == "test_attachment_attach_on_fail.py::test_fail":
            assert case["attachments"]["attachment"][0]["description"] == "desc"
            assert case["attachments"]["attachment"][0]["filePath"] == "fail.pth"
        else:
            assert "attachments" not in case


def test_attachment_attach_on_pass(testdir, tmpdir):
    """
    Test that nunit_attach_on=pass sets attachment properties
    """
    testdir.makepyfile(
        """
        def test_pass(add_nunit_attachment):
            add_nunit_attachment("pass.pth", "desc")
            assert 1 == 1
        def test_fail(add_nunit_attachment):
            add_nunit_attachment("fail.pth", "desc")
            assert 1 == 0

    """
    )
    testdir.makefile(".ini", pytest="[pytest]\nnunit_attach_on=pass\n")
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_pass PASSED*", "*test_fail FAILED*"])
    assert result.ret == 1
    os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    assert out["@total"] == 2, out
    assert out["@passed"] == 1, out
    assert out["@failed"] == 1, out
    assert out["@skipped"] == 0, out
    assert out["test-suite"]["@total"] == 2
    assert out["test-suite"]["@passed"] == 1
    assert out["test-suite"]["@failed"] == 1
    assert out["test-suite"]["@skipped"] == 0
    for case in out["test-suite"]["test-case"]:
        if case["@name"] == "test_attachment_attach_on_pass.py::test_pass":
            assert case["attachments"]["attachment"][0]["description"] == "desc"
            assert case["attachments"]["attachment"][0]["filePath"] == "pass.pth"
        else:
            assert "attachments" not in case, case["attachments"]


def test_slow_test(testdir, tmpdir):
    """
    Test a test that takes 3 seconds
    """
    testdir.makepyfile(
        """
        import time
        def test_basic():
            time.sleep(3)
            assert 1 == 1
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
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
    assert out["test-suite"]["test-case"]["@duration"] > 3.0


def test_docstring(testdir, tmpdir):
    testdir.makepyfile(
        """
        '''Module description'''
        def test_docstring(record_nunit_property):
            '''Hello'''
            record_nunit_property("test", "value")
            assert 1 == 1  
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_docstring PASSED*"])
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
    assert out["test-suite"]["@label"] == "Module description"
    assert out["test-suite"]["test-case"]["@label"] == "Hello"


def test_no_docstring(testdir, tmpdir):
    testdir.makepyfile(
        """
        def test_no_docstring(record_nunit_property):
            record_nunit_property("test", "value")
            assert 1 == 1  
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_no_docstring PASSED*"])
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
    assert out["test-suite"]["@label"] == ""
    assert out["test-suite"]["test-case"]["@label"] == ""


def test_attachment_lifecycle(testdir, tmpdir):
    """
    Test attachments added during setup, call, and teardown
    """
    testdir.makepyfile(
        """
        from pathlib import Path
        import pytest

        @pytest.fixture
        def attachment_fixture(add_nunit_attachment):
            add_nunit_attachment(Path("setup.txt"), "from setup")
            yield
            add_nunit_attachment("teardown.txt", "from teardown")

        def test_lifecycle(attachment_fixture, add_nunit_attachment):
            add_nunit_attachment("call.txt", "from call")
            assert 1 == 1
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "--nunit-xml=" + outfile_pth)
    result.stdout.fnmatch_lines(["*test_lifecycle PASSED*"])
    assert result.ret == 0
    assert os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    attachments = out["test-suite"]["test-case"]["attachments"]["attachment"]
    assert [(a["filePath"], a["description"]) for a in attachments] == [
        ("setup.txt", "from setup"),
        ("call.txt", "from call"),
        ("teardown.txt", "from teardown"),
    ]


def test_attachment_xdist(testdir, tmpdir):
    """
    Test attachments in NUnit XML when running with pytest-xdist
    """
    import pytest

    pytest.importorskip("xdist")

    testdir.makepyfile(
        """
        from pathlib import Path
        import pytest

        @pytest.fixture
        def teardown_attachment(add_nunit_attachment):
            yield
            add_nunit_attachment("teardown.txt", "teardown desc")

        @pytest.mark.parametrize("params", [(1, 1), (2, 1)])
        def test_temp(params, add_nunit_attachment, teardown_attachment):
            p = f"{params[0]}.txt"
            add_nunit_attachment(Path(p), p)
            assert params[0] == params[1]
    """
    )
    outfile = tmpdir.join("out.xml")
    outfile_pth = str(outfile)

    result = testdir.runpytest("-v", "-n", "2", "--nunit-xml=" + outfile_pth)
    assert result.ret == 1
    assert os.path.exists(outfile_pth)
    xs = xmlschema.XMLSchema(
        os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "../../ext/nunit-src/TestResult.xsd",
        ),
        validation="lax",
    )
    out = xs.to_dict(outfile_pth)
    assert out["@total"] == 2, out
    assert out["@passed"] == 1, out
    assert out["@failed"] == 1, out
    cases = {
        case["@name"]: case["attachments"]["attachment"]
        for case in out["test-suite"]["test-case"]
    }
    assert [
        (a["filePath"], a["description"])
        for a in cases["test_attachment_xdist.py::test_temp[params0]"]
    ] == [("1.txt", "1.txt"), ("teardown.txt", "teardown desc")]
    assert [
        (a["filePath"], a["description"])
        for a in cases["test_attachment_xdist.py::test_temp[params1]"]
    ] == [("2.txt", "2.txt"), ("teardown.txt", "teardown desc")]
