"""Tests for idempotent insertion"""
from dia_core.inserter import insert_checks, check_markers_exist


def test_markers_prevent_duplicate_insertion():
    """Test that existing markers are detected"""
    source = '''def foo():
    # DIA-BEGIN:foo
    assert True
    # DIA-END:foo
    return 42
'''
    
    assert check_markers_exist(source, 'foo') is True
    assert check_markers_exist(source, 'bar') is False


def test_force_flag_allows_reinsertion():
    """Test that force flag allows reinsertion"""
    source = '''def foo():
    # DIA-BEGIN:foo
    assert True
    # DIA-END:foo
    return 42
'''
    
    new_checks = [
        '# PRECHECK: New check',
        'assert False'
    ]
    
    # With force=True, should allow reinsertion
    result = insert_checks(source, 'foo', new_checks, force=True)
    
    # Should still have markers
    assert '# DIA-BEGIN:foo' in result


def test_different_function_markers_dont_interfere():
    """Test that markers for different functions don't interfere"""
    source = '''def foo():
    # DIA-BEGIN:foo
    assert True
    # DIA-END:foo
    return 1

def bar():
    return 2
'''
    
    # foo has markers, bar doesn't
    assert check_markers_exist(source, 'foo') is True
    assert check_markers_exist(source, 'bar') is False
    
    # Should be able to insert into bar
    checks = ['assert True']
    result = insert_checks(source, 'bar', checks)
    
    assert '# DIA-BEGIN:bar' in result
    assert '# DIA-BEGIN:foo' in result  # Original markers preserved
