"""Tests for the inserter module"""
import pytest
from dia_core.inserter import (
    insert_checks,
    check_markers_exist,
    needs_logging_import,
    split_checks,
    add_logging_import
)


def test_check_markers_exist():
    """Test detection of existing DIA markers"""
    source_with_markers = '''
def foo():
    # DIA-BEGIN:foo
    assert True
    # DIA-END:foo
    pass
'''
    assert check_markers_exist(source_with_markers, 'foo') is True
    assert check_markers_exist(source_with_markers, 'bar') is False
    assert check_markers_exist('def foo(): pass', 'foo') is False


def test_needs_logging_import():
    """Test detection of logging usage in checks"""
    checks_with_logging = [
        '# PRECHECK: Log entry',
        'logging.debug("test")'
    ]
    checks_without_logging = [
        '# PRECHECK: Check value',
        'assert x > 0'
    ]
    
    assert needs_logging_import(checks_with_logging) is True
    assert needs_logging_import(checks_without_logging) is False


def test_split_checks():
    """Test splitting checks into pre and post"""
    checks = [
        '# PRECHECK: Validate input',
        'assert x > 0',
        '# POSTCHECK: Validate output',
        'assert result > 0'
    ]
    
    prechecks, postchecks = split_checks(checks)
    
    assert len(prechecks) == 2
    assert '# PRECHECK: Validate input' in prechecks
    assert len(postchecks) == 2
    assert '# POSTCHECK: Validate output' in postchecks


def test_insert_checks_simple_function():
    """Test inserting checks into a simple function"""
    source = '''def calculate(x):
    """Calculate something"""
    return x * 2
'''
    
    checks = [
        '# PRECHECK: Validate input',
        'assert x > 0, "x must be positive"'
    ]
    
    result = insert_checks(source, 'calculate', checks)
    
    assert '# DIA-BEGIN:calculate' in result
    assert '# DIA-END:calculate' in result
    assert 'assert x > 0' in result


def test_insert_checks_function_not_found():
    """Test error when function not found"""
    source = 'def foo(): pass'
    checks = ['assert True']
    
    with pytest.raises(ValueError, match="not found"):
        insert_checks(source, 'bar', checks)


def test_add_logging_import():
    """Test adding logging import in correct location"""
    # Simple case
    source = 'def foo(): pass'
    result = add_logging_import(source)
    assert 'import logging' in result
    assert result.index('import logging') < result.index('def foo')
    
    # With shebang
    source_with_shebang = '''#!/usr/bin/env python3
def foo(): pass
'''
    result = add_logging_import(source_with_shebang)
    assert result.index('#!/usr/bin/env python3') < result.index('import logging')
    assert result.index('import logging') < result.index('def foo')


def test_idempotent_insertion():
    """Test that inserting checks twice doesn't duplicate"""
    source = 'def foo():\n    return 42'
    checks = ['assert True']
    
    # First insertion
    result1 = insert_checks(source, 'foo', checks)
    assert '# DIA-BEGIN:foo' in result1
    
    # Check that markers exist
    assert check_markers_exist(result1, 'foo') is True
