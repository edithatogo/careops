"""Offline CD-00 fixture transport/codec probe; never reads clinical audio.
Requires locally available FFmpeg/FFprobe and eSpeak. Not a native Teams test.
"""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def decode_ok(path):
    return subprocess.run(
        ['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-f', 'null', '-'],
        stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
    ).returncode == 0


def main():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        source = root / 'synthetic.wav'
        subprocess.run(
            ['espeak', '-w', str(source), 'Synthetic dictation test only. Alpha bravo charlie. End of test.'],
            check=True, stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
        )
        results = []
        formats = [('ogg', 'libopus', 'ogg', 'audio/ogg'), ('mp4', 'aac', 'mp4', 'audio/mp4'), ('3gp', 'aac', '3gp', 'audio/3gpp')]
        for ext, encoder, container, mime in formats:
            for seconds in (10,):
                file = root / f'fixture-{seconds}.{ext}'
                subprocess.run(
                    ['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-i', str(source), '-t', str(seconds), '-ac', '1', '-ar', '48000' if ext == 'ogg' else '16000', '-c:a', encoder, '-b:a', '32k', '-f', container, str(file)],
                    check=True, stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
                )
                original = file.read_bytes()
                # Equivalent generic transport only; does not execute Power Fx or a flow.
                uri = f'data:{mime};base64,' + base64.b64encode(original).decode('ascii')
                recovered = base64.b64decode(uri.split(',', 1)[1], validate=True)
                assert original == recovered
                restored = root / f'restored-{seconds}.{ext}'
                restored.write_bytes(recovered)
                info = json.loads(subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_name,codec_type', '-of', 'json', str(restored)],
                    check=True, stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
                ).stdout)
                duration = float(info['format']['duration'])
                assert abs(duration - seconds) < 0.25
                assert info['streams'][0]['codec_type'] == 'audio' and decode_ok(restored)
                results.append({'container': ext, 'codec': info['streams'][0]['codec_name'], 'requested_seconds': seconds, 'actual_seconds': round(duration, 3), 'binary_bytes': len(original), 'base64_uri_bytes': len(uri), 'sha256': hashlib.sha256(original).hexdigest(), 'roundtrip_equal': True, 'decoded': True})
        invalid = root / 'invalid.mp4'
        invalid.write_bytes(b'not a media file')
        assert not decode_ok(invalid)
        try:
            base64.b64decode('!!!!', validate=True)
        except ValueError:
            invalid_base64_rejected = True
        else:
            raise AssertionError('invalid base64 accepted')
        ffmpeg_version = subprocess.run(
            ['ffmpeg', '-version'],
            check=True, stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
        ).stdout.decode().splitlines()[0]
        ffprobe_version = subprocess.run(
            ['ffprobe', '-version'],
            check=True, stdin=subprocess.DEVNULL, capture_output=True, shell=False, timeout=30,
        ).stdout.decode().splitlines()[0]
        print(json.dumps({'scope': 'offline synthetic media transport only', 'ffmpeg': ffmpeg_version, 'ffprobe': ffprobe_version, 'results': results, 'invalid_media_rejected': True, 'invalid_base64_rejected': invalid_base64_rejected, 'native_tests_executed': 0}, indent=2))


if __name__ == '__main__':
    main()
