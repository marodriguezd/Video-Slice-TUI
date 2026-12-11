"""Tests for the Compressor logic ported from Video-Compressor-TUI.

Covers the transcode command builder, CRF quality profiles, output
filename building and media-file discovery that the fusion brought into
src/logic/ffmpeg_builder.py.
"""

from logic.ffmpeg_builder import (
    COMPRESSOR_OUTPUT_NAME,
    QUALITY_PROFILES,
    build_output_filename,
    build_transcode_command,
    is_supported_media_file,
    list_media_files_from_directory,
)


class TestCompressorConstants:
    def test_compressor_output_name(self):
        assert COMPRESSOR_OUTPUT_NAME == "compressed_output"

    def test_quality_profiles_crf_values(self):
        assert QUALITY_PROFILES["highest"]["crf"] == 19
        assert QUALITY_PROFILES["balanced"]["crf"] == 23
        assert QUALITY_PROFILES["smaller"]["crf"] == 26
        assert QUALITY_PROFILES["tiny"]["crf"] == 30

    def test_quality_profiles_codecs(self):
        for profile in QUALITY_PROFILES.values():
            assert profile["video_codec"] == "libx264"
            assert profile["audio_bitrate"].endswith("k")


class TestTranscodeBuilder:
    def test_transcode_command_has_compression_settings(self):
        cmd = build_transcode_command(
            "/input/video.mkv", "/output/video_compressed.mp4", crf=28, preset="fast"
        )

        assert cmd[0] == "ffmpeg"
        assert "-crf" in cmd
        assert "28" in cmd
        assert "-preset" in cmd
        assert "fast" in cmd
        assert "-c:v" in cmd
        assert "libx264" in cmd
        assert "-b:a" in cmd
        assert "128k" in cmd
        assert cmd[-1] == "/output/video_compressed.mp4"

    def test_transcode_command_default_common_values(self):
        cmd = build_transcode_command("/in.mp4", "/out.mp4")

        assert "-crf" in cmd
        assert "23" in cmd
        assert "-preset" in cmd
        assert "medium" in cmd

    def test_transcode_command_emit_progress(self):
        cmd = build_transcode_command("/in.mp4", "/out.mp4", emit_progress=True)
        assert "-progress" in cmd
        assert "pipe:1" in cmd
        assert "-nostats" in cmd

    def test_transcode_command_no_progress_by_default(self):
        cmd = build_transcode_command("/in.mp4", "/out.mp4")
        assert "-progress" not in cmd

    def test_transcode_command_custom_codec_audio(self):
        cmd = build_transcode_command(
            "/in.mp4",
            "/out.mp4",
            crf=24,
            preset="medium",
            video_codec="libx264",
            audio_bitrate="128k",
        )

        assert "libx264" in cmd
        assert "128k" in cmd

    def test_transcode_command_webm_uses_vp9_opus(self):
        """WebM cannot carry H.264/AAC: the builder must map to VP9/Opus."""
        cmd = build_transcode_command(
            "/in.mp4", "/out.webm", crf=30, preset="fast", video_codec="libx264"
        )

        assert "libvpx-vp9" in cmd
        assert "libopus" in cmd
        assert "libx264" not in cmd
        assert "aac" not in cmd
        # VP9 constant-quality mode: -b:v 0 alongside -crf, no x264 preset.
        assert "-preset" not in cmd
        idx = cmd.index("-b:v")
        assert cmd[idx + 1] == "0"
        assert "30" in cmd
        assert cmd[-1] == "/out.webm"

    def test_transcode_command_webm_emit_progress(self):
        cmd = build_transcode_command("/in.mp4", "/out.webm", emit_progress=True)
        assert "libvpx-vp9" in cmd
        assert "-progress" in cmd
        assert "pipe:1" in cmd

    def test_output_filename_default_extension(self):
        assert build_output_filename("/tmp/video.mp4") == "video_compressed.mp4"

    def test_output_filename_custom_extension(self):
        assert (
            build_output_filename("/tmp/audio.mp3", suffix="_x", extension="mov")
            == "audio_x.mov"
        )

    def test_supported_file_detection(self):
        assert is_supported_media_file("clip.MKV") is True
        assert is_supported_media_file("notes.txt") is False

    def test_list_media_files_from_directory(self, tmp_path):
        media1 = tmp_path / "a.mp4"
        media1.write_text("x")
        media2 = tmp_path / "b.mp3"
        media2.write_text("x")
        junk = tmp_path / "c.txt"
        junk.write_text("x")

        files = list_media_files_from_directory(str(tmp_path), recursive=False)
        assert str(media1) in files
        assert str(media2) in files
        assert str(junk) not in files

    def test_list_media_files_recursive(self, tmp_path):
        sub = tmp_path / "sub"
        sub.mkdir()
        media = sub / "nested.mkv"
        media.write_text("x")

        files = list_media_files_from_directory(str(tmp_path), recursive=True)
        assert str(media) in files

        files_flat = list_media_files_from_directory(str(tmp_path), recursive=False)
        assert str(media) not in files_flat

    def test_list_media_files_missing_directory(self, tmp_path):
        missing = tmp_path / "does-not-exist"
        assert list_media_files_from_directory(str(missing)) == []
