from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from app.tools import media_converter


def _fake_ffmpeg_run(commands: list[list[str]]):
    def run(command, **kwargs):
        commands.append(command)
        Path(command[-1]).write_bytes(b"converted")
        return CompletedProcess(command, 0, "", "")

    return run


def test_gif_to_mp4_uses_mobile_compatible_video_parameters(tmp_path: Path) -> None:
    source = tmp_path / "input.gif"
    source.write_bytes(b"gif")
    commands: list[list[str]] = []

    with patch.object(media_converter, "_resolve_ffmpeg_path", return_value="ffmpeg"), patch.object(
        media_converter.subprocess, "run", side_effect=_fake_ffmpeg_run(commands)
    ):
        result = media_converter.convert_media(str(source), str(tmp_path), "gif-mp4-converter", "gif_to_mp4")

    command = commands[0]
    assert result.endswith("converted.mp4")
    assert "scale=trunc(iw/2)*2:trunc(ih/2)*2" in " ".join(command)
    assert command[command.index("-pix_fmt") + 1] == "yuv420p"
    assert command[command.index("-profile:v") + 1] == "main"
    assert command[command.index("-movflags") + 1] == "+faststart"


def test_mov_to_mp4_reencodes_for_mobile_compatibility(tmp_path: Path) -> None:
    source = tmp_path / "input.mov"
    source.write_bytes(b"mov")
    commands: list[list[str]] = []

    with patch.object(media_converter, "_resolve_ffmpeg_path", return_value="ffmpeg"), patch.object(
        media_converter.subprocess, "run", side_effect=_fake_ffmpeg_run(commands)
    ):
        result = media_converter.convert_media(str(source), str(tmp_path), "mov-mp4-converter", "mov_to_mp4")

    command = commands[0]
    assert result.endswith("converted.mp4")
    assert "-c" not in command or "copy" not in command
    assert command[command.index("-c:v") + 1] == "libx264"
    assert command[command.index("-profile:v") + 1] == "main"
    assert command[command.index("-pix_fmt") + 1] == "yuv420p"
    assert command[command.index("-vf") + 1] == "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    assert command[command.index("-movflags") + 1] == "+faststart"
