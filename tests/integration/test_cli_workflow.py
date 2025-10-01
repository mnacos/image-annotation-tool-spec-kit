"""CLI workflow integration test"""
import pytest
from src.cli.commands import CLICommands

class TestCLIWorkflow:
    def test_cli_annotation_workflow(self):
        """Test CLI batch operations - MUST fail until implemented"""
        cli = CLICommands()
        result = cli.create_project("Test", "/test/image.jpg", "/tmp/project.json")
        assert result.success
        result = cli.add_annotation("/tmp/project.json", 0.1, 0.2, 0.3, 0.4, "test")
        assert result.success