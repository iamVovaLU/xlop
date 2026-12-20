from array import array
from typing import Any, Generator
import miniaudio
from pathlib import Path
from collections.abc import Generator

class MusicPlayer:
    def __init__(
        self
    ):
        self.is_playing:bool = False
        self.filepath:str|None = None
        self._stream:Generator[array[int], int, None]|None = None
    def load(
        self,
        path:str,
    ):
        """
        Load from File(.mp3|.wav|.flac)
        """
        ...
    def play(
        self
    ):
        """
        从 now点 开始播放
        """
        ...
    def pause(
        self
    ):
        """
        在此时停下且不重置 now点
        """
        ...
    def stop(
        self
    ):
        """
        在此时停下并重置 now点
        """
        ...
    def _audio_gen(self):
        stream: Generator[array[int], int, None] = miniaudio.stream_file(  # pyright: ignore[reportUnknownVariableType]
            file_path,
            output_format=info.sample_format,
            nchannels=info.nchannels,
            sample_rate=info.sample_rate,
            frames_to_read=1024,
        )
        # 关键：把设备请求的帧数转发给流生成器
        try:
            data = next(stream)
            while True:
                # 设备会 send 所需帧数，stream 生成器会产出对应数据
                frames_needed = yield data
                data = stream.send(frames_needed) if frames_needed is not None else next(stream)
        except StopIteration:
            return

# file_path = r"/run/media/vovalu/机械硬盘大存储/备份/music音乐/整理后/!美国乡村音乐/Young Turks - Rod Stewart.flac"

# info = miniaudio.get_file_info(file_path)
# decoded = miniaudio.decode_file(file_path)

# def audio_generator():
#     # 设备会不断向生成器发送所需帧数
#     # 这里简单地分块返回所有样本
#     chunk_size = 1024 * decoded.nchannels  # 每次返回约 1024 帧
#     for i in range(0, len(decoded.samples), chunk_size):
#         yield decoded.samples[i:i + chunk_size]

# gen = audio_generator()
# next(gen)

# with miniaudio.PlaybackDevice(
#     output_format=info.sample_format,
#     nchannels=info.nchannels,
#     sample_rate=info.sample_rate
# ) as device:
#     device.start(gen)
#     input("按回车停止播放...")

file_path = r"/run/media/vovalu/机械硬盘大存储/备份/music音乐/整理后/!美国乡村音乐/Young Turks - Rod Stewart.flac"

# 先获取文件信息
info = miniaudio.get_file_info(file_path)

# 使用流式解码生成器，而不是一次性 decode_file
def audio_generator():
    # stream_file 会按需解码，且能响应设备 send 过来的帧数请求
    stream = miniaudio.stream_file(
        file_path,
        output_format=info.sample_format,
        nchannels=info.nchannels,
        sample_rate=info.sample_rate,
        frames_to_read=1024,
    )
    # 关键：把设备请求的帧数转发给流生成器
    try:
        data = next(stream)
        while True:
            # 设备会 send 所需帧数，stream 生成器会产出对应数据
            frames_needed = yield data
            data = stream.send(frames_needed) if frames_needed is not None else next(stream)
    except StopIteration:
        return

gen = audio_generator()
next(gen)  # 预激生成器

with miniaudio.PlaybackDevice(
    output_format=info.sample_format,
    nchannels=info.nchannels,
    sample_rate=info.sample_rate,
    buffersize_msec=200,   # 适当加大缓冲，避免 Python GIL 调度导致欠载
) as device:
    device.start(gen)
    input("按回车停止播放...")