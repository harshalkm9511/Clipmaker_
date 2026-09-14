import logging
import os
import subprocess
import time
from pathlib import Path
from typing import List, Optional


logger = logging.getLogger(__name__)


# Keep FFmpeg error logs useful without flooding the application logs.
MAX_STDERR_LOG_LENGTH = 12000
MAX_STDOUT_LOG_LENGTH = 4000


class FFmpegError(RuntimeError):
    """Raised when FFmpeg cannot successfully complete an operation."""

    def __init__(
        self,
        message: str,
        returncode: Optional[int] = None,
        stderr: str = "",
        command: Optional[List[str]] = None,
    ):
        super().__init__(message)
        self.returncode = returncode
        self.stderr = stderr
        self.command = command or []


def _format_command(command: List[str]) -> str:
    """
    Format a command safely for logging.

    We intentionally do not use shell=True anywhere.
    """
    return " ".join(
        f'"{arg}"' if " " in str(arg) else str(arg)
        for arg in command
    )


def _truncate(text: str, limit: int) -> str:
    """Prevent huge FFmpeg logs from consuming application memory/log storage."""
    if not text:
        return ""

    if len(text) <= limit:
        return text

    return (
        text[:limit]
        + f"\n... [truncated, total {len(text)} characters]"
    )


def _validate_command(command: List[str]) -> None:
    """Validate the FFmpeg command before starting a subprocess."""
    if not command:
        raise FFmpegError("FFmpeg command is empty.")

    if not isinstance(command, (list, tuple)):
        raise FFmpegError("FFmpeg command must be a list or tuple.")

    executable = str(command[0]).strip().lower()

    if not executable:
        raise FFmpegError("FFmpeg executable is missing.")

    # We expect callers to invoke ffmpeg directly.
    # This prevents accidentally passing a shell command.
    if os.path.basename(executable) not in {
        "ffmpeg",
        "ffmpeg.exe",
    }:
        raise FFmpegError(
            f"Invalid FFmpeg executable: {command[0]}"
        )

    for argument in command:
        if argument is None:
            raise FFmpegError(
                "FFmpeg command contains a None argument."
            )


def _extract_input_path(command: List[str]) -> Optional[str]:
    """
    Best-effort extraction of the input file.

    This is only used for diagnostics. FFmpeg remains responsible
    for validating the actual media input.
    """
    try:
        input_index = command.index("-i")

        if input_index + 1 < len(command):
            return str(command[input_index + 1])

    except ValueError:
        pass

    return None


def _validate_input_file(command: List[str]) -> None:
    """
    Validate the primary input file when it is a local filesystem path.

    Do not reject special FFmpeg inputs such as:
        pipe:
        http://
        https://
        concat:
        etc.
    """
    input_path = _extract_input_path(command)

    if not input_path:
        return

    lower_path = input_path.lower()

    special_inputs = (
        "pipe:",
        "http://",
        "https://",
        "rtmp://",
        "rtsp://",
        "udp://",
        "tcp://",
        "concat:",
        "lavfi:",
    )

    if lower_path.startswith(special_inputs):
        return

    path = Path(input_path)

    if not path.exists():
        raise FFmpegError(
            f"FFmpeg input file does not exist: {input_path}"
        )

    if not path.is_file():
        raise FFmpegError(
            f"FFmpeg input path is not a file: {input_path}"
        )

    if path.stat().st_size <= 0:
        raise FFmpegError(
            f"FFmpeg input file is empty: {input_path}"
        )


def _validate_output_path(command: List[str]) -> Optional[Path]:
    """
    Best-effort validation of the output destination.

    FFmpeg has many possible command layouts, so this function intentionally
    does not attempt to fully parse the command. The final argument is treated
    as the output path when it looks like a local file.
    """
    if len(command) < 2:
        return None

    output_path = str(command[-1])

    if not output_path or output_path.startswith("-"):
        return None

    lower_path = output_path.lower()

    special_outputs = (
        "pipe:",
        "http://",
        "https://",
        "rtmp://",
        "rtsp://",
        "udp://",
        "tcp://",
    )

    if lower_path.startswith(special_outputs):
        return None

    return Path(output_path)


def _prepare_output_directory(output_path: Optional[Path]) -> None:
    """Create the output directory before FFmpeg starts."""
    if output_path is None:
        return

    parent = output_path.parent

    if str(parent) not in ("", "."):
        parent.mkdir(parents=True, exist_ok=True)


def _validate_output_file(output_path: Optional[Path]) -> None:
    """
    Verify that FFmpeg actually produced a usable output file.
    """
    if output_path is None:
        return

    if not output_path.exists():
        raise FFmpegError(
            f"FFmpeg completed but output file was not created: "
            f"{output_path}"
        )

    if not output_path.is_file():
        raise FFmpegError(
            f"FFmpeg output path is not a file: {output_path}"
        )

    size = output_path.stat().st_size

    if size <= 0:
        raise FFmpegError(
            f"FFmpeg produced an empty output file: {output_path}"
        )


def _cleanup_failed_output(output_path: Optional[Path]) -> None:
    """
    Remove an incomplete output after FFmpeg failure.

    Never allow cleanup errors to hide the original FFmpeg error.
    """
    if output_path is None:
        return

    try:
        if output_path.exists() and output_path.is_file():
            output_path.unlink()
            logger.debug(
                "Removed incomplete FFmpeg output: %s",
                output_path,
            )

    except OSError as cleanup_error:
        logger.warning(
            "Could not remove incomplete FFmpeg output %s: %s",
            output_path,
            cleanup_error,
        )


def run_ffmpeg(
    command: List[str],
    timeout: int = 3600,
) -> str:
    """
    Execute FFmpeg safely and return stderr on success.

    Features:
    - strict command validation
    - no shell execution
    - input validation
    - automatic output-directory creation
    - timeout protection
    - useful structured logging
    - bounded log size
    - output-file verification
    - cleanup of incomplete outputs
    - detailed FFmpeg exceptions

    Args:
        command:
            Complete FFmpeg command as a list of arguments.

        timeout:
            Maximum execution time in seconds.

    Returns:
        FFmpeg stderr output.

    Raises:
        FFmpegError:
            If FFmpeg fails, times out, receives an invalid command,
            or produces an invalid output.
    """
    start_time = time.monotonic()

    _validate_command(command)

    if timeout <= 0:
        raise FFmpegError(
            f"FFmpeg timeout must be positive, got {timeout}."
        )

    # Normalize arguments to strings.
    command = [str(argument) for argument in command]

    output_path = _validate_output_path(command)

    try:
        _validate_input_file(command)
        _prepare_output_directory(output_path)

    except FFmpegError:
        raise

    except OSError as error:
        raise FFmpegError(
            f"Unable to prepare FFmpeg filesystem paths: {error}"
        ) from error

    command_text = _format_command(command)

    logger.info(
        "FFmpeg START | timeout=%ss | command=%s",
        timeout,
        command_text,
    )

    process: Optional[subprocess.Popen] = None

    try:
        # Popen gives us explicit process lifecycle control.
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=False,
        )

        try:
            stdout, stderr = process.communicate(
                timeout=timeout
            )

        except subprocess.TimeoutExpired:
            execution_time = time.monotonic() - start_time

            logger.error(
                "FFmpeg TIMEOUT | after=%.2fs | timeout=%ss | command=%s",
                execution_time,
                timeout,
                command_text,
            )

            # Explicitly terminate FFmpeg.
            try:
                process.kill()
            except OSError:
                pass

            # Always collect the remaining subprocess output.
            stdout, stderr = process.communicate()

            stderr_tail = _truncate(
                stderr or "",
                MAX_STDERR_LOG_LENGTH,
            )

            _cleanup_failed_output(output_path)

            raise FFmpegError(
                (
                    f"FFmpeg timed out after {timeout} seconds."
                    f"\nCommand: {command_text}"
                    f"\nFFmpeg stderr:\n{stderr_tail}"
                ),
                returncode=None,
                stderr=stderr or "",
                command=command,
            ) from None

        returncode = process.returncode
        execution_time = time.monotonic() - start_time

        stderr = stderr or ""
        stdout = stdout or ""

        if returncode != 0:
            stderr_log = _truncate(
                stderr,
                MAX_STDERR_LOG_LENGTH,
            )

            stdout_log = _truncate(
                stdout,
                MAX_STDOUT_LOG_LENGTH,
            )

            logger.error(
                "FFmpeg FAILED | code=%s | duration=%.2fs\n"
                "Command: %s\n"
                "stderr:\n%s\n"
                "stdout:\n%s",
                returncode,
                execution_time,
                command_text,
                stderr_log,
                stdout_log,
            )

            _cleanup_failed_output(output_path)

            raise FFmpegError(
                (
                    f"FFmpeg failed with exit code {returncode}."
                    f"\nCommand: {command_text}"
                    f"\nFFmpeg stderr:\n{stderr_log}"
                ),
                returncode=returncode,
                stderr=stderr,
                command=command,
            )

        # FFmpeg returned success. We still verify the output.
        try:
            _validate_output_file(output_path)

        except FFmpegError as error:
            logger.error(
                "FFmpeg INVALID OUTPUT | duration=%.2fs | %s",
                execution_time,
                error,
            )

            _cleanup_failed_output(output_path)

            raise

        logger.info(
            "FFmpeg SUCCESS | duration=%.2fs | output=%s",
            execution_time,
            output_path or "<non-file output>",
        )

        return stderr

    except FFmpegError:
        raise

    except FileNotFoundError as error:
        execution_time = time.monotonic() - start_time

        logger.error(
            "FFmpeg NOT FOUND | duration=%.2fs | command=%s",
            execution_time,
            command_text,
        )

        _cleanup_failed_output(output_path)

        raise FFmpegError(
            (
                "FFmpeg executable was not found. "
                "Make sure FFmpeg is installed and available in PATH."
                f"\nCommand: {command_text}"
            ),
            command=command,
        ) from error

    except PermissionError as error:
        execution_time = time.monotonic() - start_time

        logger.error(
            "FFmpeg PERMISSION ERROR | duration=%.2fs | command=%s",
            execution_time,
            command_text,
        )

        _cleanup_failed_output(output_path)

        raise FFmpegError(
            (
                "Permission denied while executing FFmpeg."
                f"\nCommand: {command_text}"
            ),
            command=command,
        ) from error

    except OSError as error:
        execution_time = time.monotonic() - start_time

        logger.error(
            "FFmpeg OS ERROR | duration=%.2fs | error=%s | command=%s",
            execution_time,
            error,
            command_text,
        )

        _cleanup_failed_output(output_path)

        raise FFmpegError(
            (
                f"Operating system error while running FFmpeg: {error}"
                f"\nCommand: {command_text}"
            ),
            command=command,
        ) from error

    except Exception as error:
        execution_time = time.monotonic() - start_time

        logger.exception(
            "FFmpeg UNEXPECTED ERROR | duration=%.2fs | command=%s",
            execution_time,
            command_text,
        )

        _cleanup_failed_output(output_path)

        raise FFmpegError(
            (
                f"Unexpected FFmpeg execution error: {error}"
                f"\nCommand: {command_text}"
            ),
            command=command,
        ) from error