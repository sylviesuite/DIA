"""Tests for class methods and async function support"""
from dia_core.inserter import insert_checks


def test_class_method():
    """Test inserting checks into a class method"""
    source = '''class Calculator:
    def add(self, x, y):
        """Add two numbers"""
        return x + y
'''
    
    checks = [
        '# PRECHECK: Validate inputs',
        'assert isinstance(x, (int, float))',
        'assert isinstance(y, (int, float))'
    ]
    
    result = insert_checks(source, 'Calculator.add', checks)
    
    assert '# DIA-BEGIN:Calculator.add' in result
    assert 'assert isinstance(x, (int, float))' in result


def test_async_function():
    """Test inserting checks into an async function"""
    source = '''async def fetch_data(url):
    """Fetch data from URL"""
    return await client.get(url)
'''
    
    checks = [
        '# PRECHECK: Validate URL',
        'assert url.startswith("http")'
    ]
    
    result = insert_checks(source, 'fetch_data', checks)
    
    assert '# DIA-BEGIN:fetch_data' in result
    assert 'assert url.startswith("http")' in result


def test_async_class_method():
    """Test inserting checks into an async class method"""
    source = '''class DataFetcher:
    async def fetch(self, url):
        """Fetch data"""
        return await self.client.get(url)
'''
    
    checks = [
        '# PRECHECK: Validate URL',
        'assert url'
    ]
    
    result = insert_checks(source, 'DataFetcher.fetch', checks)
    
    assert '# DIA-BEGIN:DataFetcher.fetch' in result
    assert 'assert url' in result
