from pathlib import Path
import asyncio
import aiofiles
import xxhash
from tinytag import TinyTag
from typing import Any, TypedDict
from collections.abc import AsyncIterator
import json
import miniaudio

def hash_file(file: Path, chunk_size: int = 1024**2) -> str:
    """
    同步读取文件并计算 xxh3_64 哈希值
    """
    hasher:xxhash.xxh3_64 = xxhash.xxh3_64()
    with open(str(file), mode='rb') as f:
        while True:
            chunk: bytes = f.read(chunk_size)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()

EXTS_AUDIO: frozenset[str] = frozenset[str]({".mp3", ".wav", ".flac"})
def scan_files_sync(
    path:Path,
    exts:frozenset[str] = EXTS_AUDIO
) -> list[Path]:
    """
    递归扫描一个目录下的所有子目录并选出所需的文件格式返回list[Path]
    同步(SYNC)
    """
    return [
    f
    for f in path.rglob("*") 
    if f.is_file() and f.suffix.lower() in exts
]
async def scan_files(
    path:Path,
    exts:frozenset[str]
) -> list[Path]:
    """
    递归扫描一个目录下的所有子目录并选出所需的文件格式返回list[Path]
    异步(ASYNC)
    """
    return await asyncio.to_thread(scan_files_sync,path,exts)

class ScanItem(TypedDict):
    progress: list[int]
    meta: dict[str,Any]
    hash: str

async def scan_musics(path:Path) -> AsyncIterator[ScanItem]:
    fs: list[Path] = await scan_files(path,exts=EXTS_AUDIO)
    total = len(fs)
    for i, f in enumerate[Path](fs):
        yield {
            "progress":[
                i, # current
                total, # total
            ],
            "meta":await asyncio.to_thread(lambda:TinyTag.get(filename=f).as_dict()),
            "hash":await asyncio.to_thread(lambda:hash_file(f))
        }

async def test():
    musics = []
    async for item in scan_musics(Path(r"/run/media/vovalu/机械硬盘大存储/备份/music音乐/整理后")):
        info = {
            "meta":item["meta"],
            "hash":item["hash"]
        }
        musics.append(info)
        print(info)
        print(f"{item["progress"][0]}/{item["progress"][1]}")
    async with aiofiles.open(Path(__file__).parent/'test.json','w',encoding='utf-8') as f:
        _= await f.write(json.dumps(musics, ensure_ascii=False))

    print(musics)

if __name__ == "__main__":
    _= asyncio.run(test())