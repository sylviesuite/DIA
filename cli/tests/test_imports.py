"""Tests for import handling"""
from dia_core.inserter import add_logging_import


def test_add_import_simple():
    """Test adding import to simple file"""
    source = 'def foo(): pass'
    result = add_logging_import(source)
    
    assert 'import logging' in result
    lines = result.split('\n')
    assert 'import logging' in lines[0]


def test_add_import_with_shebang():
    """Test adding import after shebang"""
    source = '''#!/usr/bin/env python3
def foo(): pass'''
    
    result = add_logging_import(source)
    lines = result.split('\n')
    
    assert lines[0] == '#!/usr/bin/env python3'
    assert 'import logging' in lines[1]


def test_add_import_with_encoding():
    """Test adding import after encoding declaration"""
    source = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
def foo(): pass'''
    
    result = add_logging_import(source)
    lines = result.split('\n')
    
    assert '#!/usr/bin/env python3' in lines[0]
    assert 'coding' in lines[1]
    assert 'import logging' in lines[2]


def test_add_import_with_module_docstring():
    """Test adding import after module docstring"""
    source = '''"""Module docstring"""
def foo(): pass'''
    
    result = add_logging_import(source)
    
    assert result.index('"""Module docstring"""') < result.index('import logging')
    assert result.index('import logging') < result.index('def foo')


def test_add_import_with_future():
    """Test adding import after __future__ imports"""
    source = '''from __future__ import annotations
def foo(): pass'''
    
    result = add_logging_import(source)
    
    assert result.index('from __future__') < result.index('import logging')
    assert result.index('import logging') < result.index('def foo')


def test_add_import_complete():
    """Test adding import with all elements"""
    source = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Module docstring"""
from __future__ import annotations

def foo(): pass'''
    
    result = add_logging_import(source)
    lines = result.split('\n')
    
    # Verify order
    shebang_idx = next(i for i, l in enumerate(lines) if l.startswith('#!'))
    encoding_idx = next(i for i, l in enumerate(lines) if 'coding' in l)
    docstring_idx = next(i for i, l in enumerate(lines) if '"""Module' in l)
    future_idx = next(i for i, l in enumerate(lines) if '__future__' in l)
    import_idx = next(i for i, l in enumerate(lines) if l == 'import logging')
    
    assert shebang_idx < encoding_idx < docstring_idx < future_idx < import_idx
