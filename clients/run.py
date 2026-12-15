import build, sys, tempfile
from pathlib import Path
for target in sys.argv[1:]:
    with tempfile.TemporaryDirectory(dir=build.cache) as work:
        {'mac':build.mac,'extension':build.extension,'win':getattr(build,'win',None)}[target](Path(work))
