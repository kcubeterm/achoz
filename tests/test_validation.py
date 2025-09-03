"""
Validation tests to ensure the testing infrastructure is working correctly.

These tests verify that the testing setup, fixtures, and configuration work as expected.
"""

import pytest
import os
from pathlib import Path
from unittest.mock import Mock

from achoz import global_var


class TestInfrastructureValidation:
    """Test the testing infrastructure setup."""
    
    def test_pytest_is_working(self):
        """Verify pytest is functioning correctly."""
        assert True
    
    def test_temp_dir_fixture(self, temp_dir):
        """Test that temp_dir fixture creates a usable directory."""
        assert temp_dir.exists()
        assert temp_dir.is_dir()
        
        # Test we can create files in it
        test_file = temp_dir / "validation_test.txt"
        test_file.write_text("test content")
        assert test_file.exists()
        assert test_file.read_text() == "test content"
    
    def test_temp_file_fixture(self, temp_file):
        """Test that temp_file fixture creates a usable file."""
        assert temp_file.exists()
        assert temp_file.is_file()
        assert temp_file.read_text() == "Test content"
    
    def test_mock_config_fixture(self, mock_config):
        """Test that mock_config provides expected configuration."""
        assert isinstance(mock_config, dict)
        assert 'data_dir' in mock_config
        assert 'web_port' in mock_config
        assert 'meili_api_port' in mock_config
        assert mock_config['web_port'] == 8990
        assert mock_config['meili_api_port'] == 8989
    
    def test_mock_global_vars_fixture(self, mock_global_vars, mock_config):
        """Test that mock_global_vars properly patches global variables."""
        assert global_var.data_dir == mock_config['data_dir']
        assert global_var.web_port == mock_config['web_port']
        assert global_var.indexing_locked is False
        assert global_var.crawling_locked is False
        assert global_var.no_of_total_files == 0
    
    def test_mock_meilisearch_client_fixture(self, mock_meilisearch_client):
        """Test that MeiliSearch client mock works correctly."""
        assert mock_meilisearch_client is not None
        
        # Test index method
        index = mock_meilisearch_client.index('test_index')
        assert index is not None
        
        # Test health check
        health = mock_meilisearch_client.health()
        assert health['status'] == 'available'
        
        # Test search
        results = index.search('test query')
        assert 'hits' in results
        assert results['nbHits'] == 0
    
    def test_sample_documents_fixture(self, sample_documents):
        """Test that sample_documents provides valid test data."""
        assert len(sample_documents) == 2
        
        for doc in sample_documents:
            assert 'id' in doc
            assert 'title' in doc
            assert 'content' in doc
            assert 'path' in doc
            assert 'extension' in doc
    
    def test_sample_test_files_fixture(self, sample_test_files):
        """Test that sample_test_files creates the expected files."""
        assert len(sample_test_files) == 5  # 4 main files + 1 subdirectory file
        
        extensions = ['.txt', '.md', '.py', '.json', '.txt']
        for i, file_path in enumerate(sample_test_files):
            assert file_path.exists()
            assert file_path.is_file()
            assert file_path.suffix == extensions[i]
    
    def test_mock_logger_fixture(self, mock_logger):
        """Test that logger mock is working."""
        assert mock_logger is not None
        
        # Test that we can call logger methods without actual logging
        mock_logger.info("test message")
        mock_logger.error("test error")
        mock_logger.debug("test debug")
        
        # Verify calls were recorded
        assert mock_logger.info.called
        assert mock_logger.error.called
        assert mock_logger.debug.called
    
    def test_isolation_fixture_works(self, isolate_tests):
        """Test that tests are properly isolated."""
        # This fixture runs automatically, just verify it doesn't break anything
        assert global_var.data_dir is not None
        assert Path(global_var.data_dir).name == 'achoz_test_data'


class TestPytestMarkers:
    """Test that custom pytest markers work correctly."""
    
    @pytest.mark.unit
    def test_unit_marker(self):
        """Test that unit marker works."""
        assert True
    
    @pytest.mark.integration
    def test_integration_marker(self):
        """Test that integration marker works."""
        assert True
    
    @pytest.mark.slow
    def test_slow_marker(self):
        """Test that slow marker works."""
        assert True


class TestModuleImports:
    """Test that all main modules can be imported."""
    
    def test_import_global_var(self):
        """Test that global_var module imports correctly."""
        from achoz import global_var
        assert hasattr(global_var, '__program__')
        assert hasattr(global_var, '__version__')
        assert global_var.__program__ == 'achoz'
    
    def test_import_main_modules(self):
        """Test that main achoz modules can be imported."""
        # These imports should not raise exceptions
        from achoz import config
        from achoz import server
        
        # Test modules that don't depend on optional packages
        from achoz import global_var
        from achoz import text_cleaner
        from achoz import unique_id_generator
        
        # Basic sanity checks
        assert config is not None
        assert server is not None
        assert global_var is not None
        assert text_cleaner is not None
        assert unique_id_generator is not None
    
    def test_import_core_functionality(self):
        """Test that core functionality modules can be imported without optional deps."""
        try:
            from achoz import crawler
            from achoz import file_lister
            assert crawler is not None
            assert file_lister is not None
        except ImportError as e:
            pytest.skip(f"Optional dependencies missing: {e}")
    
    def test_import_cli_module_gracefully(self):
        """Test CLI module import gracefully handles missing dependencies."""
        try:
            from achoz import cli
            assert cli is not None
        except ImportError as e:
            if "cv2" in str(e):
                pytest.skip("OpenCV (cv2) dependency missing - this is optional")
            else:
                raise


class TestCoverageSetup:
    """Test that coverage reporting is configured correctly."""
    
    def test_coverage_config_exists(self):
        """Test that coverage configuration exists in pyproject.toml."""
        pyproject_path = Path(__file__).parent.parent / 'pyproject.toml'
        assert pyproject_path.exists()
        
        content = pyproject_path.read_text()
        assert '[tool.coverage.run]' in content
        assert '[tool.coverage.report]' in content
        assert 'source = ["achoz"]' in content
    
    def test_pytest_config_exists(self):
        """Test that pytest configuration exists in pyproject.toml."""
        pyproject_path = Path(__file__).parent.parent / 'pyproject.toml'
        content = pyproject_path.read_text()
        
        assert '[tool.pytest.ini_options]' in content
        assert '--cov=achoz' in content
        assert '--cov-fail-under=80' in content