"""Fetch only pinned build inputs for the Windows cross-build on macOS."""
import os, pathlib, subprocess, hashlib
cache=pathlib.Path(os.environ['B']).resolve()
cache.mkdir(exist_ok=True, parents=True)
entries=[
 ('microsoft.web.webview2','1.0.3537.50','5ea526bbd728adda0da4d31219267e96460494a427e4894c4e09d9f320f4b9aa'),
 ('microsoft.netframework.referenceassemblies.net48','1.0.3','8a7e348538e7eb91351696911689f49e3d4f63f8bab517432bbe159b8b1104a2'),
 ('nsis','3.0.4.1','9877df902530f96357d13a7a31ae2b9df67f48b11ffc9a1700a7c961574ec5fa')]
for name,version,digest in entries:
    nsis=name=='nsis'
    url=(f'https://github.com/electron-userland/electron-builder-binaries/releases/download/nsis-{version}/nsis-{version}.7z' if nsis else
         f'https://api.nuget.org/v3-flatcontainer/{name}/{version}/{name}.{version}.nupkg')
    archive=cache/(name+('.7z' if nsis else '.zip'))
    if not archive.exists():
        subprocess.run(['curl','-fsSL',url,'-o',archive],check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=digest:
        raise ValueError('Checksum mismatch: '+name)
    subprocess.run(['7z','x','-y',archive,'-o'+str(cache/name)],check=True,stdout=subprocess.DEVNULL)
