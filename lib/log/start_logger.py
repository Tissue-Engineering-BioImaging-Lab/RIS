# import os as os
# import sys as sys
# import datetime as dt
# import logging as log
# import pathlib as pathlib
# import atexit as atexit

import logging as log
from os import (
	makedirs,
)
from sys import (
  _getframe,
	stdout
)
# from os.path import basename
from atexit import register
from pathlib import Path
from datetime import datetime
# ==============================================================================
class Logger:
	'''
	A crash-resilient logger using Singleton design that maintains consistent
	configuration across modules and ensures logs are captured even during crashes.
	'''

	_loggers = {}
	_configured = False
	_console_level = log.WARNING
	_file_handler = None
	_global_logger = None
	# ============================================================================
	@classmethod
	def configure( cls, level_=log.INFO, name_=f"default" ):
		'''
		Explicitly configure the logger. Call this once at program startup.
		Creates the log file immediately to ensure crash logs are captured.
		'''
		if cls._configured:
			return cls._global_logger

		_logfile_folder = "./var/log/"
		_logfile = f"{_logfile_folder}{name_}_{datetime.today( ).strftime( '%Y-%m-%d_-_%H-%M-%S' )}.log"

		cls._logfile = _logfile
		cls._console_level = level_

		log_path = Path( cls._logfile )

		if not log_path.parent.exists( ):
			try:
				makedirs( log_path.parent, exist_ok=True )
			except PermissionError:
				print( f"WARNING: Permission denied creating {log_path.parent}, logs may fail" )

		try:
			with open( cls._logfile, 'a', encoding='utf-8' ) as _file:
				_file.write( f"=== Log initialized at {datetime.now( )} ===\n" )

		except Exception as e:
			print( f"WARNING: LOG FILE COULD NOT BE CREATED: {e}" )

		cls._configured = True

		# Create the global LOG instance
		cls._global_logger = cls._create_logger( "GLOBAL" )

		register( cls._cleanup )

		return cls._global_logger
	# ============================================================================
	@classmethod
	def _create_logger( cls, name_ ) -> log.Logger:
		'''
		Internal method to create a logger instance.
		'''

		if name_ in cls._loggers:
			return cls._loggers[name_]

		logger = log.getLogger( name_ )
		logger.setLevel( log.DEBUG )

		logger.handlers.clear( )

		formatter = log.Formatter(
			fmt="%(asctime)s | %(name)s | %(funcName)s.%(lineno)d | %(levelname)s | %(message)s",
			datefmt="%Y-%m-%d %H:%M:%S"
		)

		try:
			file_handler = log.FileHandler(
				cls._logfile,
				mode="a",
				encoding="utf-8"
			)
			file_handler.setLevel( log.DEBUG )
			file_handler.setFormatter( formatter )

			if cls._file_handler is None:
				cls._file_handler = file_handler

			logger.addHandler( file_handler )

		except Exception as e:
			print( f"Warning: Cannot create file handler: {e}" )

		cli_handler = log.StreamHandler( stdout )
		cli_handler.setLevel( cls._console_level )
		cli_handler.setFormatter( formatter )
		logger.addHandler( cli_handler )

		cls._loggers[name_] = logger

		return logger
	# ============================================================================
	@classmethod
	def get_logger( cls, name_=None ) -> log.Logger:
		'''
		Returns a configured logger with immediate disk flushing.
		If not configured yet, returns the global logger which will be properly
		initialized when configure() is called.
		'''

		# If asking for global or not configured, return global logger
		if not cls._configured:
			return _LazyLogger( )

		if not name_:
			frame = _getframe( 1 )
			filepath = Path( frame.f_code.co_filename )
			name_ = filepath.stem

		return cls._create_logger( name_ )
	# ============================================================================
	@classmethod
	def get_global( cls ) -> log.Logger:
		'''
		Returns the global LOG instance. Use this for the global LOG object.
		'''
		if not cls._configured:
			return _LazyLogger( )
		
		return cls._global_logger
	# ============================================================================
	@classmethod
	def _cleanup( cls ):
		'''Ensure all handlers are properly flushed and closed.'''
		for logger in cls._loggers.values( ):
			for handler in logger.handlers:
				handler.flush( )
				handler.close( )
	# ============================================================================
	@classmethod
	def flush_all( cls ):
		'''Manually flush all log handlers. Call this before risky operations.'''
		for logger in cls._loggers.values( ):
			for handler in logger.handlers:
				handler.flush( )
# ==============================================================================
class _LazyLogger:
	'''
	Proxy logger that queues messages until Logger.configure() is called.
	This allows modules to create log = get_logger() at import time.
	'''
	# ! Why standard logging does not have this behaviour by default is a mistery!
  # ============================================================================
	def __init__( self ):
		self._queue = []
		self._real_logger = None
	# ============================================================================
	def _get_real_logger( self ):
		if self._real_logger is None:
			if Logger._configured:
				self._real_logger = Logger.get_global( )
				for method, args, kwargs in self._queue:
					getattr( self._real_logger, method )( *args, **kwargs )
				self._queue.clear( )
		return self._real_logger
	# ============================================================================
	def _log_method( self, method_name ):
		def method( *args, **kwargs ):
			real = self._get_real_logger( )
			if real:
				return getattr( real, method_name )( *args, **kwargs )
			else:
				self._queue.append( ( method_name, args, kwargs ) )
		return method
	# ============================================================================	
	def __getattr__( self, name ):
		return self._log_method( name )
# ==============================================================================
# Custom logging handler that auto-flushes on every write (use for critical apps)
# ==============================================================================
class FlushingFileHandler( log.FileHandler ):
	'''
	A file handler that flushes after every log entry.
	Use this for maximum crash resistance at the cost of performance.
	'''
	def emit( self, record ):
		super( ).emit( record )
		self.flush( )
# ==============================================================================
def get_logger( ):
	'''
	Returns the global LOG instance. Import and call this in every module.
	'''
	return Logger.get_global( )
# ==============================================================================
# Usage Example
# ==============================================================================
# # In your main.py
# from lib.log import Logger
# logfile_name = basename(__file__).split('.')[0]
# Logger.configure( name_ = logfile_name, level_ = log_level_)
# def main():
# 	log = logger.get_logger( )
# 	log.info( "This gets queued" )
# 
# # In any other module:
# from lib.log import Logger
# def some_function( ):
#   log = logger.get_logger( )
# 	log.info( "Function called" )
# 	log.debug( "Debug info" )
#
# 	try:
# 		result = 1 / 0
# 	except Exception as e:
# 		log.exception( "Error occurred" )
# 		Logger.flush_all( )
# 		raise