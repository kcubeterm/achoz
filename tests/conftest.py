"""
Shared pytest fixtures for the achoz project.

This module provides common fixtures that can be used across all test files.
"""

import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, MagicMock
import pytest

from achoz import global_var


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = tempfile.mkdtemp()
    yield Path(temp_path)
    shutil.rmtree(temp_path)


@pytest.fixture
def temp_file(temp_dir):
    """Create a temporary file for testing."""
    test_file = temp_dir / "test_file.txt"
    test_file.write_text("Test content")
    return test_file


@pytest.fixture
def mock_config():
    """Mock configuration for testing."""
    return {
        'data_dir': '/tmp/test_achoz',
        'web_port': 8990,
        'meili_api_port': 8989,
        'dir_to_index': ['/tmp/test_docs'],
        'dir_to_ignore': ['/tmp/test_ignore'],
        'file_to_ignore': [],
        'extension_to_ignore': [],
        'ignore_hidden': True,
        'priority': 'low',
        'max_batch_size': 10 * 1000 * 1000,
        'crawling_max_time': 300
    }


@pytest.fixture
def mock_global_vars(mock_config, monkeypatch):
    """Mock global variables for testing."""
    for key, value in mock_config.items():
        monkeypatch.setattr(global_var, key, value)
    
    # Reset state variables
    monkeypatch.setattr(global_var, 'indexing_locked', False)
    monkeypatch.setattr(global_var, 'crawling_locked', False)
    monkeypatch.setattr(global_var, 'db_locked', False)
    monkeypatch.setattr(global_var, 'is_web_server_started', False)
    monkeypatch.setattr(global_var, 'meili_search_engine_pid', None)
    monkeypatch.setattr(global_var, 'meili_client', None)
    
    # Reset counters
    monkeypatch.setattr(global_var, 'no_of_total_files', 0)
    monkeypatch.setattr(global_var, 'no_of_crawled_files', 0)
    monkeypatch.setattr(global_var, 'no_of_indexed_files', 0)
    
    # Reset lists
    monkeypatch.setattr(global_var, 'watcher_file_changes_list', [])
    monkeypatch.setattr(global_var, 'modified_files', [])
    monkeypatch.setattr(global_var, 'created_files', [])


@pytest.fixture
def mock_meilisearch_client():
    """Mock MeiliSearch client for testing."""
    mock_client = MagicMock()
    mock_index = MagicMock()
    
    mock_client.index.return_value = mock_index
    mock_client.get_indexes.return_value = []
    mock_client.create_index.return_value = mock_index
    mock_client.health.return_value = {'status': 'available'}
    
    mock_index.add_documents.return_value = {'taskUid': 123}
    mock_index.search.return_value = {'hits': [], 'nbHits': 0}
    mock_index.get_stats.return_value = {'numberOfDocuments': 0}
    mock_index.delete_all_documents.return_value = {'taskUid': 124}
    
    return mock_client


@pytest.fixture
def sample_documents():
    """Sample documents for testing indexing."""
    return [
        {
            'id': '1',
            'title': 'Test Document 1',
            'content': 'This is the content of test document 1',
            'path': '/test/doc1.txt',
            'extension': 'txt'
        },
        {
            'id': '2', 
            'title': 'Test Document 2',
            'content': 'This is the content of test document 2',
            'path': '/test/doc2.txt',
            'extension': 'txt'
        }
    ]


@pytest.fixture
def mock_logger(monkeypatch):
    """Mock logger to avoid log output during tests."""
    mock_log = MagicMock()
    monkeypatch.setattr(global_var, 'logger', mock_log)
    return mock_log


@pytest.fixture
def sample_test_files(temp_dir):
    """Create sample test files in temp directory."""
    files = []
    
    # Create some test files with different extensions
    extensions = ['.txt', '.md', '.py', '.json']
    for i, ext in enumerate(extensions, 1):
        test_file = temp_dir / f"test_file_{i}{ext}"
        test_file.write_text(f"Content of test file {i}")
        files.append(test_file)
    
    # Create a subdirectory with files
    sub_dir = temp_dir / "subdir"
    sub_dir.mkdir()
    sub_file = sub_dir / "sub_test.txt"
    sub_file.write_text("Content of subdirectory file")
    files.append(sub_file)
    
    return files


@pytest.fixture
def mock_process():
    """Mock subprocess process for testing."""
    mock_proc = MagicMock()
    mock_proc.pid = 12345
    mock_proc.poll.return_value = None  # Process is running
    mock_proc.returncode = None
    mock_proc.communicate.return_value = (b"stdout", b"stderr")
    return mock_proc


@pytest.fixture
def clean_environment(monkeypatch):
    """Clean environment variables for testing."""
    env_vars_to_clean = [
        'ACHOZ_DATA_DIR',
        'ACHOZ_WEB_PORT',
        'ACHOZ_MEILI_PORT'
    ]
    
    for var in env_vars_to_clean:
        monkeypatch.delenv(var, raising=False)


@pytest.fixture(autouse=True)
def isolate_tests(monkeypatch, temp_dir):
    """Automatically isolate tests by using temp directories."""
    test_data_dir = temp_dir / "achoz_test_data"
    test_data_dir.mkdir()
    monkeypatch.setattr(global_var, 'data_dir', str(test_data_dir))


@pytest.fixture
def mock_requests():
    """Mock requests library for testing HTTP calls."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {'status': 'ok'}
    mock_resp.text = 'OK'
    
    mock_requests = MagicMock()
    mock_requests.get.return_value = mock_resp
    mock_requests.post.return_value = mock_resp
    mock_requests.put.return_value = mock_resp
    mock_requests.delete.return_value = mock_resp
    
    return mock_requests