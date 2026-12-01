import logging
import logging.config
from typing import Optional, Dict, Any
import os
from pathlib import Path

class Logger:
    """
    A utility class for configuring and managing logging in the Django application.
    Provides structured logging with different log levels and custom formatting.
    """

    def __init__(self, name: str = 'fallback_project', log_level: str = 'INFO'):
        """
        Initialize the logger with a name and log level.

        Args:
            name: Name of the logger (typically the module or application name)
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.name = name
        self.log_level = log_level.upper()
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """
        Configure and return a configured logger instance.

        Returns:
            Configured logger instance
        """
        # Create logs directory if it doesn't exist
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)

        # Define log file path
        log_file = log_dir / f'{self.name}.log'

        # Basic logging configuration
        logging.basicConfig(
            level=self.log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )

        # Get logger instance
        logger = logging.getLogger(self.name)

        # Set log level
        logger.setLevel(self.log_level)

        return logger

    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log a debug message.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.debug(message, extra=extra)
        else:
            self.logger.debug(message)

    def info(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log an info message.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.info(message, extra=extra)
        else:
            self.logger.info(message)

    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log a warning message.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.warning(message, extra=extra)
        else:
            self.logger.warning(message)

    def error(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log an error message.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.error(message, extra=extra)
        else:
            self.logger.error(message)

    def critical(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log a critical message.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.critical(message, extra=extra)
        else:
            self.logger.critical(message)

    def exception(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """
        Log an exception with stack trace.

        Args:
            message: The message to log
            extra: Additional context data to include in the log
        """
        if extra:
            self.logger.exception(message, extra=extra)
        else:
            self.logger.exception(message)

    def get_logger(self) -> logging.Logger:
        """
        Get the underlying logger instance.

        Returns:
            The configured logger instance
        """
        return self.logger

# Global logger instance for easy access
logger = Logger('fallback_project').get_logger()

# Unit tests
if __name__ == '__main__':
    import unittest
    import tempfile
    import shutil

    class TestLogger(unittest.TestCase):
        def setUp(self):
            # Create a temporary directory for test logs
            self.test_dir = tempfile.mkdtemp()
            os.environ['LOG_DIR'] = self.test_dir

        def tearDown(self):
            # Clean up the temporary directory
            shutil.rmtree(self.test_dir)

        def test_logger_initialization(self):
            # Test basic logger initialization
            test_logger = Logger('test_logger')
            self.assertEqual(test_logger.name, 'test_logger')
            self.assertEqual(test_logger.log_level, 'INFO')

        def test_logger_levels(self):
            # Test all log levels
            test_logger = Logger('test_levels', 'DEBUG')

            # These should not raise exceptions
            test_logger.debug("Debug message")
            test_logger.info("Info message")
            test_logger.warning("Warning message")
            test_logger.error("Error message")
            test_logger.critical("Critical message")

        def test_logger_with_extra(self):
            # Test logging with extra context
            test_logger = Logger('test_extra')
            extra_data = {'user_id': 123, 'request_id': 'abc-123'}

            test_logger.info("User action", extra=extra_data)

        def test_logger_exception(self):
            # Test exception logging
            test_logger = Logger('test_exception')

            try:
                raise ValueError("Test exception")
            except Exception as e:
                test_logger.exception("An error occurred", extra={'error_type': type(e).__name__})

    unittest.main()