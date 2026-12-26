"""Instala os packs fixados em disco local; cacheia a fonte limpa no Drive.

Não guarda checkpoints, imagens, outputs ou pacotes Python no cache.
Cópias existentes com alterações não são sobrescritas.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tarfile
import tempfile


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args],
                                   stderr=subprocess.STDOUT, text=True).strip()


def checked(path, revision, url):
    return (git(path, "rev-parse", "HEAD") == revision
            and git(path, "remote", "get-url", "origin").rstrip("/") == url.rstrip("/")
            and not git(path, "status", "--porcelain", "--untracked-files=no"))


def install_pinned(dst, url, revision, cache_root):
    """True se a revisão pedida estiver instalada. Cache é dispensável."""
    dst, cache_root = Path(dst), Path(cache_root)
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Revisão do pack precisa ser SHA completo")
    archive = cache_root / f"{dst.name}-{revision}.tar.gz"

    if dst.exists():
        if not (dst / ".git").exists():
            raise RuntimeError(f"{dst.name}: já existe sem metadados Git; mantido intacto")
        if checked(dst, revision, url):
            print(f"  {dst.name}: revisão já instalada {revision[:8]}")
            return True
        if git(dst, "remote", "get-url", "origin").rstrip("/") != url.rstrip("/"):
            raise RuntimeError(f"{dst.name}: origin diferente; cópia local preservada")
        if git(dst, "status", "--porcelain", "--untracked-files=no"):
            raise RuntimeError(f"{dst.name}: alterações locais; cópia preservada")
        print(f"  {dst.name}: fixando {revision[:8]} no clone existente")
        git(dst, "fetch", "--depth", "1", "origin", revision)
        git(dst, "checkout", "--detach", revision)
        if not checked(dst, revision, url):
            raise RuntimeError(f"{dst.name}: não foi possível verificar a revisão")
        return True

    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".pinned-", dir=dst.parent) as staging:
        temp = Path(staging) / "node"
        restored = False
        if archive.is_file():
            try:
                # Filtro data bloqueia paths absolutos, travessia e links inseguros.
                with tarfile.open(archive, "r:gz") as tar:
                    tar.extractall(staging, filter="data")
                if not checked(temp, revision, url):
                    raise RuntimeError("revisão, origin ou arquivos não conferem")
                restored = True
                print(f"  {dst.name}: fonte restaurada do cache do Drive")
            except Exception as exc:
                print(f"  {dst.name}: cache indisponível ({exc}); buscando no Git")
                shutil.rmtree(temp, ignore_errors=True)

        if not restored:
            temp.mkdir()
            git(temp, "init", "-q")
            git(temp, "remote", "add", "origin", url)
            git(temp, "fetch", "--depth", "1", "origin", revision)
            git(temp, "checkout", "--detach", revision)
            if not checked(temp, revision, url):
                raise RuntimeError(f"{dst.name}: fonte em revisão diferente")
            try:
                cache_root.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(prefix=f".{dst.name}-",
                                                 suffix=".tar.gz", dir=cache_root,
                                                 delete=False) as f:
                    temporary_archive = Path(f.name)
                try:
                    with tarfile.open(temporary_archive, "w:gz") as tar:
                        tar.add(temp, arcname="node")
                    os.replace(temporary_archive, archive)
                    print(f"  {dst.name}: fonte fixada e gravada no cache do Drive")
                finally:
                    temporary_archive.unlink(missing_ok=True)
            except OSError as exc:
                print(f"  {dst.name}: não salvou cache ({exc}); instalação local continua")

        os.replace(temp, dst)
    return True
